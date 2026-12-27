"""60 fps 原生 RGBA → 透明 VP9。first 和 count 均以 60 Hz 计，片内从零起。"""

from fractions import Fraction
from io import BytesIO
from operator import index
from pathlib import Path
from struct import pack, unpack

import av
import numpy as np

import sound  # isort: skip
from sound.check import check_film  # isort: skip
import stage61  # isort: skip

FPS, GOP = 60, 30
STEP = sound.SR // FPS  # 每个半拍 800 个立体声采样帧
TICK_NS = 333_333
TICK = Fraction(TICK_NS, 1_000_000_000)


def _audio(lion, first, count):
    total = 2 * stage61.CAST[lion]["n"]
    first = index(first)
    n = total if count is None else index(count)
    if first < 0 or n <= 0 or first + n > total:
        raise ValueError((lion, first, n, total))
    pcm = sound.mix(lion)
    if pcm.shape != (total * STEP, 2) or pcm.dtype != np.float32:
        raise ValueError((lion, pcm.shape, pcm.dtype))
    return n, pcm[first * STEP : (first + n) * STEP]


def _refine(data, frames):
    # v56/clock56.refine 固定 30 Hz。沿用其原位 EBML 换算，视频间隔改为 50 tick。
    count = scales = 0

    def vint(pos, tag=False):
        size = 9 - data[pos].bit_length()
        assert 1 <= size <= 8
        end = pos + size
        value = int.from_bytes(data[pos:end], "big")
        return (value if tag else value ^ (1 << (7 * size))), end

    def walk(pos, end, cluster=None):
        nonlocal count, scales
        while pos < end:
            tag, h = vint(pos, True)
            size, a = vint(h)
            pos = a + size
            assert pos <= end and tag != 0xBF
            if tag in (0x18538067, 0x1549A966, 0x1F43B675, 0x1C53BB6B, 0xBB, 0xA0):
                walk(a, pos, cluster)
            elif tag == 0x2AD7B1:
                assert int.from_bytes(data[a:pos], "big") == 1000000
                data[a:pos] = TICK_NS.to_bytes(size, "big")
                scales += 1
            elif tag == 0x4489:
                # 保留原 Opus 的容器尾量，解码的采样数另作严格核对。
                data[a:pos] = pack(">d", 3 * unpack(">d", data[a:pos])[0])
            elif tag in (0xE7, 0xB3, 0x9B):
                ms = int.from_bytes(data[a:pos], "big")
                if tag == 0xE7:
                    cluster = ms
                elif tag == 0xB3:
                    assert ms % 500 == 0
                data[a:pos] = (ms * 3).to_bytes(size, "big")
            elif tag == 0xFB:
                assert int.from_bytes(data[a:pos], "big", signed=True) in (-16, -17)
                data[a:pos] = (-50).to_bytes(size, "big", signed=True)
            elif tag in (0xA1, 0xA3):
                track, start = vint(a)
                stamp = slice(start, start + 2)
                ms = int.from_bytes(data[stamp], "big", signed=True)
                assert track in (1, 2)
                ticks = ms * 3
                if track == 1:
                    assert ms + cluster == round(count * 1000 / FPS)
                    ticks = count * 50 - cluster * 3
                    count += 1
                data[stamp] = ticks.to_bytes(2, "big", signed=True)
        assert pos == end

    walk(0, len(data))
    assert count == frames and scales == 1


def encode(dst, lion, pixels, first=0, count=None):
    """每次只取一张 960×540、uint8 的 RGBA 原画，按当前位置截原谱 PCM。"""
    n, samples = _audio(lion, first, count)
    dst = Path(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    # 只缓存压缩结果。迭代器短缺、多帧或换算失败时不覆盖上一次试片。
    coded = BytesIO()
    with av.open(coded, "w", format="webm") as file:
        file.flags |= av.container.Flags.bitexact.value
        video = file.add_stream("libvpx-vp9", rate=FPS)
        video.cctx.width, video.cctx.height = 960, 540
        video.cctx.pix_fmt = "yuva420p"
        video.metadata["alpha_mode"] = "1"
        video.cctx.thread_count = 1
        video.cctx.gop_size = GOP
        video.cctx.bit_rate = 0
        video.cctx.options = {
            "auto-alt-ref": "0",
            "lag-in-frames": "0",
            "deadline": "realtime",
            "cpu-used": "5",
            "crf": "17" if lion == "jade" else "23",
        }
        audio = file.add_stream("libopus", rate=sound.SR)
        audio.cctx.layout = "stereo"
        audio.cctx.thread_count = 1
        audio.cctx.bit_rate = 128000
        for f, rgba in zip(range(n), pixels, strict=True):
            rgba = np.asarray(rgba)
            if rgba.shape != (540, 960, 4) or rgba.dtype != np.uint8:
                raise ValueError((f, rgba.shape, rgba.dtype))
            fr = av.VideoFrame.from_ndarray(np.ascontiguousarray(rgba), format="rgba")
            fr.pts, fr.time_base = f, Fraction(1, FPS)
            packets = video.encode(fr)
            assert len(packets) == 1 and packets[0].is_keyframe == (f % GOP == 0)
            file.mux(packets)
            pulse = av.AudioFrame.from_ndarray(
                samples[f * STEP : (f + 1) * STEP].reshape(1, -1),
                format="flt",
                layout="stereo",
            )
            pulse.pts, pulse.time_base, pulse.sample_rate = (
                f * STEP,
                Fraction(1, sound.SR),
                sound.SR,
            )
            file.mux(audio.encode(pulse))
        file.mux(video.encode())
        file.mux(audio.encode())
    with coded.getbuffer() as data:
        _refine(data, n)
        dst.write_bytes(data)


def check(dst, lion, first=0, count=None):
    """实解透明通道、包时间戳和关键帧，逐包对照原谱 Opus。"""
    n, samples = _audio(lion, first, count)
    check_film(dst, samples)
    decoder = av.CodecContext.create("libvpx-vp9", "r")
    decoder.thread_count = 1
    with av.open(dst) as src:
        assert len(src.streams.video) == len(src.streams.audio) == 1
        assert abs(src.duration / av.time_base - n / FPS) < 0.009
        v = src.streams.video[0]
        assert (
            v.codec_context.name == "vp9"
            and v.time_base == TICK
            and v.average_rate == FPS
        )
        assert v.metadata.get("ALPHA_MODE", v.metadata.get("alpha_mode")) == "1"
        packets = (p for p in src.demux(video=0) if p.size)
        for f, p in zip(range(n), packets, strict=True):
            assert (
                p.pts == p.dts == f * 50
                and p.duration == 50
                and p.is_keyframe == (f % GOP == 0)
            ), f
            assert p.get_sidedata("matroska_block_additional").data_size > 8
            (frame,) = decoder.decode(p)
            assert frame.pts == p.pts and frame.time_base == TICK
            assert (frame.width, frame.height, frame.format.name) == (
                960,
                540,
                "yuva420p",
            )
    print(dst, n, "frames 60 fps OK", flush=True)

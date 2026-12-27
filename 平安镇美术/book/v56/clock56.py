"""Refine FFmpeg's millisecond timestamps for this 30 fps VP9 + Opus master only."""

from struct import pack, unpack


def refine(path, frames=600):
    # Segment-relative positions and encoded VP9, alpha and Opus bytes stay put.
    # Matroska element definitions: https://www.matroska.org/technical/elements.html
    data = bytearray(path.read_bytes())
    count = scale_fields = 0

    def vint(pos, tag=False):
        size = 9 - data[pos].bit_length()
        assert 1 <= size <= 8
        end = pos + size
        value = int.from_bytes(data[pos:end], "big")
        return (value if tag else value ^ (1 << (7 * size))), end

    def walk(pos, end, cluster=None):
        nonlocal count, scale_fields
        while pos < end:
            kind, h = vint(pos, True)
            size, a = vint(h)
            pos = a + size
            assert pos <= end and kind != 0xBF  # no nested CRCs in this mux
            if kind in (0x18538067, 0x1549A966, 0x1F43B675, 0x1C53BB6B, 0xBB, 0xA0):
                walk(a, pos, cluster)
            elif kind == 0x2AD7B1:  # TimestampScale in ns
                assert int.from_bytes(data[a:pos], "big") == 1_000_000
                data[a:pos] = (333_333).to_bytes(size, "big")
                scale_fields += 1
            elif kind == 0x4489:  # segment duration
                data[a:pos] = pack(">d", 3 * unpack(">d", data[a:pos])[0])
            elif kind in (0xE7, 0xB3, 0x9B):  # cluster time, cue time, block duration
                ms = int.from_bytes(data[a:pos], "big")
                if kind == 0xE7:
                    cluster = ms
                elif kind == 0xB3:
                    assert ms % 500 == 0  # every 15th frame
                data[a:pos] = (3 * ms).to_bytes(size, "big")
            elif kind == 0xFB:  # ReferenceBlock, one frame back
                assert int.from_bytes(data[a:pos], "big", signed=True) in (-33, -34)
                data[a:pos] = (-100).to_bytes(size, "big", signed=True)
            elif kind in (0xA1, 0xA3):  # Block and SimpleBlock
                track, start = vint(a)
                stamp = slice(start, start + 2)
                ms = int.from_bytes(data[stamp], "big", signed=True)
                assert track in (1, 2)
                ticks = 3 * ms
                if track == 1:
                    assert cluster is not None and ms + cluster == round(
                        count * 1000 / 30
                    )
                    ticks = count * 100 - cluster * 3
                    count += 1
                data[stamp] = ticks.to_bytes(2, "big", signed=True)
        assert pos == end

    walk(0, len(data))
    assert count == frames and scale_fields == 1
    path.write_bytes(data)

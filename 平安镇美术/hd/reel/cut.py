"""《雪夜归狮》V2 · 30fps. Shared edit clock, separately composed camera negatives."""

import os
import subprocess
from stage import *

HERE = ROOT / "reel"
FF = os.environ.get("FFMPEG", "ffmpeg")


class Cut:
    def __init__(self, tmp, tall):
        self.tmp = tmp
        self.tall = tall
        self.name = "portrait" if tall else "landscape"
        self.size = (1080, 1920) if tall else (1920, 1080)
        base = Image.open(tmp / "clean" / ("V.png" if tall else "A.png"))
        self.sky = open_sky(base)
        self.street = street(Image.open(tmp / "clean/C.png"), tall)
        self.room = doorway(tall)
        self.town = outside(base, tall)
        self.track = "tall" if tall else "track"
        self.plane = np.loadtxt(tmp / self.track / "catch.csv", delimiter=",")
        assert self.plane.shape == (162, 6) and np.isfinite(self.plane).all()

    def read(self, folder, f, size):
        path = self.tmp / folder / f"{f:03}.png"
        with Image.open(path) as p:
            assert p.size == size, (path, p.size, size)
            if size == self.size:
                return p.convert("RGB")
            assert p.mode == "RGBA", path
            return p.copy()

    def frame(self, f):
        assert 0 <= f < 540
        tall = self.tall
        if f < 120:
            im = river(self.sky, f, tall)
            rng.seed(14)
            lantern_bells(im, 0.093 * sin(0.076 * f), 0.49 if tall else 0.41)
            n = 435
        elif f < 240:
            im = plate(self.street, self.read, f - 120, tall)
            n = 154
        elif f < 402:
            im = self.read(self.track, f - 96, self.size)
            kick(im, f, self.plane[f - 240])
            n = 196
        elif f < 432:
            im = self.read("gate-v" if tall else "gate", f - 402, self.size)
            n = 111
        elif f < 480:
            im = welcome(self.room, self.read("granny", f - 432, (1800, 1824)), f)
            n = 42
        else:
            im = reply(self.town, self.read("shishi", f - 480, (1887, 1603)), f, tall)
            n = 146
        # The lion turns to screen right at F401. Reverse both eyelines, never the inscribed gate or the snow.
        if f >= 432:
            im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        flakes(im, f, n)
        assert im.size == self.size and im.mode == "RGB"
        return im

    def export(self, dest):
        dest.mkdir(parents=True, exist_ok=True)
        name = "平安镇·雪夜归狮V2" + ("·竖" if self.tall else "·横")
        master = dest / f"{name}.mp4"
        temp = dest / f"{name}.part.mp4"
        encode = [
            "-c:v",
            "libx264",
            "-threads",
            "3",
            "-preset",
            "fast",
            "-g",
            "30",
            "-pix_fmt",
            "yuv420p",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-movflags",
            "+faststart",
        ]
        ff = [FF, "-y", "-loglevel", "error", "-filter_threads", "2"]
        vf = "scale=out_color_matrix=bt709,format=yuv420p,hqdn3d=2.6:2:3.6:2.6:enable='between(n,240,431)'"
        cmd = [
            *ff,
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            "%dx%d" % self.size,
            "-framerate",
            "30",
            "-i",
            "pipe:0",
            "-i",
            str(ROOT / "music/home.mp3"),
            "-vf",
            vf,
            *encode,
            "-crf",
            "14",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-ar",
            "48000",
            "-t",
            "18",
            str(temp),
        ]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as out:
            for f in range(540):
                if f % 30 == 0:
                    print(self.name, f, flush=True)
                out.stdin.write(self.frame(f).tobytes())
            out.stdin.close()
        if out.returncode:
            raise subprocess.CalledProcessError(out.returncode, cmd)
        temp.replace(master)
        trial = HERE / f"{self.name}.part.mp4"
        subprocess.run(
            [
                *ff,
                "-i",
                str(master),
                *encode,
                "-crf",
                "20",
                "-maxrate",
                "10500k",
                "-bufsize",
                "16000k",
                "-c:a",
                "copy",
                str(trial),
            ],
            check=True,
        )
        trial.replace(HERE / f"{self.name}.mp4")
        subprocess.run(
            [
                *ff,
                "-i",
                str(master),
                *encode,
                "-an",
                "-vf",
                "setpts=2*PTS",
                "-r",
                "15",
                "-crf",
                "16",
                str(temp),
            ],
            check=True,
        )
        temp.replace(dest / f"{name}·半速静音.mp4")
        print(master, flush=True)


if __name__ == "__main__":
    _, folder, mode, dest, *numbers = sys.argv
    assert mode in ("landscape", "portrait")
    cut = Cut(Path(folder), mode == "portrait")
    if numbers:
        path = Path(dest) / mode
        path.mkdir(parents=True, exist_ok=True)
        for f in map(int, numbers):
            cut.frame(f).save(path / f"{f:03}.png", compress_level=1)
    else:
        cut.export(Path(dest))

"""Common camera and one-pass VP9-alpha IO for 六狮迎春."""

import json
import sys
from functools import lru_cache
from pathlib import Path

import av
import cv2 as cv
from pack import BASE, encode  # noqa: F401

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT.parent
V58 = BOOK / "v58"
sys.path[1:1] = [str(V58), str(ROOT)]
import bake  # isort: skip
import catalog  # isort: skip

cv.setNumThreads(1)
# The grooming pass revisits one wrist, not the 36 textures cached by V5.6.
from driver import body56  # isort: skip

body56.paw = lru_cache(3)(body56.paw.__wrapped__)
LIB = json.loads(
    (V58 / "library.js").read_text("utf8").split("=", 1)[1].strip().rstrip(";")
)
IDS = ("red", "black", "gold", "white", "jade", "pink")


def read(path, alpha_packets=False):
    # The native vp9 decoder ignores WebM BlockAdditional (alpha).
    decoder = av.CodecContext.create("libvpx-vp9", "r")
    decoder.thread_count = 1
    with av.open(path) as source:
        for packet in source.demux(video=0):
            for frame in decoder.decode(packet):
                assert frame.format.name == "yuva420p", path
                yield (
                    (frame, packet.get_sidedata("matroska_block_additional"))
                    if alpha_packets
                    else frame
                )


def reel(path, frames):
    """One sparse lossless reel. Keep the original position of each frame."""
    with av.open(path, "w", format="mov") as out:
        stream = out.add_stream("png", rate=30)
        stream.cctx.width, stream.cctx.height = 960, 540
        stream.cctx.thread_count = 1
        stream.cctx.options = {"compression_level": "1"}
        stream.cctx.pix_fmt = "rgba"
        for f, rgba in frames:
            frame = av.VideoFrame.from_ndarray(rgba, format="rgba")
            frame.pts = f
            out.mux(stream.encode(frame))
            if f % 100 == 0:
                print(path.name, f, flush=True)
        out.mux(stream.encode())


def catalog_js(path, shows, chase):
    corrected = json.dumps(chase, separators=(",", ":"))
    data = json.dumps(shows, ensure_ascii=False, separators=(",", ":"))
    available = {
        lion: [
            k
            for k in (*LIB, "intro")
            if (ROOT / "films" / lion / (k + ".webm")).is_file()
        ]
        for lion in IDS[1:]
    }
    ready = json.dumps(available, separators=(",", ":"))
    path.write_text(
        """// 30 fps. Load ../v58/library.js first. Coordinates in a 1280 by 720 stage.
window.LionFilms = (() => {
  const shows = """
        + data
        + """
  const chase = """
        + corrected
        + """
  const ids = ['red','black','gold','white','jade','pink']
  const ready = """
        + ready
        + """
  function has(id, key) {
    if (!ids.includes(id)) return false
    if (key==='greet') return Object.hasOwn(shows,id)
    if (key==='intro' && id==='red') return true
    return id==='red' ? Object.hasOwn(window.Library,key) : ready[id]?.includes(key)===true
  }
  function get(id, key) {
    if (!ids.includes(id)) throw new RangeError('未收录的醒狮')
    const red = id === 'red'
    const root = red ? '../v56/mobile/' : 'films/' + id + '/'
    if (key === 'intro') {
      const idle = get(id,'idle')
      return {...idle, n:90, src:root+'intro.webm', track:idle.track.slice(0,90)}
    }
    if (key === 'greet') {
      const show = shows[id]
      if (!show) throw new RangeError('该场尚未出片')
      return {...show, n:show.track.length, poster:root+'greet.webp', src:root+'greet.webm', from:'show', to:'show'}
    }
    if (!Object.hasOwn(window.Library,key)) throw new RangeError('未收录的动作')
    const {n,title,src,track,from,to} = window.Library[key]
    return {n,title,track:key==='chase'?chase:track,from,to, src:red?'../v58/'+src:root+key+'.webm',
            poster:key==='idle'?root+'idle.webp':undefined}
  }
  return {get,has}
})()
""",
        encoding="utf8",
    )


if __name__ == "__main__":
    from costume import chase_lift
    from dance import TITLES, tracks

    def chase_pose(i):
        p = bake.pose("chase", i)
        p.face[1] -= chase_lift(p)
        return catalog.track("chase", p)

    catalog_js(
        ROOT / "motion/films.js",
        {
            lion: {"title": TITLES[lion], "track": tracks(lion)}
            for lion in IDS
            if lion == "red" or (ROOT / "films" / lion / "greet.webm").is_file()
        },
        [chase_pose(i) for i in range(LIB["chase"]["n"])],
    )

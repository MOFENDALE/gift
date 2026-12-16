"""左手招入。腕心 (40,40)，指尖先垂再向上探出，侧掌翻开才露拇。"""

from functools import lru_cache

from palm import INK, hand
from PIL import Image

# 本人左手，掌心向镜时拇指在画左，手背侧与指腹侧用不同亮带。原生格，不绕腕旋转。
INKED = {
    "lower": (
        35,
        36,
        """
.ssttttsx
.stpptptx
.stpLLpttx
.stpLLLpps
.spLLLLpttx
..tpLHLLpptx
..spLLLpppptx
..spLLpppLptx
.sppLLptpLLps
.sLptspppLLptx
.tLpxstpLLpptx
.xppx.stpLptps
..xs..stpLLtps
......xtpLptpsx
.......spLptptx
.......xpLptppx
........spLptps
........spLptpx
.........tpLpsx
.........xtpLsx
..........spLx
...........xpx
............x
""",
    ),
    "drift": (
        35,
        35,
        """
..sssx
.stpptts
spLLLpppps
spLLLLLLLppss
spLLHHLLLLLpps
stppLLLLLLLLLppss
..stpLLLLpLLLLppppts
...stpLLLLpLLLLptppps
....xtpLpLpppLLLptstpx
.....xtpLppLptpLLLptsx
......spptpLLpsppLLpps
.......stptpLLptptpLLpx
........xtstpLptpLptpLx
..........xstpLpsLpsspx
............xspptxps.x
..............xtsxx
""",
    ),
    "trail": (
        36,
        35,
        """
...sssss
.stpLLLLpsss
spLLHLLLLLpps
spLLHHLLLLLpLpps
spLLLLpLLLpLLLppss
stpLLLLLLpppLLLppLps
.stpLLLpppppLptpLLLpps
..xtpLppppLpppLptpLLLppss
...xtpppppLLLppLLptpLLLpx
....xtppptppLpppLLLpttppx
.....xstpptsppLptpLLpptx
.......xtpLpsptpLpspLLpx
........xptx.sptpsx.xss
.........xx...xtx
""",
    ),
    "skim": (
        36,
        35,
        """
.........sss
......sspLLLppss
....spLLHLLLppLLppsss
.stpLLLHLLpppLLLppLLLppss
stpLLLHHLLpLLLptpLLLppLLLpx
spLLLLLLpLLLLppppptstpLLLpx
spLLLLpppppLppLLLppLLLppps
spppppppptppppptppLLLppss
stptpppLpppLLLptttppssxx
xtttppptpppLLLpppstsx
.xsstpppsptpptptssx
.....xtptpsstssx
......xssx
""",
    ),
    "shallow": (
        36,
        34,
        """
.....................sssx
..............sssssppLLLpx
.........ssspLLLLpLLLpppsx
......sspLHHLLppLLppstpLps
....spLLLHLLLpLLpppLLLptpx
..spLLLLLLppLpppLLLppppss
stpLLLLpppLLpppptppLLLps
spLLLLpppLLppLLLppptssx
spLLpppppptpLLLpppssx
stpppptpppppptssxx
stpppttpppptssx
xsttpppstssx
.xstptsxx
...xxx
""",
    ),
    "rise": (
        36,
        29,
        """
......................sx
....................spLpx
..................spLLLpx
...............sspLLLptps
..............spLHLpstsLx
...........sstpLLLptppLps
.........stpLLLLpttpLpstx
.......sspLLLHLLppLLptsx
.....stpLLLHLLLpppptsps
....stpLLLLpppLppptLpx
..stpLLLpppLppLLpstxx
stpLLLLpppLLLptpstx
spLLLppppppLLpppxx
stpLLppptppLLptx
stpLppttpppptx
xstpppstpttsx
.xstpssxssx
..xssx
""",
    ),
    "cross": (
        36,
        23,
        """
...................ss
..................sLLpx
................spLLpsx
...............spLptpLx
..............spLptppsx
.............tpLptpLpsx
............spLptpLpsts
...........spLptpLptpsx
..........spLptpLptpsx
.........spLLptpLptpx
........spLLptpLpstsx
.......spLLpLppLppsx
......spLLptpLLpsxx
.....spLHLLpLpssx
....spLHLLLpppx
...spLLLLLpppx
..spLLLppptpx
.spLLLppptpx
stpLLpppttx
stpLLppptx
stppppttx
xstppttx
.xsttsx
..xssx
""",
    ),
    "steep": (
        36,
        20,
        """
.................ss
................sLpx
..............spLLpx
.............spLptpx
............spLptLpx
...........spLptpLps
..........spLptpLptx
.........spLLptpLptx
.........pLLptpLptx
........pLLptpLptx
.......spLptpLptx
......spLLptLpts
......pLHpLLppts
.....spLHLLLpts
....spLLLppptx
...spLLLLpptx
...tpLLLpptx
..spLLpppptx
.spLLpppptx
.tpLLppptx
stpLLppptx
stpLppptx
stpppptx
xstppttx
.xstttsx
""",
    ),
    "edge": (
        36,
        18,
        """
.............ss
............sLpx
...........spLps
...........pHLpx
..........sLLptpx
..........pLptppx
.........spLptpLx
........stLLptpps
........pLLptpppx
.......spLLptpppx
......spLLpttppx
......pLLpptttsx
.....spLptpLppx
....spLHpppptpx
....pLHLLpppx
...spLLLppps
...tpLLLppps
..spLLLppptx
..tpLLLpptx
.spLLLppptx
.tpLLLpppx
stpLLLpppx
stpLLLpptx
stpLLpptx
stpLppptx
xstpppttx
.xsttttsx
""",
    ),
    # 拇根先沿食指侧闪出一线，掌缘仍薄。
    "thumb": (
        34,
        17,
        """
...........ss
..........xpLs
.........xpLps
.........xtpLps
........xspLLps
........xLtpLps
.......xpptpLps
.......xpptpLps
......spLptpLps
......xpLptpLps
.....xpppLpLLps
.....xtpppppLps
...sstpppptpLt
..xpppLptttpLt
..xpLpLppppLLs
..spLLLptpLLps
...spLLptpLLps
...spLptppLLpt
...xptpppLLps
...xtppppLLps
...xttpppLLps
...xtpppLLps
...xtpppLLts
...xtpppLpts
...xtpppLpts
...xttppptsx
...xsttttsx
""",
    ),
    "splay": (
        32,
        16,
        """
...........ss
..........xLLs
..........xpLpss
.........xspLpLLs
........xptpLptLs
........xptpLptLps
.......xpptpLtpLps
.......xpptpLtpLps
.......xpptpLptpLt
.......xpptpLptpLs
......spppppLptpLs
...ss.xspppLpptpp
..xpLs.stppppppLs
..xpLpstpppttttps
...spLLppppppptps
...spLLptpppppLps
....spLLLptpppLps
....spLLLppppLps
.....spLLLppLLps
.....xpLLppLLps
.....xpLLpLLts
.....xpppLLLps
....xpppLLLps
....xpppLLLps
....xtpppLLpt
....xtpppLLpt
....xttpppLts
....xsttpptsx
....xstttssx
""",
    ),
    "fork": (
        30,
        16,
        """
............ss
...........xpLs
..........sspLpss
.........xLspLpLLs
........xpLspLptLs
........xpLspLptLp
.......xpLspLptLps
.......xpLtpLptLps
.......xpLtpLptLps
.......xpLtpLptLps
.......xpLppptppLs
...ss..xpLpppLppLs
..xpLs.spLppppppLs
..xpLpssppttttppps
...spLppppppLpptpx
...xpLLptppppppLps
....spLLptpppppLps
.....spLLLpppppLpx
......xpLLLppppLt
......spLLpppLpx
......xtpLLpLps
......xtpLLLLps
......xppLLLpx
......xppLLLpx
......sppLLLpts
......spppLLpts
......xtpppLpts
......xttppptsx
......xsttttssx
""",
    ),
}

# 同一角色正掌原稿即左手，不反读字列。
FRONT = {
    "open": "wave4",
    "pair": "wave5",
    "bend": "wave6",
    "hook": "wave7",
    "cup": "wave8",
}


@lru_cache(None)
def palm(key):
    if key in FRONT:
        return hand(FRONT[key])
    if key not in INKED:
        return hand(key)
    x, y, rows = INKED[key]
    out = Image.new("RGBA", (80, 80))
    for j, row in enumerate(rows.strip().splitlines(), y):
        for i, c in enumerate(row, x):
            if c != ".":
                out.putpixel((i, j), INK[c])
    return out

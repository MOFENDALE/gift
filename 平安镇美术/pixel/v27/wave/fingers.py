"""左手招入。腕心 (40,40)，指尖先垂再向上探出，侧掌翻开才露拇。"""

from functools import lru_cache

from palm import INK, hand
from PIL import Image

# 拇指在画右，手背侧与指腹侧用不同亮带。原生格，不绕腕旋转。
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
        36,
        17,
        """
..........ss
.........sLpx
........spLpx
.......spLptx
.......pLLpss
......spLptLx
......pLptppx
.....spLptppx
.....pLptpLps
....spLptpLpx
....pLLpLpppx
...spLppppptx
...tLptpppptss
..spLptttpLpppx
..pLLpppppLpLpx
..pLLpptpLLLps
.spLLpptpLLps
.tpLLpptpLps
.spLLppptpx
.pLLpppptx
spLLpppttx
spLLppptx
stLLppptx
stpLppptx
stpLppptx
xstpppttx
.xsttttsx
""",
    ),
    "splay": (
        35,
        16,
        """
.........ss
........sLLx
......sspLpx
.....sLLpLpsx
.....pLtpLptpx
....spLtpLptpx
....pLptLptppx
...spLptLptppx
...tLptpLptppx
..spLptpLptppx
..pLptpLppppps
..ppptppLpppsx.ss
..pLpppppppts.sLpx
..pppttttppptspLpx
.spptppppppppLLps
.spLpppppptpLLps
.spLpppptpLLLps
.spLpppppLLLps
..pLLpppLLLps
..spLLppLLpx
...tLLpLLpx
...pLLLpppx
...pLLLpppx
..spLLLpppx
..tpLLppptx
..tpLLppptx
..stLpppttx
..xstppttsx
..xsstttsx
""",
    ),
    "fork": (
        34,
        16,
        """
.......ss
......sLpx
....sspLpss
...sLLpLpsLx
...sLtpLpsLpx
...pLtpLpsLpx
..spLtpLpsLpx
.sppLtpLptLpx
.sLpLtpLptLpx
.sLpLtpLptLpx
.sLppptpppLpx
.spLppLpppLpx..ss
.spLppppppLps.sLpx
.sppppttttppsspLpx
.xpptppLppppppLps
..spLpppppptpLLpx
..spLppppptpLLps
..xpLpppppLLLps
...tLppppLLLpx
...xpLpppLLps
....spLpLLptx
....spLLLLptx
....xpLLLppx
....xpLLLppx
...stpLLLpps
...stpLLppps
...stpLppptx
...xstpppttx
...xssttttsx
""",
    ),
}

# 同一角色原稿：反读字列，保留腕心，避免按图宽翻镜后错一粒。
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
        out = Image.new("RGBA", (80, 80))
        out.paste(hand(FRONT[key]).transpose(Image.Transpose.FLIP_LEFT_RIGHT), (1, 0))
        return out
    if key not in INKED:
        return hand(key)
    x, y, rows = INKED[key]
    out = Image.new("RGBA", (80, 80))
    for j, row in enumerate(rows.strip().splitlines(), y):
        for i, c in enumerate(row, x):
            if c != ".":
                out.putpixel((i, j), INK[c])
    return out

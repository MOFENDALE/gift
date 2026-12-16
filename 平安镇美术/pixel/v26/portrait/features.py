# 近、远眼各一组：眉、睑、瞳、瞳的左端。W 留给眼白与瞳仁。
EYES = {
    23: (
        (".axx/x...d", "..xx/abkkka/.WWWWh/..WWW", "kWk/kiI", 2),
        (".ax/d", ".xx/akkb/WWWh/.WW", "kk/Ik", 1),
    ),
    33: (
        ("..xaax/ax...ax", "...xxx/abkkkkax/.akWWWWa/..hWWWWL/..dhWWL", "kWk/kIk/ix", 4),
        ("..aa/xa", "..xx/.akkkb/xWWWW/.WWWW/..WWd", "kWk/kIk/ix", 2),
    ),
    35: (
        ("..xaaax/ax...dax/.......d", "...xxaa/abkkkkka/.akWWWWWx/..hWWWWWL/..dhWWWL", "kWk/kIk/ii", 5),
        ("..aax/xa", "..axx/.akkkkb/xWWWWW/.LWWWW/..WWWd", "kWk/kIk/ii", 3),
    ),
    41: (
        (
            "...xaaxx/.aa..daax/xd......d",
            "....xxxa/.abkkkkkax/..bkWWWWWka/...WWWWWWWh/...dWWWWWL/....hdxxd",
            "kWk/kIk/iiI",
            6,
        ),
        ("...aax/.ax../x", "...xxa/..akkkkb/.aWWWWWa/.LWWWWW/..LWWWd/....dh", "kWk/kIk/iiI", 4),
    ),
    47: (
        (
            "....aaaxx/..aa...xax/ax.......dx/x",
            ".....xxaa/.abkkkkkkka/..bkkWWWWWkx/..daWWWWWWWa/...dWWWWWWWL/....dWWWWWL/......hxdh",
            "kkWk/IkIk/IkIk/xiiI",
            6,
        ),
        (
            "...aaax/.aa..x/d",
            "...axxa/..akkkkbb/.akWWWWka/.xWWWWWW/.LWWWWWW/..LWWWWd/....hxh",
            "kWk/kIk/kIk/iiI",
            4,
        ),
    ),
}

NOSE = {
    23: ".L/.x",
    33: ".L/.Ld/..x/.d",
    35: ".L/.L/.Ld/..x/.d",
    41: ".L/.L/.Ld/.Ld/..x/.dx",
    47: ".L/.L/.LL/..Ld/..Lx/...x/.dx",
}
LIPS = {
    23: "ccmx/.n",
    33: "x.noo/.xccx/..nF",
    35: "x.nmoo/.dxcca/...oF",
    41: "x..nmmo/.xccccx/...oFL",
    47: "x..onoox/.cmccccx/..donod/....FF",
}

CHEEK = {
    23: "nnd",
    33: ".nhdh/nonnnd",
    35: "..nhhd/nnonnd",
    41: "..ddhhh/.nnnonn/nodhnd",
    47: "..hhdddhd/.nnnnohnh/dnohnond/..dhdd",
}
STUD = {
    23: "yg/cf",
    33: "cyc/gfg/.g",
    35: "cyc/gfg/cyc",
    41: ".yg/cfyc/gygc/.c",
    47: "..gc/.gyyg/cyffy/gyygc/.cgc",
}
DROP = {
    23: "t/v/t",
    33: ".t/tjv/tev/.t",
    35: ".t/tjt/tev/tjv/.t",
    41: ".tt/tjvt/tejt/tjvt/.vt/.t",
    47: "..t/.tvt/tvjjt/tejjv/tvjvt/.tvt/..t",
}

# 半睑、合睑、笑眼；睫尾随眼角，留1粒肤色分开眉骨。
LIDS = {
    23: (("abkka/.dWW", "akkka/..dx", ".akax/ka..d"), ("akk/.Wk", "akb/.d", ".ak/xa")),
    33: (
        ("..xxx/abkkkkx/..dWWWL", "abk...x/..bkkka/....dx", "..akka/akx..ax"),
        (".xx/.akkkb/..WWd", "x...b/.akk", ".akax/x...a"),
    ),
    35: (
        ("...xxx/abkkkkax/.dkWWWWL/...dhxd", "abk....x/..bkkka/...ddx", "...akkkx/akkx...x/..d"),
        ("..xxx/.akkkb/.LWWWh/..hxd", "x....b/.akkk/..dx", ".akkkx/x....b"),
    ),
    41: (
        (
            "...dxxx/.abkkkka/..bkWWWWx/....hxxd",
            ".abk....x/...bkkka/.....dx",
            "....akkka/.akkx...dx/...d",
        ),
        ("..xxa/..akkkkb/.hWWWWx/....xd", "..x...ab/...akk/....d", "..akkka/.x....ak"),
    ),
    47: (
        (
            "....dxxxx/.abkkkkkka/..bkWWWWWWx/...dWWWWL/.....hdxd",
            ".abkk....dx/....bkkkka/......dxx",
            "....xakkka/.akkx....ak/....d.....x",
        ),
        ("...xxx/..akkkka/.aWWWWWb/..LWWWh/....dx", ".x....ab/..akkk/....xd", "..akkkax/.ax....ak/x"),
    ),
}

# 双唇：从右斜到侧面由颊侧收短，不镜像笑涡。
SMILE = {
    23: "x..x/.ac/.n",
    33: "a...x/.cccx/..oF",
    35: "a....x/.cmccx/..noF",
    41: "a.....x/.cmcccx/..nooF",
    47: "ad.....x/.amccccx/..noooF/...FF",
}
LAUGH = {
    23: "accc/.ro",
    33: "accmc/.cWWa/.cmr/..o",
    35: "a..n.c/.aWWWc/.cImc/..mo",
    41: "a..on.c/.aWWWWc/.cIImc/..mrr/..no",
    47: "a..ooo.c/.aWWWWWc/.cFWWWa/..cImmc/..cmrr/...no",
}
ROUND = {
    23: "ac/mo",
    33: ".cx/.aa/.mo",
    35: ".cmx/.aIa/.cmx/..o",
    41: "..cc/.cIIx/.aIcx/..mo",
    47: "..cmx/.cIIax/.aIIIc/.cmrrx/..oo",
}
SOFT = {
    23: "acx/.o",
    33: "x.mx/.cc/..o",
    35: "x.oo/.cccx/..oF",
    41: "x..oo/.xccc/..noF",
    47: "x..noo/.xccccx/..nooF",
}
TIGHT = {23: "xcc", 33: ".ccc/..o", 35: ".xcccx/..nF", 41: ".xcccx/..noF", 47: ".xccccx/..nnoF"}
PART = {
    23: "ccx/.o",
    33: ".cmx/.aa/..o",
    35: ".cmmx/.xaax/..oF",
    41: "..mmx/.xaaa/..ooF",
    47: "..ommo/.xcaaax/..nooF",
}
MOUTH = {
    "calm": LIPS,
    "smile": SMILE,
    "laugh": LAUGH,
    "surprise": ROUND,
    "curious": PART,
    "warm": SOFT,
    "focus": TIGHT,
    "closed": SOFT,
}

# 反应格：柔眼把内角压低一粒；惊喜露出下睑；专注时眉头向鼻侧落。
EXPRESS = {
    "warm": ("..xxxa/abkkkkax/.akWWWWka/..dWWWWL/...hxxd", "..xx/.akkkax/xWWWWk/.LWWWh/..hxd"),
    "smile": ("...xxa/.bkkkkka/akWWWWWkx/..hWWWWL/..nhxxh", "..axx/.akkkkb/xWWWWW/.LWWWW/..hxx"),
    "surprise": (
        "...xxa/.bkkkkka/akWWWWWka/.dWWWWWWL/..hWWWWd/....hxx",
        "..xa/.akkkkb/xWWWWW/LWWWWW/.hWWWd/..hxd",
    ),
    "focus": ("..xxxa/abkkkka/.akWWWWkx/..dWWWWL/...hxxd", "..xx/.akkkkb/xWWWWk/.hWWWd/..hxd"),
}

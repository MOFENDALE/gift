"""按原画曝光表导出小程序与离线预览共用的间隔表。"""
from pathlib import Path
from supper import poses
from reunion import MS
from offer import KEYS
from pounce import BODY, CUES

cues = ",\n    ".join(str([*cue, *BODY[cue[1]][1:5]]) for cue in CUES)

exposure = Path(__file__).parents[2] / 'miniprogram/pages/bainian/exposure.js'
exposure.write_text('// 由 tools/poses/exposure.py 从原画导出，单位毫秒。\n'
                    f'module.exports = {{\n  supper: {[p[0] for p in poses]},\n  reunion: {MS},\n  offer: {[k[0] for k in KEYS]},\n  dumpling: {[list(k[-2:]) for k in KEYS]},\n  pounce: [\n    {cues}\n  ]\n}}\n', 'utf8')

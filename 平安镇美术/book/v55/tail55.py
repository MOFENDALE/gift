"""金绣迎岁。V5.3 尾焰画笔的独立切向谱，30 fps。"""

import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parents[1] / "v53"))
import tail
from scipy.interpolate import CubicSpline

# Unwrapped tangents (root, shaft, bend, plume, flame), then depth control.
# Sample each bend later than its parent, up to four frames at the tip.
# fmt: off
_KEYS = (
    (0,  169,201,259,273,300, 0),
    (9,  169,201,259,273,300, 0),
    (16, 170,204,263,281,320, .15),
    (26, 174,211,268,286,304, .3),
    (35, 168,201,256,267,280, .25),
    (45, 171,206,263,280,311, .25),
    (53, 180,219,269,280,294, .5),
    # Rump drives forward while the flame streams behind, then catches up.
    (62, 168,201,254,266,277, .8),
    (73, 161,188,235,252,267, 1.5),
    (83, 173,190,217,224,239, 2.4),
    (94, 164,181,211,233,257, 2.6),
    (104,171,201,232,245,241, 2.8),
    (114,164,187,219,223,209, 2.4),
    (123,158,176,203,225,247, 2.0),
    (137,165,192,223,233,242, 1.6),
    # Clear the left cheek on the pivot. The root answers the mane first.
    (148,160,180,205,210,230, 1.9),
    (157,179,197,213,211,222, 2.3),
    (165,158,168,191,207,238, 2.4),
    (174,172,194,217,238,250, 2.1),
    (183,165,184,209,218,218, 1.8),
    (195,164,180,205,217,233, 2.1),
    (209,168,191,226,249,273, 1.9),
    # Balance on three paws. First roll the tuft, then pull in the shaft.
    (224,175,211,260,273,303, 1.5),
    (236,160,178,217,240,270, 2.1),
    (249,165,186,224,228,229, 2.2),
    (261,177,210,250,268,275, 1.2),
    (274,171,203,241,255,284, 1.2),
    # Cock the root before takeoff. The airborne plume falls past the root.
    (288,181,211,248,248,247, 1.6),
    (298,197,226,231,226,232, 2.0),
    (303,189,214,223,226,241, 2.1),
    (310,162,182,190,206,231, 2.6),
    (316,166,169,161,165,198, 3.3),
    (322,182,174,149,130,144, 3.7),
    (327,191,190,168,135,110, 3.6),
    (333,195,208,203,176,152, 3.0),
    (340,195,223,238,227,211, 2.4),
    (347,178,206,248,261,273, 1.9),
    (357,158,182,218,247,271, 1.7),
    (366,163,184,205,206,214, 2.0),
    # Bring the arc around the flank as the lion walks into the foreground.
    (378,166,189,213,225,232, 1.9),
    (393,160,175,193,208,228, 2.2),
    (406,166,191,215,220,237, 1.8),
    (417,164,185,209,220,221, 1.5),
    (431,169,199,235,248,254, 1.1),
    (444,177,207,250,262,283, .55),
    (455,167,196,245,256,281, .4),
    (469,169,202,258,274,296, .25),
    (480,175,211,266,273,289, .35),
    (489,171,201,248,257,272, .2),
    (501,165,196,250,271,296, .1),
    (511,169,200,257,268,284, .15),
    (523,177,210,264,271,288, .25),
    (530,177,210,264,272,295, .25),
    (542,165,196,242,256,277, .35),
    (550,167,197,253,270,299, .1),
    (562,171,202,260,273,288, .25),
    (575,167,199,253,264,288, .2),
    (590,169,201,259,273,300, 0),
)
# fmt: on
_curve = CubicSpline([k[0] for k in _KEYS], [k[1:] for k in _KEYS], bc_type="clamped")
_delay = np.array([0.0, 0.75, 1.6, 2.7, 4.0])
_control = np.array([9.0, 15.0, 23.0, 31.0, 39.0])


def setup(p):
    """Set the five local bend controls and depth for tail.brush(img, p)."""
    t = p.t
    data = _curve(np.clip(t - _delay, 0, _KEYS[-1][0]))
    angles = data.diagonal().copy()
    # Follow the coat at the shaft only. The outer tuft keeps its own inertia.
    pitch = np.arctan2(p.chest[1] - p.hip[1], p.chest[0] - p.hip[0])
    tilt = np.degrees(pitch - np.arctan2(12, 248))
    angles[:2] += tilt * np.array([0.43, 0.16])
    p.fan = (tail.SCORE[0, 1:6] - angles) / _control
    p.fan[np.abs(p.fan) < 1e-12] = 0.0
    p.wag = float(data[0, 5])

"""Shared production imports. Each renderer paints in the 1280 x 720 layout."""

import sys
from pathlib import Path

import cv2 as cv

BOOK = Path(__file__).resolve().parents[1]
sys.path.insert(1, str(BOOK / "v56"))
import score  # isort: skip
import body56
import head56
import tail
from score import produce

__all__ = [
    "BOOK",
    "PAPER",
    "body56",
    "head56",
    "produce",
    "score",
    "shadow",
    "stand",
    "tail",
]

cv.setNumThreads(1)
PAPER = produce.PAPER
shadow = produce.movie.paint.shadow


def stand():
    p = score.pose(599)
    p.t = 0
    p.yaw = 1.0
    return p

"""Colour match local edit-model plates only. Input and output are uint8 RGB."""

import cv2
import numpy as np


def warm(rgb):
    r, g, b = cv2.split(rgb)
    red = cv2.subtract(r, g)
    # Lift dense reds without shifting the pale chin or printed dark ink.
    rose = cv2.LUT(red, np.uint8(np.maximum(np.arange(256) - 40, 0) * 0.093))
    return cv2.merge(
        (
            cv2.subtract(r, cv2.convertScaleAbs(rose, alpha=0.4)),
            cv2.add(g, rose),
            cv2.add(b, cv2.convertScaleAbs(rose, alpha=0.72)),
        )
    )


if __name__ == "__main__":
    assert warm(np.array([[[224, 22, 12], [254, 248, 237]]], np.uint8)).tolist() == [
        [[218, 37, 23], [254, 248, 237]]
    ]

"""小院触摸回正。按尾骨各节接住来势，根部先收，梢端随后停稳。"""

import numpy as np
import silk


def prepare(source, f, poses):
    """source 是已解算的完整动作。poses 含触摸格和原站姿或趴姿两端。"""
    if not 0 <= f < len(source) or len(poses) < 4:
        raise ValueError("回正需要有效触摸帧和至少四格姿态")

    lines = (
        silk.spine(source[max(0, f - 1)]),
        silk.spine(source[f]),
        silk.tail.spine(poses[-1]),
    )
    dx, dy, dz = np.diff(lines, axis=1).transpose(2, 0, 1)
    angles = np.stack((np.arctan2(dy, dx), np.arctan2(dz, np.hypot(dx, dy))), axis=2)
    prev, start, end = np.unwrap(angles, axis=0)

    # 第一步只延续来势。梢段减速稍迟，剩余角差按各节不同的时相分完。
    steps = len(poses) - 1
    t = np.arange(steps)[:, None] / (steps - 0.92)
    phase = t + 0.38 * (1 - 2 * silk.T) * t * (1 - t)
    # 低垂时回程最长。提前摊开中段，让接近站姿的外梢有余地刹住。
    ramp = np.minimum(1, np.minimum(phase, 1 - phase) / 0.22)
    weight = ramp * (1 - 0.24 * t)
    carry = (1 - t) ** (5 - 2 * silk.T)
    velocity = carry[:, :, None] * (start - prev)
    remain = end - start - velocity.sum(axis=0)
    velocity += (weight / weight.sum(axis=0))[:, :, None] * remain

    yaw, tilt = (start + velocity[:-1].cumsum(axis=0)).transpose(2, 0, 1)
    planar = np.cos(tilt)
    dr = np.stack((np.cos(yaw) * planar, np.sin(yaw) * planar, np.sin(tilt)), axis=2)
    line = np.empty((steps - 1, len(silk.T) + 1, 3))
    line[:, 0] = [-29, 22, 0]
    line[:, 1:] = line[:, :1] + dr.cumsum(axis=1) * (silk.LENGTH / len(silk.T))

    poses[0].silk = source[f].silk
    for p, local in zip(poses[1:-1], line, strict=True):
        p.silk = local
    poses[-1].silk = None
    return poses

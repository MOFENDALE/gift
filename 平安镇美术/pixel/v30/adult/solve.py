"""复用 V29 时间谱。保留子像素到整个骨架求解完毕，末端接触仍取约定整数。"""

from dataclasses import fields, replace
from itertools import pairwise
from types import FunctionType

from kid import timing
from v29.mom import pose as old


def bind(fn, env):
    # 复用原曲线与关节方程，不改模块字典，不改变同一进程里作对照的旧演员。
    return FunctionType(fn.__code__, env, fn.__name__, fn.__defaults__)


def check_keys(keys):
    assert all(a[0] < b[0] and len(a) == len(b) for a, b in pairwise(keys)), keys


def solver():
    scope = dict(vars(old), round=float)
    for fn in (old.add, old.mix, old.curve, old.step, old.articulate, old.bridge):
        scope[fn.__name__] = bind(fn, scope)
    interpolate = scope["curve"]

    def curve(f, keys, smooth=True):
        check_keys(keys)
        values = interpolate(f, keys, smooth)
        for (a, *start), (b, *end) in pairwise(keys):
            if a <= f <= b:
                assert all(
                    min(x, y) <= v <= max(x, y) for x, y, v in zip(start, end, values)
                ), (f, keys)
                break
        return values

    def pick(f, keys):
        check_keys(keys)
        return old.pick(f, keys)

    def blink(f, beats):
        assert all(a < b for a, b in pairwise(beats))
        return old.blink(f, beats)

    for keys in [*old.BRIDGE, timing.ROOT, timing.WRIST]:
        check_keys(keys)
    # 解肘时沿用握点的连续轨道；合成仍按阿禾已约定的绝对腕点。
    rig = scope["articulate"]

    def connected(f, *args):
        if f < timing.RELEASE:
            x, y = curve(f, timing.WRIST, False)
            args = (*args[:-2], (x - 18, y - 16), args[-1])
        return rig(f, *args)

    scope.update(curve=curve, pick=pick, blink=blink, articulate=connected)
    return scope["bridge"], rig, curve


bridge, articulate, curve = solver()


def snap(obj):
    """Pose 与 Limb 逐个世界点独立落格，不把取整误差传给下一节。"""
    result = {}
    for field in fields(obj):
        value = getattr(obj, field.name)
        if isinstance(value, tuple):
            result[field.name] = tuple(map(round, value))
        elif isinstance(value, float):
            result[field.name] = round(value)
        elif field.name == "foot":
            result[field.name] = snap(value)
        elif field.name == "legs":
            result[field.name] = [snap(side) for side in value]
    return replace(obj, **result)

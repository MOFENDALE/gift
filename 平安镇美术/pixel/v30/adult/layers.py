"""头部保留连续朝向，投影槽切换不让 F252 一帧换掉两只眼睛。"""

from v29.mom import paint

from .solve import bind


def face_key(angle, keys):
    # 收步半眨和摸狮陪看均在朝右的斜侧区；不因偏航越过 56° 就翻正。
    return "between" if 48 <= angle < 57 else paint.pick(angle, keys)


head = bind(paint.head, dict(vars(paint), pick=face_key))
actor = bind(paint.actor, dict(vars(paint), head=head))

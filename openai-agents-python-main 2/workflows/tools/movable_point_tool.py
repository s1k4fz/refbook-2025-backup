from __future__ import annotations

from typing import Sequence, Tuple, Union

from agents import function_tool
from workflows.tools import dsl_builders as dsl


# 说明：可拖拽点使用标准 DSL 标签 <useMovablePoint/>，支持：
# - 初始坐标字面量 [x,y]；
# - 约束 constrain："horizontal"、"vertical"、或函数 id（如 "F"）。

Vector2 = Tuple[float, float]
Vector2Expr = Union[str, Sequence[float]]


def _vec(value: Vector2Expr) -> Tuple[float, float]:
    """将 vector2 表达式规范化为数值二元组，仅用于 initial 生成字面量。

    - 若为字符串（如 "$A" 或 "Example.point"），本工具无法计算坐标值，
      因为 initial 需要字面量，故在此场景下建议上层先解析得到数值；
    - 若为二元数组/元组，则直接转成 (x, y)。
    """

    if isinstance(value, str):
        raise ValueError("initial 需为数值坐标 [x,y]，请先解析表达式再传入")
    xs = list(value)
    if len(xs) != 2:
        raise ValueError("initial 必须是二维坐标 [x,y]")
    return float(xs[0]), float(xs[1])


@function_tool(
    name_override="use_movable_point",
    description_override=(
        "可拖拽点工具：根据 id、初始位置 [x,y] 与约束（horizontal|vertical|函数id）生成 DSL 片段"
        " <useMovablePoint id=\"...\" initial={[x,y]} constrain=\"...\" />"
    ),
)
def create_movable_point(id: str, initial: Vector2Expr, constrain: str) -> str:
    """生成一个可拖拽点的 DSL 片段。

    参数：
    - id: 点的标识（字符串）。
    - initial: 初始位置（vector2 字面量），如 [2,1]。
    - constrain: 约束方式（"horizontal" | "vertical" | 某函数的 id）。

    返回：
    - 形如 <useMovablePoint id="ID" initial={[x,y]} constrain="..." /> 的 DSL 片段字符串。
    """

    x, y = _vec(initial)
    frag = dsl.use_movable_point(point_id=id, initial=(x, y), constrain=constrain)
    return str(frag)



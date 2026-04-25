from __future__ import annotations

from typing import Sequence, Union

from agents import function_tool


# 说明：本文件提供两类直线工具：两点式与点斜式。
# - 支持将“数字/表达式”与“二维坐标/引用”渲染为 DSL 片段；
# - 数字表达式允许：3、1/7、Example.x、$A.x、dist([0,0], $B)；
# - 坐标表达式允许：[x,y]、Example.point、$A；
# - 直接返回 DSL 字符串，交由前端/编译器解析。

NumberExpr = Union[str, float, int]
Vector2Expr = Union[str, Sequence[float]]


def _expr(value: NumberExpr) -> str:
    """将数字/表达式渲染为字符串。字符串按原样视为合法表达式。"""
    if isinstance(value, str):
        return value
    return str(value)


def _vec(value: Vector2Expr) -> str:
    """将 vector2 渲染为表达式：

    - 若为字符串：原样返回（可为 "$A"、"Example.point"、"[1,2]" 等）；
    - 若为序列：渲染为字面量 "[x,y]"；
    """
    if isinstance(value, str):
        return value
    xs = list(value)
    if len(xs) != 2:
        raise ValueError("vector2 must have exactly 2 elements")
    return f"[{_expr(xs[0])}, {_expr(xs[1])}]"


@function_tool(
    name_override="line_through_points",
    description_override=(
        "两点式直线工具：生成 <Line.ThroughPoints id=\"...\" point1={...} point2={...} /> 的 DSL 片段"
    ),
)
def line_through_points(id: str, point1: Vector2Expr, point2: Vector2Expr) -> str:
    """画过 point1 与 point2 的直线。

    参数:
    - id: 直线 id（字符串）。
    - point1: 二维坐标（vector2），支持 [x,y] 或 "$A" / "Example.point"。
    - point2: 二维坐标（vector2），支持 [x,y] 或 "$A" / "Example.point"。
    """

    p1 = _vec(point1)
    p2 = _vec(point2)
    return f'<Line.ThroughPoints id="{id}" point1={{{p1}}} point2={{{p2}}} />'


@function_tool(
    name_override="line_point_slope",
    description_override=(
        "点斜式直线工具：生成 <Line.PointSlope id=\"...\" point={...} slope={...} /> 的 DSL 片段"
    ),
)
def line_point_slope(id: str, point: Vector2Expr, slope: NumberExpr) -> str:
    """画过 point 且斜率为 slope 的直线。

    参数：
    - id: 直线 id（字符串）。
    - point: 二维坐标（vector2），支持 [x,y] 或 "$A" / "Example.point"。
    - slope: 数字/表达式，支持 3、1/7、Example.x、$A.x、dist([0,0], $B) 等。
    """

    pt = _vec(point)
    k = _expr(slope)
    return f'<Line.PointSlope id="{id}" point={{{pt}}} slope={{{k}}} />'



from __future__ import annotations

from typing import Sequence, Union

from agents import function_tool


# 说明：
# 多边形工具：根据若干二维顶点生成一个闭合多边形的 DSL 片段：
#   <Polygon id="..." points={[ [x1,y1], [x2,y2], ... ]} />
#
# 约定与兼容：
# - 顶点可为字面量坐标 [x,y]，也可为引用表达式字符串："$A"、"Example.point"；
# - 本工具仅负责字符串拼装，不做几何合法性校验；
# - 输出使用大写 <Polygon/>，与 Mafs 组件保持一致，后续由编译器/前端渲染。

NumberExpr = Union[str, float, int]
Vector2Expr = Union[str, Sequence[float]]


def _expr(value: NumberExpr) -> str:
    """将数值/表达式渲染为字符串：字符串按原样视为合法表达式。"""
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
        raise ValueError("多边形顶点必须是二维坐标 [x,y]")
    return f"[{_expr(xs[0])}, {_expr(xs[1])}]"


@function_tool(
    name_override="draw_polygon",
    description_override=(
        "多边形工具：根据 id 与若干顶点生成 <Polygon id=\"...\" points={[[x1,y1],...]} /> 的 DSL 片段"
    ),
)
def draw_polygon(id: str, points: Sequence[Vector2Expr]) -> str:
    """生成过给定顶点的闭合多边形 DSL 片段。

    参数：
    - id: 多边形 id（字符串）。
    - points: 顶点列表（vector2[]），支持混合形式：
      - 字面量 [x,y]
      - 引用 "$A"、"Example.point"

    返回：
    - 形如 <Polygon id="ID" points={[ [x1,y1],[x2,y2],... ]} /> 的 DSL 字符串。
      （注意外层 points={...} 包裹数组，数组内为一系列二维坐标）
    """

    if not points:
        raise ValueError("多边形至少需要一个顶点")

    rendered = ",".join(_vec(p) for p in points)
    return f'<Polygon id="{id}" points={{{[{rendered}]}}} />'




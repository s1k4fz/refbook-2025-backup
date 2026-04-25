from __future__ import annotations

from typing import Sequence, Union

from agents import function_tool


# 说明：
# 圆工具：根据圆心 center（vector2）与半径 radius（number/表达式）生成 DSL 片段：
#   <Circle id="..." center={[x,y]} radius={...} />

NumberExpr = Union[str, float, int]
Vector2Expr = Union[str, Sequence[float]]


def _expr(value: NumberExpr) -> str:
    """将数值/表达式渲染为字符串。字符串按原样视为合法表达式。"""
    if isinstance(value, str):
        return value
    return str(value)


def _vec(value: Vector2Expr) -> str:
    """将 vector2 渲染为表达式：

    - 若为字符串：原样返回（可为 "$A"、"Example.point"、"[4,5]" 等）；
    - 若为序列：渲染为字面量 "[x,y]"；
    """
    if isinstance(value, str):
        return value
    xs = list(value)
    if len(xs) != 2:
        raise ValueError("center 必须是二维坐标 [x,y]")
    return f"[{_expr(xs[0])}, {_expr(xs[1])}]"


@function_tool(
    name_override="draw_circle_dsl",
    description_override=(
        "圆工具：生成 <Circle id=\"...\" center={[x,y]} radius={...} /> 的 DSL 片段"
    ),
)
def draw_circle_dsl(id: str, center: Vector2Expr, radius: NumberExpr) -> str:
    """绘制圆心为 center、半径为 radius 的圆（<Circle/> 标签）。

    参数：
    - id: 圆的标识（字符串）。
    - center: 圆心（vector2 或引用），如 [4,5]、$A、Example.point。
    - radius: 半径（number/表达式），如 5、Example.x、dist([0,0], $B)。

    返回：
    - 形如 <Circle id="ID" center={[x,y]} radius={R} /> 的 DSL 片段字符串。
    """

    c = _vec(center)
    r = _expr(radius)
    return f'<Circle id="{id}" center={{{c}}} radius={{{r}}} />'




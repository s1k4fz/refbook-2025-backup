from __future__ import annotations

from typing import Sequence, Union

from agents import function_tool


# 说明：
# 1) 本工具遵循“用户自定义 DSL”规范：普通点使用 <Point /> 标签；
# 2) 坐标/数值参数支持“表达式字符串”与“字面量”两种形式：
#    - 数值可传 1、1/7、PI、Example.x、$A.x、dist([0,0], $B) 等；
#    - 二维坐标可传 [x,y]、Example.point、$A 等；
# 3) 工具直接返回 DSL 片段字符串，由后续 DSL 编译器/渲染端解析。

NumberExpr = Union[str, float, int]


def _expr(value: NumberExpr) -> str:
    """将数值/表达式渲染为 DSL 片段。

    - 若为字符串：认为已是合法表达式，原样返回；
    - 若为数字：转为字面量字符串；
    """

    if isinstance(value, str):
        return value
    return str(value)


@function_tool(
    name_override="draw_point",
    description_override=(
        "普通点工具：根据给定 id 与 (x, y) 生成 DSL 片段 <Point id=\"...\" x={...} y={...} />注意：x、y只能填入固定的定值数字值。"
    ),
)
def draw_point(id: str, x: NumberExpr, y: NumberExpr) -> str:
    """绘制一个位置在 (x, y) 的定点（<Point/> 标签）。

    参数：
    - id: 点的标识（字符串）。
    - x: 横坐标（number/表达式），如 1、1/7、Example.x、$A.x、dist([0,0], $B)。
    - y: 纵坐标（number/表达式），如 2、PI/3、Example.y、$A.y。

    返回：
    - 形如 <Point id="ID" x={X} y={Y} /> 的 DSL 片段字符串。
    """

    x_code = _expr(x)
    y_code = _expr(y)
    return f'<Point id="{id}" x={{{x_code}}} y={{{y_code}}} />'



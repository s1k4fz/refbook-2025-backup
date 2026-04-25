from __future__ import annotations

from agents import function_tool


# 说明：
# 函数工具：根据 id 与“中缀表达式”生成函数图像的 DSL 片段：
#   <Plot id="F" y="sin(x) + x^2 + π" />
#
# 约定：
# - 仅支持“单值函数” y = f(x)（不能用于双值曲线，如同时输出双曲线两支）；
# - 表达式为字符串的中缀形式（如 "sin(x) + x^2 + π"），编译器将自动转换为可执行函数；
# - 可选参数如 domain/color 等，后续需要时可扩展；当前实现按需求只接收 id 与表达式。


@function_tool(
    name_override="draw_function",
    description_override=(
        "函数工具：生成 <Plot id=\"...\" y=\"...\" /> 的 DSL 片段（仅支持单值函数 y=f(x)，不支持双值曲线）"
    ),
)
def draw_function(id: str, expr: str) -> str:
    """根据 id 与中缀表达式生成函数图像 DSL 片段。

    参数：
    - id: 函数 id（字符串），如 "F"。
    - expr: 函数中缀表达式（字符串），如 "sin(x) + x^2 + π"。

    返回：
    - 形如 <Plot id="F" y="sin(x) + x^2 + π" /> 的 DSL 片段字符串。
    """

    # 直接拼装 DSL 片段字符串；编译器会在后续阶段将中缀表达式转为可执行函数
    # 并生成 Plot.OfX 等实际渲染组件。
    return f'<Plot id="{id}" y="{expr}" />'


@function_tool(
    name_override="draw_implicit",
    description_override=(
        "双值/隐式函数工具：生成 <Plot.Implicit id=\"...\" f=\"...\" /> 的 DSL 片段。用于绘制双值或隐式曲线（如双曲线），直接传入中缀表达式 f(x,y)=0 的左侧，如 x^2 - y^2 - 1。"
    ),
)
def draw_implicit(id: str, f: str) -> str:
    """根据 id 与隐式表达式生成双值/隐式曲线的 DSL 片段。

    参数：
    - id: 曲线 id（字符串），如 "F"。
    - f: 隐式表达式（字符串），例如 "x^2 - y^2 - 1" 表示 f(x,y)=0。

    返回：
    - 形如 <Plot.Implicit id="F" f="x^2 - y^2 - 1" /> 的 DSL 片段字符串。
    """

    return f'<Plot.Implicit id="{id}" f="{f}" />'




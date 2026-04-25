from __future__ import annotations

from typing import Sequence, Union

from agents import function_tool


# 与 lines_tools 中的约定保持一致：
# - NumberExpr 允许字符串表达式或数字；
# - Vector2Expr 允许 "Example.point"、"$A" 或 [x,y] 等。
Vector2Expr = Union[str, Sequence[float]]


def _at_expr(value: Vector2Expr) -> str:
    """生成 at 属性的表达式文本（含花括号），用于 <Line.Tangent at={...} />。

    - 字符串：
      - 若以 "$" 开头或包含点号（如 "Example.point"），原样作为表达式；
      - 若为简单标识（如 "P"），自动转为 "$P"，表示该元素的坐标引用。
      - 若形如 "[x,y]" 的字面量，按表达式处理。
    - 序列：
      - 长度为 1 → 视为 [x]；长度为 2 → 视为 [x,y]；其余抛错。
    """
    if isinstance(value, str):
        s = value.strip()
        if s.startswith("["):
            expr = s
        elif s.startswith("$") or ("." in s):
            expr = s
        else:
            expr = f"${s}"
        return f"{{{expr}}}"

    xs = list(value)
    if len(xs) == 1:
        expr = f"[{xs[0]}]"
    elif len(xs) == 2:
        expr = f"[{xs[0]}, {xs[1]}]"
    else:
        raise ValueError("vector2 must have length 1 or 2 for at expression")
    return f"{{{expr}}}"


def _plot_expr(plot: str) -> str:
    """生成 plot 属性的表达式文本（含花括号），用于 <Line.Tangent plot={...} />。

    - 输入一般为函数 id（如 "G"、"T2"），需渲染为 `{G}` 或 `{T2}`；
    - 若已包含花括号则原样返回；若带引号则去掉引号。
    """
    s = plot.strip()
    if s.startswith("{") and s.endswith("}"):
        return s
    if (s.startswith('"') and s.endswith('"')) or (s.startswith("'") and s.endswith("'")):
        s = s[1:-1]
    return f"{{{s}}}"


@function_tool(
    name_override="line_tangent",
    description_override=(
        "切线工具：在给定函数 plot 上过指定 id 的点作切线，"
        "返回 <Line.Tangent plot=\"...\" id=\"...\" /> 的 DSL 片段。\n"
        "参数：plot 为函数标识字符串（如 \"G\"），id 为点的标识（如 \"p1\" 或 \"$P\" 或 \"Example.point\"）。"
    ),
)
def line_tangent(plot: str, id: Vector2Expr) -> str:
    """在函数 `plot` 上，过标识 `id` 的点作切线。

    注意：该点通常可以由可拖拽点（use_movable_point）生成，以实现拖拽移动切线的交互。
    仅生成标准化 DSL 片段字符串，编译与渲染由前端处理。
    """

    at_text = _at_expr(id)
    plot_text = _plot_expr(plot)
    # 与编译器期望保持一致：使用 at 属性而非 id，plot 使用引用形式。
    # 例如：<Line.Tangent plot={T2} at={$P} />
    return f'<Line.Tangent plot={plot_text} at={at_text} />'



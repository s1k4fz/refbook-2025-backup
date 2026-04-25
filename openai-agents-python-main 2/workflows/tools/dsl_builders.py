from __future__ import annotations

from dataclasses import dataclass
from typing import List, Sequence, Tuple


Vector2 = Tuple[float, float]


@dataclass
class DSLFragment:
    """Represents a Mafs DSL fragment (not a full TSX file).

    The fragment is later compiled by the TS compiler in mafs-main/src/dsl/compiler.ts
    into a complete TSX component (with imports and <Mafs> wrapper).
    """

    code: str

    def __str__(self) -> str:  # pragma: no cover - tiny convenience
        return self.code


def join_fragments(*parts: Sequence[DSLFragment | str]) -> DSLFragment:
    code_lines: List[str] = []
    for part in parts:
        for p in part:
            code_lines.append(str(p))
    return DSLFragment("\n".join(code_lines))


# --- Minimal set of builders matching the compiler's supported features ---


def set_viewbox(x_range: Tuple[float, float], y_range: Tuple[float, float], padding: float = 0.5, preserve_aspect_ratio: bool | str = "contain") -> DSLFragment:
    props = [
        f"viewBox={{ x: [{x_range[0]}, {x_range[1]}], y: [{y_range[0]}, {y_range[1]}], padding: {padding} }}",
    ]
    if preserve_aspect_ratio is False:
        props.append("preserveAspectRatio={false}")
    return DSLFragment(f"<Mafs.Config {' '.join(props)} />")


def coordinates_cartesian(subdivisions: int | None = None) -> DSLFragment:
    prop = f" subdivisions={{{subdivisions}}}" if subdivisions is not None else ""
    return DSLFragment(f"<Coordinates.Cartesian{prop} />")


def draw_point(x: float, y: float, color: str | None = None) -> DSLFragment:
    color_prop = f" color={{{color}}}" if color else ""
    return DSLFragment(f"<Point x={{{x}}} y={{{y}}}{color_prop} />")


def draw_circle(center: Vector2, radius: float) -> DSLFragment:
    return DSLFragment(
        f"<Circle center={{{[{center[0]}, {center[1]}]}}} radius={{{radius}}} />"
    )


def draw_line_point_slope(point: Vector2, slope: float) -> DSLFragment:
    return DSLFragment(
        f"<Line.PointSlope point={{{[{point[0]}, {point[1]}]}}} slope={{{slope}}} />"
    )


def draw_line_through_points(p1: Vector2, p2: Vector2) -> DSLFragment:
    return DSLFragment(
        f"<Line.ThroughPoints point1={{{[{p1[0]}, {p1[1]}]}}} point2={{{[{p2[0]}, {p2[1]}]}}} />"
    )


def draw_plot_of_x(plot_id: str, expr: str, domain: Tuple[float, float] | None = None, color: str | None = None) -> DSLFragment:
    id_safe = plot_id
    props: List[str] = [f'id="{id_safe}"', f'y="{expr}"']
    if domain is not None:
        props.append(f"domain={{{[{domain[0]}, {domain[1]}]}}}")
    if color is not None:
        props.append(f"color={{{color}}}")
    return DSLFragment(f"<plot {' '.join(props)} />")


def draw_tangent(plot_id: str, at: Vector2 | Tuple[float] | str) -> DSLFragment:
    if isinstance(at, tuple) and len(at) == 1:
        at_text = f"[{{{at[0]}}}]"
    elif isinstance(at, tuple) and len(at) == 2:
        at_text = f"[{{{at[0]}}}, {{{at[1]}}}]"
    else:
        # assume id reference like "$p" or "p" or "p.point" which compiler recognizes
        at_text = f"{{{at}}}"
    return DSLFragment(f"<Line.Tangent plot={{{plot_id}}} at={at_text} />")


def _fmt_num(n: float) -> str:
    """将数字格式化为稳定的字符串表示，避免出现 `{n}` 这种多余包裹。

    这里不做科学计数法压缩，保持与 0.0/1.0 一致的直观输出。
    """
    return f"{float(n)}"


def use_movable_point(point_id: str, initial: Vector2 = (0.0, 0.0), constrain: str | None = None, color: str | None = None) -> DSLFragment:
    # initial 应输出为: initial={[x, y]}（x/y 为裸数字，不再额外用 { } 包裹）
    vec_literal = f"[{_fmt_num(initial[0])}, {_fmt_num(initial[1])}]"
    # 生成一对大括号包裹整个数组： {...}
    props: List[str] = [f'id="{point_id}"', f'initial={{{vec_literal}}}']
    if constrain:
        props.append(f'constrain="{constrain}"')
    if color:
        props.append(f"color={{{color}}}")
    return DSLFragment(f"<useMovablePoint {' '.join(props)} />")


def let_var(name: str, value_expr: str) -> DSLFragment:
    return DSLFragment(f"<let name={{{name}}} value={{{value_expr}}} />")


# 我们在不更改已有实现的前提下，为每个函数补充中文注释，便于理解与后续维护。
#
# 约定：
# - 这里的返回值 DSLFragment.code 是“片段”，由 mafs-main/src/dsl/compiler.ts 统一补全 import 与 <Mafs> 包裹；
# - 各 builder 只做字符串拼装，不做语义校验，语义由编译器与前端承担；
# - 坐标、表达式的合法性由上层与编译器保证；
#



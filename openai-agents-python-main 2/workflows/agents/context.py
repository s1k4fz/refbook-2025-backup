from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Literal, Optional


@dataclass
class MathElement:
    """数学元素的抽象描述。

    kind: 元素类型，如 "point" | "line" | "circle" | "function" | "polygon" 等。
    id:   元素标识符（如 O、L、F、ABC）。
    data: 与该元素相关的结构化数据（坐标、半径、表达式、斜率……）。
    """

    kind: Literal[
        "point", "movable_point", "line", "circle", "function", "polygon"
    ]
    id: str
    data: Dict[str, Any] = field(default_factory=dict)


@dataclass
class WorkflowContext:
    """工作流上下文，在解题与讲解过程中传递共享状态。

    - dsl_fragments: DSL 片段集合（字符串），由各个工具生成与累积；
    - solution_steps: 题解步骤，以自然语言记录；
    - elements: 识别出的数学元素清单；
    - data: 其他临时/结构化数据，如中间计算结果、命名常量等。
    """

    dsl_fragments: List[str] = field(default_factory=list)
    solution_steps: List[str] = field(default_factory=list)
    elements: List[MathElement] = field(default_factory=list)
    data: Dict[str, Any] = field(default_factory=dict)

    def add_dsl(self, *fragments: str) -> None:
        """将若干 DSL 片段追加到上下文中。"""
        for frag in fragments:
            if frag and isinstance(frag, str):
                self.dsl_fragments.append(frag)



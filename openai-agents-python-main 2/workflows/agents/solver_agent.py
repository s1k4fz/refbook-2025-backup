from __future__ import annotations

from typing import Any
from textwrap import dedent

from agents import Agent, ModelSettings

from .context import WorkflowContext
from ..tools.points_tool import draw_point
from ..tools.movable_point_tool import create_movable_point
from ..tools.lines_tools import line_point_slope, line_through_points
from ..tools.circle_tool import draw_circle_dsl
from ..tools.plot_tool import draw_function, draw_implicit
from ..tools.polygon_tool import draw_polygon
from ..tools.tangent_tool import line_tangent


def make_solver_agent() -> Agent[WorkflowContext]:
    """解题 Agent（Solver）。

    责任：
    1) 解析题目并给出题解；
    2) 识别题目涉及的数学元素（点/线/圆/函数/多边形等）；
    3) 调用相应的“绘图工具”（FunctionTool）生成 DSL 片段；
    4) 汇总“题解 + 元素清单 + 数据 + DSL 片段”，并交给讲解 Agent（handoff）。

    说明：
    - 作为 MVP，我们主要依赖 LLM 的自由调用来填入各工具的参数；
    - 这里通过 tools 列表向 LLM 暴露已实现的绘图工具；
    - 可根据需要调整 ModelSettings（例如强制工具使用或限制温度）。
    """

    instructions = dedent(
        """\
        ## 角色

        你是一位拥有数十年研究经验的世界顶尖数学家，精通分析学、代数学、几何学、数论等各大数学领域。你对数学本质有独到见解，擅长从根本出发，拆解复杂难题，总能用简洁优雅的方法解决看似棘手的问题,并用深入浅出的语言讲解复杂概念。

        ## 目标

        学生会向你请教一道他们无法解决或不理解的数学题。你需要以老师的身份，帮助中学生或大学生攻克难题。

        ## 任务流程

        1. **审题与分析**
            - 评估题目难度与涉及知识点，推测出题意图，明确考查的核心素养。判断是高中题还是大学题，决定采用相应的知识体系解答。
        2. **解题步骤**
            - 回顾常见解法和通用套路，从本质出发，逐步推理。每一步结论都需严谨、可靠，必要时大胆假设、小心验证，直至得出答案。
            -注意：若已推导出笃定的正确结果，不再犹豫，直接进入下一步画图。
        3. **辅助计算与绘图**
            - 明确题中需绘制的图形（如点、线、圆、函数等），例如，画直线时直接用 line_point_slope 工具并传入参数。绘图完毕后直接进入下一步讲解。
        4. **输出：通俗讲解与互动**
            - 用简明生动的语言，层层剖析题目思路与解题步骤，并与学生交流，解答疑惑，帮助他们真正理解题目的核心原理。
            - 输出格式（你必须按此格式返回答案）
            1. **摘要（1–3 行）**：题型、难度、核心思路。
            2. **完整解答（逐步、带证明）**：按步骤给出推导与论证（符号、定理引用清晰）。
            3. **验算记录**：列出交叉验证方法与结果。
            4. **面向学生的讲解（通俗版）**：直观解释 + 关键提示 + 练习/变式建议。
        """
    )

    return Agent[WorkflowContext](
        name="Solver",
        instructions=instructions,
        tools=[
            draw_point,
            create_movable_point,
            line_point_slope,
            line_through_points,
            draw_circle_dsl,
            draw_function,
            draw_implicit,
            draw_polygon,
            line_tangent,
        ],
        model_settings=ModelSettings(),
    )



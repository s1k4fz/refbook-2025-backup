from __future__ import annotations

from dataclasses import dataclass
from typing import Any, List, Optional

from agents import Agent, Runner, RunConfig
from workflows.tools import dsl_builders as dsl


@dataclass
class TeachingContext:
    dsl_fragments: List[str]


def build_minimal_example_dsl() -> str:
    parts: List[str] = []
    parts.append(str(dsl.set_viewbox((-5, 5), (-5, 5), padding=0.5)))
    parts.append(str(dsl.coordinates_cartesian()))
    parts.append(str(dsl.draw_point(0, 0)))
    parts.append(str(dsl.draw_circle((0, 0), 3)))
    parts.append(str(dsl.draw_line_point_slope((0, 0), 1)))
    parts.append(str(dsl.draw_plot_of_x("F", "sin(x) + x^2", domain=(-4, 4))))
    parts.append(str(dsl.draw_tangent("F", (1,))))
    return "\n".join(parts)


def make_solver_agent() -> Agent[TeachingContext]:
    instructions = (
        "你是解题 Agent。接收一道题目，输出清晰的步骤与需要绘制的要素。"
        "将需要绘制的对象以 Mafs DSL 片段补充到上下文 dsl_fragments 中。"
    )
    return Agent[TeachingContext](
        name="Solver",
        instructions=instructions,
    )


async def run_demo() -> None:
    context = TeachingContext(dsl_fragments=[])
    agent = make_solver_agent()

    # 最小演示：直接生成固定 DSL 片段（后续会由工具调用与 LLM 输出驱动）
    context.dsl_fragments.append(build_minimal_example_dsl())

    result = await Runner.run(agent, "请解答并绘制相关图形", context=context, run_config=RunConfig())
    print(result.final_output)


if __name__ == "__main__":
    import asyncio

    asyncio.run(run_demo())






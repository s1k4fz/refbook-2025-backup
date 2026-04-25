from __future__ import annotations

from agents import Agent, ModelSettings

from .context import WorkflowContext


def make_explainer_agent() -> Agent[WorkflowContext]:
    """讲解/答疑 Agent（Explainer）。

    责任：
    - 基于 Solver 汇总的上下文（题解 + 元素清单 + 计算数据 + DSL 片段），与用户进行持续的问答与讲解；
    - 不强制结束，由用户决定是否继续；
    - 需要时可继续调用绘图工具进行增量绘制（本 MVP 先不暴露工具，保持纯讲解）。
    """

    instructions = (
        "你是讲解 Agent。\n"
        "- 基于 context 中的题解与元素数据，逐步解答用户的问题；\n"
        "- 解释每一步推导与作图的由来，必要时可回顾已生成的 DSL 片段含义；\n"
        "- 鼓励用户追问直到完全理解为止；\n"
        "- 回答使用清晰、简洁、分点的表达方式。"
    )

    return Agent[WorkflowContext](
        name="Explainer",
        instructions=instructions,
        model_settings=ModelSettings(),
    )



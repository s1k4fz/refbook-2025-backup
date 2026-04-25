from __future__ import annotations

import asyncio
from typing import AsyncIterator

from agents import Agent, Runner, SQLiteSession

from ..agents.context import WorkflowContext
from ..agents.solver_agent import make_solver_agent
from ..config.api_loader import apply_provider_to_agent, load_provider
from pathlib import Path


async def run_workflow_streamed(user_problem: str) -> AsyncIterator[str]:
    """以单 Agent 流式方式运行完整工作流（审题→解题→工具绘制→答疑）。

    调整说明：
    - 弃用独立的 Explainer，统一由解题 Agent 承担讲解与答疑；
    - 解题 Agent 持有全部绘图工具，因而在流式阶段同样“可见并可调用工具”。
    """

    context = WorkflowContext()
    # 统一仅使用解题 Agent（其已暴露全部绘图工具）
    agent: Agent[WorkflowContext] = make_solver_agent()

    # 从配置加载外部模型提供方（MVP：钱多多）
    cfg_path = Path(__file__).parent.parent / "config" / "api_config.json"
    try:
        provider = load_provider(cfg_path)
        apply_provider_to_agent(agent, provider)
    except Exception:
        # 配置失败则继续使用默认设置
        pass

    # 单阶段流式：直接从用户题目开始，允许解题+调用工具+讲解/答疑
    stream = Runner.run_streamed(agent, user_problem, context=context)
    async for event in stream.stream_events():
        # 简要输出工具调用与结果，便于观察“工具是否可见/可用”
        ev_name = getattr(event, "name", "")
        if ev_name == "tool_called":
            try:
                tool_item = getattr(event, "item", None)
                tool_name = getattr(getattr(tool_item, "raw_item", None), "name", None)
                if tool_name:
                    yield f"[ToolCalled] {tool_name}\n"
            except Exception:
                pass
        elif ev_name == "tool_output":
            try:
                tool_out = getattr(event, "item", None)
                output = getattr(tool_out, "output", None)
                if isinstance(output, str):
                    yield f"[ToolOutput] {output}\n"
            except Exception:
                pass

        # 输出最终回答
        if getattr(event, "type", "") == "response.completed":
            if stream.final_output:
                yield f"[Answer]\n{stream.final_output}\n"
        # 也可以选择转发 event，或使用 results API 聚合


def run_workflow_sync(user_problem: str) -> str:
    """同步运行：返回合并后的答案文本（便于在非异步环境演示）。"""

    async def _inner() -> str:
        chunks: list[str] = []
        async for token in run_workflow_streamed(user_problem):
            chunks.append(token)
        return "".join(chunks)

    return asyncio.get_event_loop().run_until_complete(_inner())



async def run_workflow_chat_streamed(user_inputs: AsyncIterator[str]) -> AsyncIterator[str]:
    """持久教学对话：用户多轮输入→同一解题 Agent 持续作答与作图（无限期，直到上游断流）。

    - 维护单一 `SQLiteSession` 保持对话上下文（历史消息与 DSL 片段）；
    - 每一轮将用户输入交给 `Runner.run_streamed`，并转发工具调用与最终回答；
    - 上游结束（StopAsyncIteration）即退出。
    """

    context = WorkflowContext()
    agent: Agent[WorkflowContext] = make_solver_agent()

    # 加载外部提供方（失败则使用默认模型）
    cfg_path = Path(__file__).parent.parent / "config" / "api_config.json"
    try:
        provider = load_provider(cfg_path)
        apply_provider_to_agent(agent, provider)
    except Exception:
        pass

    session = SQLiteSession(session_id="teaching-session")

    async for user_msg in user_inputs:
        stream = Runner.run_streamed(agent, user_msg, context=context, session=session)
        async for event in stream.stream_events():
            ev_name = getattr(event, "name", "")
            if ev_name == "tool_called":
                try:
                    tool_item = getattr(event, "item", None)
                    tool_name = getattr(getattr(tool_item, "raw_item", None), "name", None)
                    if tool_name:
                        yield f"[ToolCalled] {tool_name}\n"
                except Exception:
                    pass
            elif ev_name == "tool_output":
                try:
                    tool_out = getattr(event, "item", None)
                    output = getattr(tool_out, "output", None)
                    if isinstance(output, str):
                        yield f"[ToolOutput] {output}\n"
                except Exception:
                    pass

            if getattr(event, "type", "") == "response.completed":
                if stream.final_output:
                    yield f"[Answer]\n{stream.final_output}\n"


from __future__ import annotations

"""
命令行端到端调试脚本（MVP）

用途：
- 接受用户题目输入，先运行“解题 Agent”（Solver），打印详细事件与工具调用日志；
- 显示已累计的 DSL 片段（由工具返回）；
- 切换到“讲解 Agent”（Explainer），进入对话 REPL，持续回答用户问题（可多轮）。

说明：
- 本脚本仅在命令行输出日志，不负责前端渲染；
- 模型接入与 API 网关配置来自 workflows/config/api_config.json；
- 参考官方文档：
  - 模型与选择: https://openai.github.io/openai-agents-python/models/
  - Agents/Runner/结果/流式/工具/上下文: 
    https://openai.github.io/openai-agents-python/ref/agent/
    https://openai.github.io/openai-agents-python/ref/run/
    https://openai.github.io/openai-agents-python/ref/results/
    https://openai.github.io/openai-agents-python/ref/stream_events/
    https://openai.github.io/openai-agents-python/ref/tool/
    https://openai.github.io/openai-agents-python/ref/run_context/
"""

import argparse
import asyncio
import json
import sys
from pathlib import Path
from typing import Any

from agents import Runner, RunHooks, RunConfig
from agents.run import ModelInputData, CallModelData
from agents.memory import SQLiteSession

from workflows.agents.context import WorkflowContext
from workflows.agents.solver_agent import make_solver_agent
from workflows.config.api_loader import apply_provider_to_agent, load_provider
from agents import set_default_openai_key


class DebugHooks(RunHooks[WorkflowContext]):
    """调试用 Hooks：在工具执行前后打印详细信息，并自动收集工具输出为 DSL 片段。

    约定：
    - 若工具返回字符串（通常是 DSL 片段），则追加到 context.dsl_fragments；
    - 同时在控制台输出工具的输入/输出，便于观测。
    """

    async def on_tool_start(self, context, agent, tool) -> None:
        print(f"\n[HOOK] 工具开始: agent={agent.name}, tool={getattr(tool, 'name', tool)}")

    async def on_tool_end(self, context, agent, tool, result) -> None:
        print(f"[HOOK] 工具结束: agent={agent.name}, tool={getattr(tool, 'name', tool)}")
        # 将字符串结果视为 DSL 片段收集
        if isinstance(result, str):
            try:
                context.context.add_dsl(result)
                print(f"[HOOK] 已追加 DSL 片段: {result}")
            except Exception as e:  # 兜底，避免调试失败
                print(f"[HOOK] 追加 DSL 片段失败: {e}")


def _build_context_header(problem: str | None, ctx: WorkflowContext) -> str:
    """将 WorkflowContext 与原题目压缩为可读的系统提示，便于下一 Agent 使用。"""
    lines = []
    if problem:
        lines.append(f"[题目]\n{problem}")
    if ctx.solution_steps:
        lines.append("[题解步骤]")
        for i, step in enumerate(ctx.solution_steps, 1):
            lines.append(f"{i}. {step}")
    if ctx.elements:
        lines.append("[元素清单]")
        for e in ctx.elements:
            lines.append(f"- kind={e.kind}, id={e.id}, data={e.data}")
    if ctx.data:
        lines.append("[结构化数据]")
        try:
            lines.append(json.dumps(ctx.data, ensure_ascii=False))
        except Exception:
            lines.append(str(ctx.data))
    if ctx.dsl_fragments:
        lines.append("[DSL 片段]")
        for frag in ctx.dsl_fragments:
            lines.append(frag)
    return "\n".join(lines)


def _make_filter(problem: str | None, ctx: WorkflowContext):
    def _filter(payload: CallModelData[Any]) -> ModelInputData:
        header = _build_context_header(problem, ctx)
        # 将上下文头部拼接到 system prompt 前
        instructions = (header + "\n\n" + (payload.model_data.instructions or "")).strip()
        return ModelInputData(input=payload.model_data.input, instructions=instructions)

    return _filter


async def run_agent_streamed(agent, user_input: str, context: WorkflowContext, title: str, *, problem_for_header: str | None, session: SQLiteSession) -> str:
    """以流式方式运行单个 Agent，逐字显示输出与思考过程。"""

    print(f"\n===== {title} - 开始 =====")

    hooks = DebugHooks()
    streamed = Runner.run_streamed(
        agent,
        user_input,
        context=context,
        hooks=hooks,
        run_config=RunConfig(tracing_disabled=True, call_model_input_filter=_make_filter(problem_for_header, context)),
        session=session,
    )

    print("[AI 输出]", end="", flush=True)
    current_content = ""
    reasoning_content = ""
    
    async for event in streamed.stream_events():
        # 处理原始流式事件（从 raw_response_event.data 中提取）
        if hasattr(event, "data") and hasattr(event.data, "type"):
            inner_event = event.data
            event_type = inner_event.type
            
            # 已确认事件结构正确，移除调试输出
            
            # 处理文本增量（逐字显示）
            if event_type == "response.output_text.delta":
                delta = getattr(inner_event, "delta", None)
                if delta:
                    print(delta, end="", flush=True)
                    current_content += delta
                    
            # 处理推理增量（思考过程）
            elif event_type == "response.reasoning_summary_text.delta":
                delta = getattr(inner_event, "delta", None)
                if delta:
                    if not reasoning_content:  # 第一次推理输出
                        print(f"\n[思考过程] ", end="", flush=True)
                    print(delta, end="", flush=True)
                    reasoning_content += delta
            
            # 处理推理文本增量（第三方平台）
            elif event_type == "response.reasoning_text.delta":
                delta = getattr(inner_event, "delta", None)
                if delta:
                    if not reasoning_content:  # 第一次推理输出
                        print(f"\n[思考过程] ", end="", flush=True)
                    print(delta, end="", flush=True)
                    reasoning_content += delta
                    
            # 处理工具调用参数增量
            elif event_type == "response.function_call_arguments.delta":
                delta = getattr(inner_event, "delta", None)
                if delta:
                    print(delta, end="", flush=True)

        # 处理语义事件
        name = getattr(event, "name", None)
        if name:
            if name == "tool_called":
                print(f"\n[工具执行中...]", end="", flush=True)
            elif name == "tool_output":
                print(f" 完成", flush=True)

    print()  # 换行结束
    final = streamed.final_output or current_content
    print(f"===== {title} - 结束 =====\n")
    return final


async def run_agent_once(agent, user_input: str, context: WorkflowContext, title: str, *, problem_for_header: str | None, session: SQLiteSession) -> str:
    """非流式运行单个 Agent，打印关键信息并返回最终输出。"""

    print(f"\n===== {title} - 开始（非流式） =====")

    hooks = DebugHooks()
    result = await Runner.run(
        agent,
        user_input,
        context=context,
        hooks=hooks,
        run_config=RunConfig(tracing_disabled=True, call_model_input_filter=_make_filter(problem_for_header, context)),
        session=session,
    )

    print("[RESULT] 最终输出:\n" + (str(result.final_output) if result.final_output is not None else ""))
    print("[RESULT] 新生成项数量:", len(result.new_items))
    print(f"===== {title} - 结束（非流式） =====\n")
    return str(result.final_output or "")


def print_context_summary(ctx: WorkflowContext) -> None:
    """输出上下文里的关键信息，便于调试与核对。"""

    print("\n===== 上下文汇总 =====")
    print(f"DSL 片段数量: {len(ctx.dsl_fragments)}")
    for i, frag in enumerate(ctx.dsl_fragments, 1):
        print(f"  [{i}] {frag}")
    print(f"题解步骤: {len(ctx.solution_steps)} 条")
    if ctx.solution_steps:
        for i, step in enumerate(ctx.solution_steps, 1):
            print(f"  Step {i}: {step}")
    print(f"元素清单: {len(ctx.elements)} 个")
    for e in ctx.elements:
        print(f"  - kind={e.kind}, id={e.id}, data={e.data}")
    print("====================\n")


async def main_async(problem: str) -> None:
    # 1) 载入配置并初始化单个 Agent（解题 + 讲解一体）
    context = WorkflowContext()
    solver = make_solver_agent()
    session = SQLiteSession(session_id="debug-session")

    cfg_path = Path(__file__).parents[1] / "config" / "api_config.json"
    try:
        provider = load_provider(cfg_path)
        apply_provider_to_agent(solver, provider)
        # 兜底：设置默认 OpenAI API key（仅用于意外回退到默认提供方时，避免缺 key 报错）
        try:
            set_default_openai_key(provider.api_key, use_for_tracing=False)
        except Exception:
            pass
        print(f"[INFO] 模型提供方: {provider.name}, base_url={provider.base_url}, model={provider.default_model}")
    except Exception as e:
        print(f"[WARN] 加载模型配置失败（将使用默认设置）: {e}")

    # 2) 先运行 Solver（流式，显示思考过程与工具调用）
    solver_final = await run_agent_streamed(solver, problem, context, title="解题阶段 Solver", problem_for_header=problem, session=session)
    context.data["solver_final_output"] = solver_final
    print_context_summary(context)

    # 3) 进入持续对话（同一解题 Agent 继续答疑与增量作图）
    print("进入讲解/答疑阶段（Solver 持续对话），输入你的问题；输入 `exit` 退出。\n")
    while True:
        try:
            user_q = input("你: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n[INFO] 结束会话。")
            break
        if user_q.lower() in {"exit", "quit"}:
            print("[INFO] 结束会话。")
            break
        if not user_q:
            continue

        # 尝试流式；若第三方不返回标准完成事件，回退非流式
        try:
            _ = await run_agent_streamed(solver, user_q, context, title="讲解/答疑（Solver）", problem_for_header=problem, session=session)
        except Exception as e:
            print(f"[WARN] 流式失败，回退非流式: {e}")
            _ = await run_agent_once(solver, user_q, context, title="讲解/答疑（回退，Solver）", problem_for_header=problem, session=session)


def main() -> None:
    parser = argparse.ArgumentParser(description="多智能体教学工作流 - 命令行调试脚本")
    parser.add_argument("problem", nargs="?", default=None, help="题目内容，若为空将从标准输入读取")
    args = parser.parse_args()

    if args.problem is None:
        print("请输入题目（回车提交）：")
        try:
            problem = sys.stdin.readline().strip()
        except Exception:
            problem = ""
    else:
        problem = args.problem

    if not problem:
        print("[ERROR] 未提供题目。示例：python -m workflows.examples.cli_debug_workflow \"过点(1,2)斜率为3的直线\"")
        sys.exit(1)

    asyncio.run(main_async(problem))


if __name__ == "__main__":
    main()



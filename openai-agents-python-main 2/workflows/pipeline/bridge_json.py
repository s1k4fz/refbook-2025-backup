from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path


# 确保可以导入本仓库的 agents SDK（src/agents）与 workflows 包
ROOT = Path(__file__).resolve().parents[2]
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))
# 让 `workflows` 顶层包可被导入
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# 统一标准输出编码为 UTF-8，避免 Windows 控制台编码问题（如 gbk 无法编码）
try:
    sys.stdout.reconfigure(encoding='utf-8')  # type: ignore[attr-defined]
    sys.stderr.reconfigure(encoding='utf-8')  # type: ignore[attr-defined]
except Exception:
    pass


def format_error_message(error: Exception) -> str:
    raw = str(error).strip() or error.__class__.__name__
    error_name = error.__class__.__name__.lower()
    if "timeout" in error_name or "timed out" in raw.lower():
        return (
            "模型服务请求超时。请检查网络/代理是否能访问当前模型网关，"
            "或稍后重试；如果持续出现，请在 workflows/config/api_config.json 中确认 base_url、模型和额度状态。"
        )
    return raw


async def main_async(problem: str) -> None:
    # 延迟导入，避免路径污染；同时尽量以 JSON 错误返回而不是抛出栈
    try:
        from agents import Runner, RunConfig  # type: ignore
        from agents.memory import SQLiteSession  # type: ignore
        from workflows.agents.context import WorkflowContext  # type: ignore
        from workflows.agents.solver_agent import make_solver_agent  # type: ignore
        from workflows.config.api_loader import load_provider, apply_provider_to_agent  # type: ignore
    except Exception as e:
        print(json.dumps({"type": "error", "message": f"import failed: {e}"}, ensure_ascii=False), flush=True)
        print(json.dumps({"type": "done"}, ensure_ascii=False), flush=True)
        return

    context = WorkflowContext()
    agent = make_solver_agent()

    # 按需加载外部提供方配置（失败则忽略，使用默认）
    cfg_path = Path(__file__).parents[1] / "config" / "api_config.json"
    try:
        provider = load_provider(cfg_path)
        apply_provider_to_agent(agent, provider)
    except Exception:
        pass

    session = SQLiteSession(session_id="bridge-session")

    stream = Runner.run_streamed(
        agent,
        problem,
        context=context,
        session=session,
        run_config=RunConfig(tracing_disabled=True),
    )

    try:
        async for event in stream.stream_events():
            try:
                # 语义事件（工具调用/输出）
                name = getattr(event, "name", None)
                if name == "tool_called":
                    tool_item = getattr(event, "item", None)
                    tool_name = getattr(getattr(tool_item, "raw_item", None), "name", None)
                    if tool_name:
                        print(json.dumps({"type": "tool_called", "tool": tool_name}, ensure_ascii=False), flush=True)
                    continue
                elif name == "tool_output":
                    tool_out = getattr(event, "item", None)
                    output = getattr(tool_out, "output", None)
                    if isinstance(output, str):
                        print(json.dumps({"type": "tool_output", "output": output}, ensure_ascii=False), flush=True)
                    continue

                # 底层模型流式事件（增量输出/推理等）
                data = getattr(event, "data", None)
                ev_type = getattr(data, "type", None)
                if ev_type in (
                    "response.output_text.delta",
                    "response.reasoning_summary_text.delta",
                ):
                    delta = getattr(data, "delta", None)
                    if delta:
                        print(json.dumps({"type": ev_type, "delta": delta}, ensure_ascii=False), flush=True)
                    continue

                # 完成事件
                if getattr(event, "type", "") == "response.completed":
                    final = stream.final_output or ""
                    print(json.dumps({"type": "response.completed", "final": final}, ensure_ascii=False), flush=True)
                    continue
            except Exception as e:  # 保底输出错误，避免中断
                print(json.dumps({"type": "error", "message": format_error_message(e)}, ensure_ascii=False), flush=True)
    except Exception as e:
        print(json.dumps({"type": "error", "message": format_error_message(e)}, ensure_ascii=False), flush=True)

    # 流结束
    print(json.dumps({"type": "done"}, ensure_ascii=False), flush=True)


def main() -> None:
    if len(sys.argv) < 2:
        print(json.dumps({"type": "error", "message": "missing problem argument"}, ensure_ascii=False))
        sys.exit(1)

    problem = " ".join(sys.argv[1:]).strip()
    if not problem:
        print(json.dumps({"type": "error", "message": "empty problem"}, ensure_ascii=False))
        sys.exit(1)

    try:
        asyncio.run(main_async(problem))
    except KeyboardInterrupt:
        pass
    except Exception as e:
        # 顶层兜底，避免把 Python 栈直接暴露给上游
        print(json.dumps({"type": "error", "message": format_error_message(e)}, ensure_ascii=False))
        print(json.dumps({"type": "done"}, ensure_ascii=False))


if __name__ == "__main__":
    main()



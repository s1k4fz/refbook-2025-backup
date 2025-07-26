# Workflow of the Teacher Module

import asyncio
import logging
from agents import Agent, Runner, set_default_openai_key
from typing import * # type: ignore

from ..core import datatype
from ..core.rate_limiter import rate_limited_agent_call
from .assistant import assistant_agent
from .solution import solution_agent
from .suggestion import suggestion_agent

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

async def _run_agent(
    agent: Agent,
    origin_input: Any,
    debug: bool = False,
    max_retries: int = 3,
) -> datatype.Response:
    """Run the agent asynchronously until successful or max retries reached."""
    
    result = datatype.Response(
        status_code='failure',
        value=None
    )

    input_data = "Input:\n"
    if isinstance(origin_input, list):
        input_data += "\n".join(f"- {str(item)}" for item in origin_input)
    else:
        input_data += f"- {origin_input}"

    if debug:
        print(f"Running agent: {agent.name}")
        print(f"Input data:\n{input_data}")

    for attempt in range(max_retries):
        try:
            # 使用速率限制包装器
            async def agent_call():
                return await Runner.run(agent, input_data)
            
            rsp = await rate_limited_agent_call(
                agent_call, 
                agent_name=agent.name
            )
            result.status_code = 'success'
            result.value = rsp.final_output
            break

        except Exception as e:
            if attempt < max_retries - 1:
                wait_time = (attempt + 1) * 10  # 减少等待时间
                print(f"Attempt {attempt + 1} failed: {e}. 等待 {wait_time}秒 后重试...")
                await asyncio.sleep(wait_time)
            else:
                print(f"All attempts failed: {e}.")
                result.status_code = 'failure'
                result.value = str(e)

    return result

async def run_workflow(
    start_message: str
) -> datatype.Response:
    """Execute the teacher workflow."""
    
    logging.info("🚀 开始Teacher工作流")
    logging.info(f"📝 输入问题: {start_message[:100]}...")
    
    rsp = datatype.Response(
        status_code='failure',
        value=None
    )

    chat_histories: list[datatype.Solution] = []

    async def _generate_solution(
        agent: Agent,
    ):
        """Generate a solution using the agent based on chat histories."""
        nonlocal chat_histories
        try:
            # 基于聊天历史生成解决方案
            result = await _run_agent(
                agent,
                f"Chat histories (also called CONTEXT):\n{str(chat_histories)}"
            )

            assert result.status_code == 'success' and isinstance(result.value, datatype.Solution), "Can't generate solution." 
            chat_histories.append(result.value)

        except Exception as e:
            print(f"Error generating solution: {e}")
            return None

    # Step 1: Generate initial solution based on the original question
    logging.info("🔍 步骤1: 生成初始解决方案...")
    result = await _run_agent(
        solution_agent,
        f"Generate a solution for the following question: {start_message}"
    )
    if result.status_code == 'success' and isinstance(result.value, datatype.Solution):
        chat_histories.append(result.value)
        logging.info("✅ 初始解决方案生成完成")
    else:
        logging.error("❌ 初始解决方案生成失败")
        return rsp

    # Step 2: Debate rounds with rate limiting
    logging.info("🔍 步骤2: 开始辩论环节...")
    for i in range(2):
        logging.info(f"🔄 开始辩论轮次 {i + 1}/2")
        
        # 顺序执行建议代理和解决方案代理，避免并发冲突
        logging.info("   📝 建议代理思考中...")
        await _generate_solution(suggestion_agent)
        
        # 在两个代理调用之间减少间隔
        await asyncio.sleep(5)  # 从10秒减少到5秒
        
        logging.info("   💡 解决方案代理回应中...")
        await _generate_solution(solution_agent)
        
        logging.info(f"✅ 辩论轮次 {i + 1} 完成")
        
        # 轮次间等待时间减少
        if i < 1:  # 最后一轮不等待
            logging.info("⏱️  等待15秒后进行下一轮辩论...")
            await asyncio.sleep(15)  # 从30秒减少到15秒

    # Step 3: Conclude
    logging.info("🔍 步骤3: 生成最终答案...")
    result = await _run_agent(assistant_agent, chat_histories, debug=True)
    if result.status_code == 'failure':
        logging.error("❌ 最终答案生成失败")
        rsp.value = 'assistant'
    else:
        logging.info("🎉 Teacher工作流完成")
        rsp.status_code = 'success'
        rsp.value = result.value

    return rsp

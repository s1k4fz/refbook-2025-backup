from .requirement import requirement_disambiguation_agent
from .resource import resource_fetching_agent
from .outline import outline_generation_agent
from .filling import filling_agent
from .prettier import prettier_agent
from ..core import datatype
from ..core.rate_limiter import rate_limited_agent_call, OptimizedBatchProcessor

from agents import Agent, Runner, RunResult
from pydantic import * # type: ignore
from typing import Any
import asyncio
import logging

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

async def _run_agent(
    agent: Agent,
    input_data: Any,
    max_retries: int = 3,
) -> datatype.Response:
    """异步运行Agent，直到成功或达到最大重试次数，支持速率限制"""

    result = datatype.Response(
        status_code='failure',
        value=None
    )

    for attempt in range(max_retries):
        try:
            # 使用速率限制包装器
            async def agent_call():
                return await Runner.run(agent, str(input_data))
            
            rsp = await rate_limited_agent_call(
                agent_call, 
                agent_name=agent.name
            )
            result.status_code = 'success'
            result.value = rsp.final_output
            break

        except Exception as e:
            if attempt < max_retries - 1:
                wait_time = (attempt + 1) * 10  # 递增等待时间
                print(f"Attempt {attempt + 1} failed: {e}. 等待 {wait_time}秒 后重试...")
                await asyncio.sleep(wait_time)
            else:
                print(f"All attempts failed: {e}.")
                result.status_code = 'failure'
                result.value = str(e)

    return result

STEP_AMOUNT = 4
MARKDOWN_AVAILABLE = False

async def run_workflow(
    start_message: str
) -> datatype.Response:
    """执行工作流"""
    
    logging.info("🚀 开始Refbook工作流")
    logging.info(f"📝 输入: {start_message[:100]}...")

    # 步骤1: 获取需求
    logging.info("🔍 步骤1: 需求消歧中...")
    rsp = await _run_agent(requirement_disambiguation_agent, start_message)
    if rsp.status_code == 'failure':
        logging.error("❌ 需求消歧失败")
        rsp.value = 'requirement_disambiguation'
        return rsp
    logging.info("✅ 需求消歧完成")

    # 步骤2: 获取资源
    logging.info("🔍 步骤2: 资源获取中...")
    rsp = await _run_agent(resource_fetching_agent, rsp.value)
    if rsp.status_code == 'failure':
        logging.error("❌ 资源获取失败")
        rsp.value = 'resource_fetching'
        return rsp
    logging.info("✅ 资源获取完成")

    # 步骤3: 生成大纲
    logging.info("🔍 步骤3: 大纲生成中...")
    rsp = await _run_agent(outline_generation_agent, rsp.value)
    if rsp.status_code == 'failure':
        logging.error("❌ 大纲生成失败")
        rsp.value = 'outline_generation'
        return rsp
    logging.info("✅ 大纲生成完成")

    # 步骤4: 填充内容 - 使用优化的批处理
    logging.info("🔍 步骤4: 内容填充中...")
    assert isinstance(rsp.value, datatype.Book), "Expected Book type from outline generation"
    book: datatype.Book = rsp.value

    # 收集所有需要填充的knowledge
    knowledge_list = []
    
    for chapter in book.chapters:
        for topic in chapter.topics:
            for knowledge in topic.knowledges:
                knowledge_list.append(knowledge)
    
    logging.info(f"📝 需要填充 {len(knowledge_list)} 个知识点")
    
    if knowledge_list:
        # 使用优化的批处理器 - 用户友好设置
        batch_processor = OptimizedBatchProcessor(
            max_concurrent=3,    # 提高并发数到3
            batch_interval=20    # 大幅减少批次间隔到20秒
        )
        
        async def process_knowledge(knowledge):
            """处理单个知识点"""
            try:
                input_content = knowledge.title
                if hasattr(knowledge, 'content') and knowledge.content:
                    input_content = knowledge.content
                
                result = await _run_agent(filling_agent, input_content)
                
                if result.status_code == 'success':
                    if isinstance(result.value, str):
                        knowledge.content = result.value
                    else:
                        knowledge.content = str(result.value)
                    return True
                else:
                    print(f"❌ 知识点填充失败: {knowledge.title}")
                    return False
                    
            except Exception as e:
                print(f"❌ 处理知识点异常 '{knowledge.title}': {str(e)}")
                return False
        
        try:
            # 批处理所有知识点，每批3个
            results = await batch_processor.process_batch(
                knowledge_list, 
                process_knowledge, 
                batch_size=3
            )
            
            success_count = sum(1 for r in results if r)
            logging.info(f"✅ 完成知识点填充: {success_count}/{len(knowledge_list)} 成功")
            
            # 如果成功率太低，返回失败
            if success_count < len(knowledge_list) * 0.7:  # 70%成功率阈值
                logging.error("❌ 知识点填充成功率过低")
                rsp.status_code = 'failure'
                rsp.value = 'filling'
                return rsp
                
        except Exception as e:
            logging.error(f"❌ 批处理过程异常: {str(e)}")
            rsp.status_code = 'failure'
            rsp.value = 'filling'
            return rsp    
    
    # 成功完成所有步骤
    rsp.status_code = 'success'
    logging.info("🎉 Refbook工作流完成")

    if not MARKDOWN_AVAILABLE:
        logging.info("📄 返回原始格式")
        rsp.value = str(book)
        return rsp

    logging.info("🔍 步骤5: 格式美化中...")
    markdown_rsp = await _run_agent(prettier_agent, book)
    if markdown_rsp.status_code == 'failure':
        logging.error("❌ 格式美化失败")
        rsp.value = 'prettier'
        return rsp
    
    logging.info("✅ 格式美化完成")
    rsp.value = markdown_rsp.value
    return rsp

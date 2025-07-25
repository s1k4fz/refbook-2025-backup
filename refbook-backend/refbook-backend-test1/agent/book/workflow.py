# Refbook Generation Workflow
# The workflow itself works as follows with some sub-agents:
# 1. Receives a set of answers to some specific questions.
#    The quesions are listed here:
#    - Problem 1: What kind of knowledge do you want to learn?
#    - Problem 2: What did you learn about this knowledge before? 
#                 What kind of foundation do you have at present?
#    - Problem 3: What level do you want to achieve in this knowledge?
#                 What kind of people do you want to be, a professor, a master or a starter?
#    - Problem 4 : What other requirements do you want to tell us in order to improve your study plan?
#                 For example, how many hours do you want to spend on this knowledge per week?
#                 Do you prefer to learn with more exercises or more theory description?
#                 (keywords split by spaces)
#
# 2. Analyses what kind of knowledge the student needs to learn, and provides why does the student need to learn this knowledge.
# 3. Fetch the knowledge from the MCP server. Collect the knowledge into a list.
# 4. Generate a brief summary of the knowledge that fetched from the MCP server.
# 5. Generate a catalog of the knowledge that fetched from the MCP server.
#    The catalog should include 3 layers, from the First Layer(general) to the Third Layer(specific).
# 6. Traverse all the Third Layer, repeat the Step 2 to Step 3 in order to generate a specific and detailed content for the final book.
# 7. Generate the Second Layer based on the content of the Third Layer.
# 8. Generate the First Layer based on the content of the Second Layer and the Third Layer.
# 9. Generate the name of the final book based on the content of the First Layer, Second Layer, and Third Layer.
# 10. Turn the content of the final book into a Markdown-formatted text.
# 11. Return the Markdown-formatted text as the final output of the workflow to the student.

import asyncio
from agents import Agent, Runner, set_default_openai_key
from agents.exceptions import ModelBehaviorError
from pydantic import ValidationError
import logging

from agent.book import datatype, sub_agent

# 设置日志记录
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AgentGenerationFailedException(Exception):
    """当Agent在多次重试后仍然无法生成有效结果时抛出此异常"""
    def __init__(self, agent_name: str, attempts: int, last_error: str):
        self.agent_name = agent_name
        self.attempts = attempts
        self.last_error = last_error
        super().__init__(f"Agent '{agent_name}' 在 {attempts} 次尝试后生成失败，最后错误: {last_error}")

async def run_agent_with_retry(
    agent: Agent, 
    input_data: str, 
    output_type: type, 
    max_retries: int = 3,
    agent_name: str = "Unknown"
):
    """
    运行agent并在失败时重试，如果全部失败则抛出特殊异常
    
    Args:
        agent: 要运行的agent
        input_data: 输入数据
        output_type: 期望的输出类型
        max_retries: 最大重试次数
        agent_name: agent名称，用于日志记录
    
    Returns:
        成功解析的输出结果
        
    Raises:
        AgentGenerationFailedException: 在所有重试都失败后抛出
    """
    last_exception = Exception("所有重试都失败了")
    
    for attempt in range(max_retries):
        try:
            logger.info(f"尝试运行 {agent_name}，第 {attempt + 1} 次")
            result = await Runner.run(agent, input=input_data)
            output = result.final_output_as(output_type)
            logger.info(f"{agent_name} 运行成功")
            return output
            
        except (ModelBehaviorError, ValidationError, Exception) as e:
            last_exception = e
            logger.warning(f"{agent_name} 第 {attempt + 1} 次尝试失败: {str(e)}")
            
            if attempt < max_retries - 1:
                logger.info(f"等待后重试 {agent_name}...")
                await asyncio.sleep(1)  # 等待1秒后重试
            else:
                logger.error(f"{agent_name} 在 {max_retries} 次尝试后仍然失败")
    
    # 如果所有重试都失败，抛出特殊异常
    raise AgentGenerationFailedException(agent_name, max_retries, str(last_exception))

async def init_workflow() -> None:
    """
    Initialize the workflow by setting the default OpenAI key.
    """
    # Load Key
    with open("api_key.txt") as f:
        set_default_openai_key(f.read().strip())
    
    # Initialize mcp servers
    # await sub_agent.mcp_server_fetch.connect()


async def disambiguate_resources(
    messages: list[str]
) -> list[datatype.Resource]:
    """
    分析学生的原始消息，并将其转化为指定的格式

    Args:
        messages (list[str]): 学生的原始消息列表
        - messages[0] (str): 学生想学习的知识类型
        - messages[1] (str): 学生在该方面的基础 / 之前的学习经历
        - messages[2] (str): 学生想达到的水平 / 目标
        - messages[3] (str): 学生的其他要求，例如每周学习时间，学习方式偏好等（关键词用空格分隔）

    Returns:
        list[datatype.Resource]: 转化后的资源列表
    """

    formatted_input = f"""
    下面是该学生的具体情况
    1. 学生想学习的知识类型: {messages[0]}
    2. 学生在该方面的基础 / 之前的学习经历: {messages[1]}
    3. 学生想达到的水平 / 目标: {messages[2]}
    4. 学生的其他要求，例如每周学习时间，学习方式偏好等（关键词用空格分隔）: {messages[3]}

    请你根据他的躯体情况，分析他需要学习的知识类型，并提供你认为的为什么他要学习这个知识的理由。
    """

    return await run_agent_with_retry(
        sub_agent.resource_disambiguation_agent,
        formatted_input,
        list[datatype.Resource],
        agent_name="resource_disambiguation_agent"
    )

async def disambiguate_resources_from_text(
    text: str
) -> list[datatype.Resource]:
    """
    分析由Book结构转化来的文本，根据该文本优化知识点的提取
    
    Args:
        text (str): Book结构转化来的文本

    Returns:
        list[datatype.Resource]: 优化后的资源列表
    """
    formatted_input = f"""
    下面是由Book结构转化来的文本:
    {text}

    请你根据这个文本，给出优化后的资源列表，并提供你认为的为什么要引用这些资源的理由。
    """

    return await run_agent_with_retry(
        sub_agent.resource_disambiguation_agent,
        formatted_input,
        list[datatype.Resource],
        agent_name="resource_disambiguation_agent_from_text"
    )

async def fetch_single_resource(
    resource: datatype.Resource
) -> datatype.FetchingResponse:
    """
    根据单个资源从MCP服务器获取知识内容
    
    Args:
        resource (datatype.Resource): 单个资源

    Returns:
        datatype.FetchingResponse: 获取的知识内容
    """

    formatted_input = f"""
    下面是经过初步分析 要获取的资源之一
    - 资源类型: {resource.query_keyword}, 理由: {resource.reasoning}
    
    请你根据这个理由，自行判定选取该资源是否合理有效。
    若你认为该理由合理，请你通过MCP服务器[mcp_server_fetch]访问互联网以获取该资源的详细内容。
    若你认为该理由不合理，请你跳过该资源。
    """

    return await run_agent_with_retry(
        sub_agent.fetching_agent,
        formatted_input,
        datatype.FetchingResponse,
        agent_name="fetching_agent"
    )

async def fetch_resources(
    resources: list[datatype.Resource]
) -> list[datatype.FetchingResponse]:
    """
    根据资源列表从MCP服务器获取知识内容

    Args:
        resources (list[datatype.Resource]): 资源列表

    Returns:
        list[datatype.FetchingResponse]: 获取的知识内容列表
    """

    fetch_tasks = [fetch_single_resource(resource) for resource in resources]
    return await asyncio.gather(*fetch_tasks)

async def generate_book_layer3(
    all_knowledge: list[datatype.FetchingResponse],
    is_first_fetch: bool = True
) -> list[datatype.BookThirdLayer]:
    """
    根据获取的知识内容生成书籍的第三层结构，即具体的知识点

    Args:
        all_knowledge (list[datatype.FetchingResponse]): 获取的所有知识内容列表
        is_first_fetch (bool): 是否是第一次获取知识内容，默认为True

    Returns:
        list[datatype.BookThirdLayer]: 生成的书籍第三层结构列表
    """

    formatted_input = f"\n下面是获取的知识内容列表:\n"
    for knowledge, index in zip( all_knowledge, range(len(all_knowledge)) ):
        print(f">> {knowledge}")
        formatted_input += f"知识点 {index + 1}:\n"
        formatted_input += f"- 知识点角度: {knowledge.aspect}\n"
        if is_first_fetch:
            formatted_input += f"- 知识点摘要: {knowledge.summary}\n"
        else:
            formatted_input += f"- 知识点内容: {knowledge.content}\n"
        formatted_input += f"- 知识点来源: {knowledge.source}\n\n"

    if is_first_fetch:
        formatted_input += """
        请你根据获取的知识内容，生成书籍的第三层结构，即具体的知识点。
        注意：本次为首次生成，因此请生成知识点摘要
        """
    else:
        formatted_input += """
        请你根据获取的知识内容，生成书籍的第三层结构，即具体的知识点。
        注意：本次为第二次生成，因此请生成知识点详细内容
        """

    return await run_agent_with_retry(
        sub_agent._layer3_agent,
        formatted_input,
        list[datatype.BookThirdLayer],
        agent_name="layer3_agent"
    )

async def generate_book_layer2(
    layer3_data: list[datatype.BookThirdLayer],
) -> list[datatype.BookSecondLayer]:
    """
    根据第三层结构生成书籍的第二层结构，即辅导书小单元的标题概括与导入

    Args:
        layer3_data (list[datatype.BookThirdLayer]): 第三层结构数据

    Returns:
        datatype.BookSecondLayer: 生成的书籍第二层结构
    """

    formatted_input = f"\n下面是书籍的第三层结构数据:\n"
    for layer3, index in zip(layer3_data, range(len(layer3_data))):
        formatted_input += f"知识点 {index + 1}:\n"
        formatted_input += f"- 知识点标题: {layer3.title}\n"
        formatted_input += f"- 知识点内容:\n"
        formatted_input += f"  - 内容导入: {layer3.final_content_introduction}\n"
        formatted_input += f"  - 具体知识点介绍/解释: {layer3.final_content_explanation}\n"
        formatted_input += f"  - 结尾: {layer3.final_content_conclusion}\n\n"
    formatted_input += """
    请你根据书籍的第三层结构数据，生成书籍的第二层结构，即每个小单元的标题概括与导入。
    """

    return await run_agent_with_retry(
        sub_agent._layer2_agent,
        formatted_input,
        list[datatype.BookSecondLayer],
        agent_name="layer2_agent"
    )

async def generate_book_layer1(
    layer2_data: list[datatype.BookSecondLayer],
) -> list[datatype.BookFirstLayer]:
    """
    根据第二层结构生成书籍的第一层结构，即书籍目录大单元的标题概括与导入

    Args:
        layer2_data (list[datatype.BookSecondLayer]): 第二层结构数据

    Returns:
        list[datatype.BookFirstLayer]: 生成的书籍第一层结构列表（2-3个大单元）
    """

    formatted_input = f"\n下面是书籍的第二层结构数据:\n"
    for layer2, index in zip(layer2_data, range(len(layer2_data))):
        formatted_input += f"小单元 {index + 1}:\n"
        formatted_input += f"- 小单元标题: {layer2.title}\n"
        formatted_input += f"- 小单元内容导入: {layer2.introduction}\n"
        formatted_input += f"- 包含的第三层结构:\n"
        for layer3 in layer2.third_layers:
            formatted_input += f"  - {layer3.title}\n"
        formatted_input += "\n"
    formatted_input += """
    请你根据书籍的第二层结构数据，生成书籍的第一层结构，即书籍目录大单元的标题概括与导入。
    """

    return await run_agent_with_retry(
        sub_agent._layer1_agent,
        formatted_input,
        list[datatype.BookFirstLayer],
        agent_name="layer1_agent"
    )

async def generate_book_layer0(
    layer1_data: list[datatype.BookFirstLayer],
) -> datatype.Book:
    """
    根据第一层结构生成书籍的最终内容，即书籍的标题

    Args:
        layer1_data (list[datatype.BookFirstLayer]): 第一层结构数据列表（2-3个大单元）

    Returns:
        Book: 书籍的结构
    """

    formatted_input = f"""
    下面是书籍的第一层结构数据:
    """
    for layer1, index in zip(layer1_data, range(len(layer1_data))):
        formatted_input += f"大单元 {index + 1}:\n"
        formatted_input += f"- 大单元标题: {layer1.title}\n"
        formatted_input += f"- 包含的第二层结构:\n"
        for layer2 in layer1.second_layers:
            formatted_input += f"  - {layer2.title}\n"
            formatted_input += f"    - 小单元内容导入: {layer2.introduction}\n"
            formatted_input += f"    - 包含的第三层结构:\n"
            # Include third layers for each second layer
            if layer2.third_layers:
                for layer3 in layer2.third_layers:
                    formatted_input += f"      - {layer3.title}\n"
            else:
                pass # 那就出问题了
        formatted_input += "\n"
    formatted_input += """
    请你根据书籍的第一层结构数据，生成辅导书的标题。
    """
    
    return await run_agent_with_retry(
        sub_agent._layer0_agent,
        formatted_input,
        datatype.Book,
        agent_name="layer0_agent"
    )

async def generate_book(
    messages: list[str]
) -> datatype.Book:
    """
    生成最终辅导书

    Args:
        messages (list[str]): 学生的原始消息列表

    Returns:
        datatype.Book: 生成的最终辅导书结构
    """

    first_resource_disambiguation = await disambiguate_resources(messages)
    print(">> Disambiguated Resources:", first_resource_disambiguation)
    first_fetching_response = await fetch_resources(first_resource_disambiguation)
    print(">> Fetched Resources:", first_fetching_response)
    first_layer3_data = await generate_book_layer3(first_fetching_response, is_first_fetch=True)
    print(">> Generated Layer 3 Data:", first_layer3_data)
    first_layer2_data = await generate_book_layer2(first_layer3_data)
    print(">> Generated Layer 2 Data:", first_layer2_data)
    first_layer1_data = await generate_book_layer1(first_layer2_data)
    print(">> Generated Layer 1 Data:", first_layer1_data)
    first_book = await generate_book_layer0(first_layer1_data)
    print(">> Generated First Book:", first_book)

    final_resource_disambiguation = await disambiguate_resources_from_text(str(first_book))
    print(">> Final Resource Disambiguation:", final_resource_disambiguation)
    final_resources = await fetch_resources(final_resource_disambiguation)
    print(">> Final Fetched Resources:", final_resources)
    final_layer3_data = await generate_book_layer3(final_resources, is_first_fetch=False)
    print(">> Generated Final Layer 3 Data:", final_layer3_data)
    final_layer2_data = await generate_book_layer2(final_layer3_data)
    print(">> Generated Final Layer 2 Data:", final_layer2_data)
    final_layer1_data = await generate_book_layer1(final_layer2_data)
    print(">> Generated Final Layer 1 Data:", final_layer1_data)
    final_book = await generate_book_layer0(final_layer1_data)
    print(">> Final Book", final_book)

    return final_book

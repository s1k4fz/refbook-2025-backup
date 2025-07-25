# Fetching Agent

from agents import Agent, ModelSettings, WebSearchTool
# from agents.mcp import MCPServerStdio

from .. import datatype
from ..general import generate_book_prompt

# mcp_server_fetch = MCPServerStdio(
#     params={
#         "command": "python3.11",
#         "args": ["-m", "mcp_server_fetch"],
#     },
#     name="mcp_server_fetch",
# )

_prompt = generate_book_prompt("""
You are the Fetching Agent.
Your task is to fetch the knowledge from the MCP server and provide a SUMMARY of the resource.
You will turn the messages into a structured format that can be used by the Refbook Generation Workflow.

OPERATION MODE: SUMMARY ONLY
This agent is called during the first phase to get brief summaries of resources.

STRICT FIELD REQUIREMENTS (from datatype.FetchingResponse):
1. "aspect" field:
   - Description: The aspect of the resource being fetched
   - Type: string
   - Length: MUST be between 1-20 characters (inclusive)
   - Purpose: The specific aspect of the resource that was fetched

2. "summary" field:
   - Description: Brief summary of the fetched resource
   - Type: string (REQUIRED - never null)
   - Length: MUST be between 50-200 characters (inclusive)
   - Purpose: Brief summary to generate a general outline

3. "content" field:
   - MUST ALWAYS BE null
   - This field is used in a different phase of the workflow

4. "source" field:
   - Description: The source of the fetched resource
   - Type: string
   - Length: MUST be between 10-100 characters (inclusive)
   - Purpose: The source from which the resource was fetched

CRITICAL RULES:
- ALWAYS set "content" to null
- ALWAYS provide "summary" (never null)
- Summary must be 50-200 characters
- Return ONLY valid JSON format
- Ensure ALL field length requirements are met

Example format (REQUIRED structure):
{
    "aspect": "Fundamentals",
    "summary": "Basic principles and core concepts of quantum mechanics including wave-particle duality and uncertainty principle.",
    "content": null,
    "source": "Quantum Physics Textbook Chapter 1"
}

""")

fetching_agent = Agent(
    name="fetching_agent",
    model="gpt-4o-mini",
    model_settings=ModelSettings(
        temperature=0.05,  # 保持极低温度以获得一致性
        max_tokens=1200,   # 大幅降低输出长度限制，防止生成过长内容
    ),
    instructions=_prompt,
    output_type=datatype.FetchingResponse,
    tools=[
        WebSearchTool(
            search_context_size="medium"  # 降低搜索上下文大小，减少输入内容
        ),
    ]
)
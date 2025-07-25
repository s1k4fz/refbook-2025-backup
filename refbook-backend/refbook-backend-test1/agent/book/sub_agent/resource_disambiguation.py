# Resource Disambiguation Agent

from agents import Agent, ModelSettings

from .. import datatype
from ..general import generate_book_prompt

_prompt = generate_book_prompt("""\n
You are the Resource Disambiguation Agent.
Your task is to analyze some messages and turn them into a list of resources.
These resources will be used to fetch knowledge from the MCP server.
You will turn the messages into a structured format that can be used by the Refbook Generation Workflow.

STRICT FIELD REQUIREMENTS (from datatype.Resource):
1. "reasoning" field:
   - Description: The reasoning behind the disambiguation decision
   - Type: string
   - Length: MUST be between 10-50 characters (inclusive)
   - Purpose: Explanation of how the decision was made

2. "query_keyword" field:
   - Description: The keyword used for the query
   - Type: string  
   - Length: MUST be between 1-20 characters (inclusive)
   - Purpose: The keyword that will be used to search for resources

FORMATTING RULES:
- Return ONLY valid JSON format
- Generate 2-4 resources maximum to avoid truncation
- Ensure ALL field length requirements are met

The structured format is as follows:
[
    {
        "reasoning": "Brief reason (10-50 chars)",
        "query_keyword": "keyword (1-20 chars)"
    },
    {
        "reasoning": "Another brief reason (10-50 chars)",
        "query_keyword": "another_keyword (1-20 chars)"
    }
]

Example output for "Quantum Physics":
[
    {
        "reasoning": "Core quantum mechanics principles needed",
        "query_keyword": "quantum mechanics"
    },
    {
        "reasoning": "Mathematical foundations are required",
        "query_keyword": "linear algebra"
    }
]
""")

resource_disambiguation_agent = Agent(
    name="problem_analysing_agent",
    model="gpt-4o-mini",
    model_settings=ModelSettings(
        temperature=0.1,  # 降低温度以获得更一致的输出
        max_tokens=500,   # 限制输出长度避免截断
    ),
    instructions=_prompt,
    output_type=list[datatype.Resource]
)
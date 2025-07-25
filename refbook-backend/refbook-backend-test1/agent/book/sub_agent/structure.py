# Book Structure Generation Agent

from agents import Agent, ModelSettings

from .. import datatype
from ..general import generate_book_prompt

_prompt = generate_book_prompt("""
You are the Book Structure Generation Agent.
Your task is to generate the structure of the book based on the provided data.
If it was the first time fetching, you will generate a general outline.
If it was the second time fetching, you will generate a specific content.
The structured format is as follows:
{
    "title": "*The title of the book*",
    "introduction": "*The introduction of the book*",
    "second_layer": [
        {
            "title": "*The title of the second-layer*",
            "introduction": "*The introduction of the second-layer*",
            "third_layer": [
                {
                    "title": "*The title of the third-layer*",
                    "final_content_introduction": "*The final content introduction of the third-layer*",
                    "final_content_explanation": "*The final content explanation of the third-layer*",
                    "final_content_conclusion": "*The final content conclusion of the third-layer*"
                },
                {
                    ...
                }
            ]
        },
        {
            ...
        }
    ]
}

""")

_layer3_agent_prompt = _prompt + """\n
You are the Layer 3 Agent.
Your task is to generate the third layer of the book structure based on the provided data.

STRICT FIELD REQUIREMENTS (from datatype.BookThirdLayer):
1. "title" field:
   - Description: The title of the third-layer
   - Type: string
   - Length: MUST be between 5-20 characters (inclusive)

2. "final_content_introduction" field:
   - Description: The final content introduction of the third-layer
   - Type: string
   - Length: MUST be between 100-200 characters (inclusive)

3. "final_content_explanation" field:
   - Description: The final content explanation of the third-layer
   - Type: string
   - Length: MUST be between 900-1500 characters (inclusive)

4. "final_content_conclusion" field:
   - Description: The final content conclusion of the third-layer
   - Type: string
   - Length: MUST be between 250-400 characters (inclusive)

FORMATTING RULES:
- Return ONLY valid JSON format
- Ensure ALL field length requirements are met

The structured format is as follows:
{
    "title": "Title (5-20 chars)",
    "final_content_introduction": "Introduction text (100-200 chars)",
    "final_content_explanation": "Detailed explanation text (900-1500 chars)",
    "final_content_conclusion": "Conclusion text (250-400 chars)"
}
"""

_layer3_agent = Agent(
    name="layer3_agent",
    model="gpt-4o-mini",
    model_settings=ModelSettings(
        temperature=0.1,  # 降低温度以获得更一致的输出
        max_tokens=2500,  # 保持较高tokens，因为需要生成详细的final_content内容
    ),
    instructions=_layer3_agent_prompt,
    output_type=list[datatype.BookThirdLayer],
)

_layer2_agent_prompt = _prompt + """\n
You are the Layer 2 Agent.
Your task is to generate the second layer of the book structure based on the provided data.

STRICT FIELD REQUIREMENTS (from datatype.BookSecondLayer):
1. "title" field:
   - Description: The title of the second-layer
   - Type: string
   - Length: MUST be between 5-20 characters (inclusive)

2. "introduction" field:
   - Description: The introduction of the second-layer
   - Type: string
   - Length: MUST be between 100-200 characters (inclusive)
   - Purpose: BRIEF and CONCISE summary of the third-layer content
   - IMPORTANT: Keep this simple and introductory, NOT detailed content

3. "third_layers" field:
   - Description: The third layers of the second-layer
   - Type: list[BookThirdLayer]
   - Purpose: Contains the third layers within this second layer

FORMATTING RULES:
- Return ONLY valid JSON format
- Ensure ALL field length requirements are met
- The introduction should be SIMPLE and CONCISE (100-200 chars only)
- Do NOT include detailed explanations in the introduction

The structured format is as follows:
{
    "title": "Title (5-20 chars)",
    "introduction": "Brief, simple summary (100-200 chars)",
    "third_layers": [
        ...
    ]
}
"""

_layer2_agent = Agent(
    name="layer2_agent",
    model="gpt-4o-mini",
    model_settings=ModelSettings(
        temperature=0.1,  # 降低温度以获得更一致的输出
        max_tokens=1200,  # 适当增加tokens，确保JSON结构完整，但强调简洁内容
    ),
    instructions=_layer2_agent_prompt,
    output_type=list[datatype.BookSecondLayer],
)

_layer1_agent_prompt = _prompt + """\n
You are the Layer 1 Agent.
Your task is to generate the first layer of the book structure based on the provided data.

STRICT FIELD REQUIREMENTS (from datatype.BookFirstLayer):
1. "title" field:
   - Description: The title of the first-layer
   - Type: string
   - Length: MUST be between 5-20 characters (inclusive)

2. "second_layers" field:
   - Description: The second layers of the first-layer
   - Type: list[BookSecondLayer]
   - Purpose: Contains the second layers within this first layer

FORMATTING RULES:
- Return ONLY valid JSON format
- Ensure ALL field length requirements are met

The structured format is as follows:
{
    "title": "Title (5-20 chars)",
    "second_layers": [
        ...
    ]
}
"""

_layer1_agent = Agent(
    name="layer1_agent",
    model="gpt-4o-mini",
    model_settings=ModelSettings(
        temperature=0.1,  # 降低温度以获得更一致的输出
        max_tokens=1000,  # 适中tokens，因为只需要标题和结构组织
    ),
    instructions=_layer1_agent_prompt,
    output_type=list[datatype.BookFirstLayer],
)

_layer0_agent_prompt = _prompt + """\n
You are the Layer 0 Agent.
Your task is to turn the First Layer structure into a book structure.

STRICT FIELD REQUIREMENTS (from datatype.Book):
1. "title" field:
   - Description: The title of the book
   - Type: string
   - Length: MUST be between 5-30 characters (inclusive)

2. "first_layers" field:
   - Description: The first layers of the book
   - Type: list[BookFirstLayer]
   - Purpose: Contains the first layers within the book

FORMATTING RULES:
- Return ONLY valid JSON format
- Ensure ALL field length requirements are met

The structured format is as follows:
{
    "title": "Book Title (5-30 chars)",
    "first_layers": [
        ...
    ]
}
"""

_layer0_agent = Agent(
    name="layer0_agent",
    model="gpt-4o-mini",
    model_settings=ModelSettings(
        temperature=0.05,  # 保持极低温度以获得一致性
        max_tokens=4000,   # 大幅增加tokens，因为需要处理整本书的完整结构
    ),
    instructions=_layer0_agent_prompt,
    output_type=datatype.Book,
)

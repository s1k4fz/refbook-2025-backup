import json
from typing import * # type: ignore
from pydantic import * # type: ignore
from typing_extensions import Self

class Requirement(BaseModel):
    """
    The requirement of the student, used to fetch suitable resources for the student.
    """

    query_keyword: str = Field(
        ...,
        description="The keyword to search for resources.",
        max_length=20
    )

    reasoning_for_keyword: str = Field(
        ...,
        description="The reasoning for why the student chooses the keyword, used to understand the student's thought process.",
        max_length=50
    )

    def __str__(self) -> str:
        return json.dumps(self.model_dump(), indent=4, ensure_ascii=False)

class Resource(BaseModel):
    """
    The resource that is fetched for the student, used to generate outlines and content for the student.
    """

    title: str = Field(
        ...,
        description="The title of the resource.",
        max_length=50
    )

    content: str = Field(
        ...,
        description="The outlined and short content of the resource, which can be a summary or an excerpt.",
        max_length=200
    )

    source: str = Field(
        ...,
        description="The source of the resource, such as a book title or a website URL.",
        max_length=100
    )

    def __str__(self) -> str:
        return json.dumps(self.model_dump(), indent=4, ensure_ascii=False)

class Knowledge(BaseModel):
    """
    The smallest unit of a book, which contains the title of a certain knowledge point and the detailed content or the outlined content of the knowledge point.
    """

    title: str = Field(
        ...,
        description="The title of the knowledge point.",
        max_length=100
    )

    content: str | None = Field(
        None,
        description="The content or the outlined content of the knowledge point.",
        max_length=4000
    )

    def __str__(self) -> str:
        return json.dumps(self.model_dump(), indent=4, ensure_ascii=False)

class Topic(BaseModel):
    """
    The general topic of some knowledge points, which can be the smaller chapter of the bigger chatper of a book.
    """

    title: str = Field(
        ...,
        description="The title of the topic.",
        max_length=20
    )

    knowledges: list[Knowledge] = Field(
        ...,
        description="The knowledge points that are related to the topic."
    )

    def __str__(self) -> str:
        return json.dumps(self.model_dump(), indent=4, ensure_ascii=False)

class Chapter(BaseModel):
    """
    The chapter of a book, which contains the title of the chapter and the topics that are related to the chapter.
    """

    title: str = Field(
        ...,
        description="The title of the chapter.",
        max_length=20
    )

    topics: list[Topic] = Field(
        ...,
        description="The topics that are related to the chapter."
    )

    def __str__(self) -> str:
        return json.dumps(self.model_dump(), indent=4, ensure_ascii=False)

class Book(BaseModel):
    """
    The book that contains the chapters, which can be a textbook or a reference book.
    """

    title: str = Field(
        ...,
        description="The title of the book.",
        max_length=50
    )

    chapters: list[Chapter] = Field(
        ...,
        description="The chapters that are related to the book."
    )

    def __str__(self) -> str:
        return json.dumps(self.model_dump(), indent=4, ensure_ascii=False)


class Response(BaseModel):
    """
    Agent运行结果
    """

    status_code: Literal['success', 'failure']
    value: Any | Literal[
        'requirement_disambiguation',
        'resource_fetching',
        'outline_generation',
        'filling',
        'prettier',
        'assistant'
    ]

# class Message(BaseModel):
#     """
#     用于记录 Solution Agent 和 Suggestion Agent 的对话内容
#     """

#     role: Literal['solution', 'suggestion']
    
#     content: str

#     def __str__(self) -> str:
#         return json.dumps(self.model_dump(), indent=4, ensure_ascii=False)

class Solution(BaseModel):
    """
    Solution Agent / Suggestion Agent 的输出结果
    """

    role: Literal['solution', 'suggestion', 'assistant']

    solution: str = Field(
        ...,
        description="The content of the solution, which should be detailed, explained, easy to understand and clear.",
        max_length=4000,
    )

    suggestions: str = Field(
        ...,
        description="The suggestions towards the solution provided by the Solution Agent, which should be clear and easy to understand.",
        max_length=2000
    )

    def __str__(self) -> str:
        return json.dumps(self.model_dump(), indent=4, ensure_ascii=False)

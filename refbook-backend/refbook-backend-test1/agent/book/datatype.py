# Type annotations for the Refbook Module.

from pydantic import BaseModel, Field, model_validator
from typing import Self

class Resource(BaseModel):
    """The output of the Resource Disambiguation Agent"""

    reasoning: str = Field(
        ...,
        description="The reasoning behind the disambiguation decision",
        min_length=10, max_length=50
    ) # Explanation of how the decision was made

    query_keyword: str = Field(
        ...,
        description="The keyword used for the query",
        min_length=1, max_length=20
    ) # The keyword that was used to search for resources

class FetchingResponse(BaseModel):
    """The response from the Fetching Agent"""

    aspect: str = Field(
        ...,
        description="The aspect of the resource being fetched",
        min_length=1, max_length=20
    ) # The specific aspect of the resource that was fetched

    summary: str | None = Field(
        default=None,
        description="The summary of the fetched resource",
        min_length=50, max_length=200
    ) # A brief summary of the resource that was fetched (using when fetching for the first time to generate a general outline.)
    
    content: str | None = Field(
        default=None,
        description="The content of the fetched resource",
        min_length=400, max_length=2000
    ) # The full content of the resource that was fetched (using when fetching for the second time (also the last time) to generate a specific content.)

    source: str = Field(
        ...,
        description="The source of the fetched resource",
        min_length=10, max_length=100
    ) # The source from which the resource was fetched

    @model_validator(mode='after')
    def validate_summary_or_content(self) -> Self:
        """确保summary和content中恰好有一个不为None"""
        has_summary = self.summary is not None
        has_content = self.content is not None
        
        if has_summary == has_content:  # 两者都有值或都为None
            raise ValueError("summary和content中必须恰好有一个不为None")
        
        return self

class BookThirdLayer(BaseModel):
    """The third layer of the book structure"""

    title: str = Field(
        ...,
        description="The title of the third-layer",
        min_length=5, max_length=20
    ) # The title of the third-layer

    final_content_introduction: str = Field(
        ...,
        description="The final content introduction of the third-layer",
        min_length=100, max_length=200
    ) # The final content introduction of the third-layer

    final_content_explanation: str = Field(
        ...,
        description="The final content explanation of the third-layer",
        min_length=900, max_length=1500
    ) # The final content explanation of the third-layer

    final_content_conclusion: str = Field(
        ...,
        description="The final content conclusion of the third-layer",
        min_length=250, max_length=400
    ) # The final content conclusion of the third-layer

class BookSecondLayer(BaseModel):
    """The second layer of the book structure"""

    title: str = Field(
        ...,
        description="The title of the second-layer",
        min_length=5, max_length=20
    ) # The title of the second-layer

    introduction: str = Field(
        ...,
        description="The introduction of the second-layer",
        min_length=100, max_length=200
    ) # The introduction of the second-layer

    third_layers: list[BookThirdLayer] = Field(
        ...,
        description="The third layers of the second-layer"
    ) # The third layers contained in the second-layer

class BookFirstLayer(BaseModel):
    """The first layer of the book structure"""

    title: str = Field(
        ...,
        description="The title of the first-layer",
        min_length=5, max_length=20
    ) # The title of the first-layer

    # introduction: str = Field(
    #     ...,
    #     description="The introduction of the first-layer",
    #     min_length=100, max_length=200
    # ) # The introduction of the first-layer

    second_layers: list[BookSecondLayer] = Field(
        ...,
        description="The second layers of the first-layer"
    ) # The second layers contained in the first-layer

class Book(BaseModel):
    """The book structure"""

    title: str = Field(
        ...,
        description="The title of the book",
        min_length=5, max_length=30
    ) # The title of the book
    first_layers: list[BookFirstLayer] = Field(
        ...,
        description="The first layers of the book"
    ) # The first layers contained in the book

    def __str__(self) -> str:
        result = "书籍结构:\n"
        for first_layer in self.first_layers:
            result += f"- {first_layer.title}\n"
            for second_layer in first_layer.second_layers:
                result += f"  - {second_layer.title}\n"
                result += f"  > {second_layer.introduction}\n"
                for third_layer in second_layer.third_layers:
                    result += f"    - {third_layer.title}\n"
                    result += f"      {third_layer.final_content_introduction}\n"
                    result += f"      {third_layer.final_content_explanation}\n"
                    result += f"      {third_layer.final_content_conclusion}\n"
        return result
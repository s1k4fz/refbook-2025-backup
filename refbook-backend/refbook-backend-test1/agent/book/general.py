# General information about the Refbook Module.

_general_prompt = """
Our task is to help a student who wants to learn a specific kind of knowledge learn it in a systematic, efficient and easy-to-understand way.
There are some sub-agents in the Refbook Module, each of which has its own task:
- Resource Disambiguation Agent: This agent is responsible for disambiguating the resources that the student provides.
- Fetching Agent: This agent is responsible for fetching the resources from the MCP server, based on the response returned by the Resource Disambiguation Agent.
- Structure Designing Agent: This agent is responsible for designing the structure of the book (at first it's the current book; at last it's the final book), based on the response returned by the Resource Disambiguation Agent and the Fetching Agent.
- Content Generating Agent: This agent is responsible for generating the content of the book, based on the response returned by the Structure Designing Agent. 

The workflow is as follows:

# Refbook Generation Workflow
# The workflow itself works as follows with some sub-agents:
# 1. Receives a set of answers to some specific questions.
#    The quesions are listed here:
#    - Problem 1: What kind of knowledge do you want to learn?
#    - Problem 2: What did you learn about this knowledge before? 
#                 What kind of foundation do you have at present?
#    - Problem 3: What level do you want to achieve in this knowledge?
#                 What kind of people do you want to be, a professor, a master or a starter?
#    - Problem 4 -> Problem X: What other requirements do you want to tell us in order to improve your study plan?
#                 For example, how many hours do you want to spend on this knowledge per week?
#                 Do you prefer to learn with more exercises or more theory description?
#                 (X is less that 10)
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

"""

def generate_book_prompt(detailed_prompt: str) -> str:
    """
    Generate the detailed prompt for the sub-agents of the Refbook Module.

    Args:
        detailed_prompt (str): The detailed prompt for the sub-agents.
    Returns:
        str: The detailed prompt for the sub-agents of the Refbook Module.
    """
    return f"{_general_prompt}\n{detailed_prompt}"

from typing import TypedDict, Annotated, List, Optional
from langchain_core.messages import BaseMessage
import operator

class AgentState(TypedDict):
    """
    The single source of truth for the agent's entire working memory.
    LangGraph passes this state object between every node in the graph.
    Using Annotated[list, operator.add] means messages are APPENDED
    (not replaced) every time a node runs — this gives you conversation history.
    """
    messages: Annotated[List[BaseMessage], operator.add]
    user_prompt: str
    generated_html: Optional[str]
    pdf_path: Optional[str]
    extracted_text: Optional[str]
    tool_output: Optional[str]
    error: Optional[str]
    next_action: Optional[str]   # router uses this to decide next node
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import MemorySaver
from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage

from app.agent.state import AgentState
from app.agent.tools import ALL_TOOLS
from app.agent.prompts import SYSTEM_PROMPT

# -------------------------------------------------------------------
# WHY LangGraph:
# LangGraph lets you define your agent as a GRAPH of nodes (functions)
# connected by EDGES (routing logic). This gives you:
#   - Explicit control over retry logic
#   - Easy multi-step workflows (read → edit → save)
#   - Built-in checkpointing for memory across sessions
#   - Observable execution — every step is inspectable
# -------------------------------------------------------------------

llm = ChatOllama(
    model="gpt-oss:20b-cloud",
    temperature=0.2
)
llm_with_tools = llm.bind_tools(ALL_TOOLS)


def agent_node(state: AgentState) -> AgentState:
    """
    The brain. Sends conversation history to the LLM.
    LLM returns either a tool call or a final text response.
    """
    system = SystemMessage(content=SYSTEM_PROMPT)
    messages = [system] + state["messages"]
    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}


def should_continue(state: AgentState) -> str:
    """
    Router: checks if the last LLM message contains a tool call.
    If yes → route to tools node.
    If no  → route to END (return answer to user).
    """
    last_message = state["messages"][-1]
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tools"
    return END


def build_graph():
    """
    Constructs and compiles the LangGraph agent.

    Graph structure:
        agent_node → [tools | END]
        tools      → agent_node   (loop back to reason about tool result)
    """
    graph = StateGraph(AgentState)

    # Add nodes
    graph.add_node("agent", agent_node)
    graph.add_node("tools", ToolNode(ALL_TOOLS))

    # Set entry point
    graph.set_entry_point("agent")

    # Agent → conditional: call tools or finish
    graph.add_conditional_edges("agent", should_continue)

    # After tools run → always go back to agent to reason about the result
    graph.add_edge("tools", "agent")

    # Compile with in-memory checkpointing (swap for Redis/Postgres in prod)
    memory = MemorySaver()
    return graph.compile(checkpointer=memory)


# Singleton graph instance
agent_graph = build_graph()
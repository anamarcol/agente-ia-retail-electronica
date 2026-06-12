from langgraph.graph import StateGraph
from langgraph.graph import START
from langgraph.graph import END
from langgraph.prebuilt import ToolNode
from langgraph.prebuilt import tools_condition
from agent.state import AgentState
from agent.nodes import chatbot
from agent.nodes import TOOLS
from agent.context import actualizar_contexto
from agent.customer_flow import customer_registration

builder = StateGraph(AgentState)

builder.add_node(
    "chatbot",
    chatbot
)

builder.add_node(
    "tools",
    ToolNode(TOOLS)
)

builder.add_node(
    "customer_registration",
    customer_registration
)

builder.add_node(
    "actualizar_contexto",
    actualizar_contexto
)

builder.add_edge(
    START,
    "actualizar_contexto"
)

builder.add_conditional_edges(
    "chatbot",
    tools_condition
)

builder.add_edge(
    "tools",
    "chatbot"
)

builder.add_edge(
    "actualizar_contexto",
    "chatbot"
)

graph = builder
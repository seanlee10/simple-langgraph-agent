from typing import Annotated, TypedDict
from langchain_core.messages import AnyMessage, SystemMessage, HumanMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode


from arize.otel import register, Transport
from dotenv import load_dotenv
import os

load_dotenv()


tracer_provider = register(
    space_id = os.getenv("ARIZE_SPACE_ID"),
    api_key = os.getenv("ARIZE_API_KEY")
)

# Import the automatic instrumentor from OpenInference
from openinference.instrumentation.langchain import LangChainInstrumentor

# Finish automatic instrumentation
LangChainInstrumentor().instrument(tracer_provider=tracer_provider)


# Define state
class AgentState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]


# Define a tool
@tool
def get_weather(city: str) -> str:
    """Get the current weather for a given city."""
    # Stub implementation
    return f"The weather in {city} is 72°F and sunny."


# Setup model with tools
tools = [get_weather]
model = ChatOpenAI(model="gpt-4o-mini").bind_tools(tools)

# Gemini
# model = ChatOpenAI(
#     model="gemini-2.5-flash",
#     base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
#     api_key=os.getenv("GEMINI_API_KEY")
# ).bind_tools(tools)

# Grok
# model = ChatOpenAI(
#     model="grok-4-1-fast-reasoning",
#     base_url="https://api.x.ai/v1",
#     api_key=os.getenv("XAI_API_KEY")
# ).bind_tools(tools)

# LiteLLM
# model = ChatOpenAI(
#     model="bedrock/apac.anthropic.claude-3-sonnet-20240229-v1:0",
#     base_url="http://0.0.0.0:4000",
#     api_key=os.getenv("LITELLM_API_KEY")
# ).bind_tools(tools)


# Define the agent node
def call_model(state: AgentState):
    response = model.invoke(state["messages"])
    return {"messages": [response]}


# Router: if tool calls exist, go to tools node; otherwise end
def should_continue(state: AgentState):
    last_message = state["messages"][-1]
    if last_message.tool_calls:
        return "tools"
    return END


# Build graph
graph = StateGraph(AgentState)

graph.add_node("agent", call_model)
graph.add_node("tools", ToolNode(tools))

graph.set_entry_point("agent")
graph.add_conditional_edges("agent", should_continue, {"tools": "tools", END: END})
graph.add_edge("tools", "agent")  # After tool execution, go back to agent

app = graph.compile()

# Run it
result = app.invoke({
    "messages": [HumanMessage(content="What's the weather in Seoul?")]
})

for msg in result["messages"]:
    print(f"{msg.type}: {msg.content}")
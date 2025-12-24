#!/usr/bin/env python
# coding: utf-8

# # MCP Project
# 

# In[ ]:


from langchain_mcp_adapters.client import MultiServerMCPClient
import json
from IPython.display import Image, display


# In[2]:


from langchain_core.tools.structured import StructuredTool #MCP Server tool type


# In[3]:


from typing_extensions import TypedDict


# In[ ]:


from langgraph.graph import StateGraph, START


# In[6]:


MCP_URL = "https://vipfapwm3x.us-east-1.awsapprunner.com/mcp"


# In[ ]:


from langchain.agents import create_agent


# In[9]:


class State(TypedDict):
    user_query: str # User's input query
    mcp_tools: list[StructuredTool] # List of MCP tools available
    final_response: str  # The response from the agent
    user_uuid: str  # Unique identifier for the user


# In[ ]:


async def connect_mcp_tools(state: State) -> State:
    # Configure your client with the MCP server URL and transport
    mcp_client = MultiServerMCPClient(
        {
            "my_server_name": {  # A unique name for your server
                "transport": "streamable_http",
                "url": MCP_URL,  # Replace with your actual server URL
                # Optional: Add headers for authentication if required by your server
                "headers": {
                    "Authorization": "Bearer YOUR_API_TOKEN",
                    "X-Custom-Header": "custom-value"
                },
            }
        }
    )

    # Load all available tools from the connected server(s)
    tools = await mcp_client.get_tools()
    return {"mcp_tools": tools}

async def use_mcp_agent(state: State) -> str:
    agent = create_agent("openai:gpt-4.1-mini", state["mcp_tools"])
    response = await agent.ainvoke({"messages": state["user_query"]})
    return {"final_response": response['messages'][-1].content}


# In[12]:


graph_builder = StateGraph(State)

graph_builder.add_node(connect_mcp_tools)
graph_builder.add_node(use_mcp_agent)
graph_builder.add_edge(START, "connect_mcp_tools")
graph_builder.add_edge("connect_mcp_tools", "use_mcp_agent")
graph = graph_builder.compile()



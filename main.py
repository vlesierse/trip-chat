import os
import chainlit as cl
#from agent_framework import HostedMCPTool
from agent_framework import MCPStreamableHTTPTool, HostedMCPTool
from agent_framework_azure_ai import AzureAIAgentClient
from azure.identity.aio import AzureCliCredential

chat_client = AzureAIAgentClient(async_credential=AzureCliCredential())

@cl.on_app_startup
async def setup():
    global agent # Declare agent as global to use it in main function
    await chat_client.setup_azure_ai_observability()
    agent = chat_client.create_agent(
        name="TravelAgent",
        instructions="You are trip planner who helps users plan their trips and have all the knowledge of travel destinations, maps and traffic in the world.",
        tools=HostedMCPTool(
            name="TomTom",
            url=os.getenv("TOMTOM_MCP_SERVER_URL"),
            approval_mode="never_require",
            headers={"Authorization": "Bearer " + os.getenv("TOMTOM_API_KEY")},
        ),
        #tools=MCPStreamableHTTPTool(
        #    name="TomTom",
        #    url=os.getenv("TOMTOM_MCP_SERVER_URL"),
        #    headers={"Authorization": "Bearer " + os.getenv("TOMTOM_API_KEY")},
        #),
    )
    
@cl.on_message
async def main(message: cl.Message):
    result = await agent.run(message.content)
    await cl.Message(result.text).send()

if __name__ == "__main__":
	pass
from dotenv import load_dotenv
from langgraph.graph import MessagesState
from langgraph.prebuilt import ToolNode
from react import llm, tools

load_dotenv(verbose=True)
load_dotenv(".env.local", override=True)

SYSTEM_MESSAGE = """
You are a helpful assistant with access to tools to answer a question.
"""

def run_agent_reasoning(state: MessagesState):
    """
    Run the agent reasoning node.
    """
    response = llm.invoke(
        [
            {
                'role': 'system',
                'content': SYSTEM_MESSAGE,
            },
            *state.get('messages', []),
        ]
    )

    return {'messages': [response]}

tool_node = ToolNode(tools)

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from langgraph.constants import START, END
from langgraph.graph import MessagesState, StateGraph
from nodes import run_agent_reasoning, tool_node

AGENT_REASON='agent_reason'
ACT='act'
LAST=-1

load_dotenv(verbose=True)
load_dotenv(".env.local", override=True)

def should_continue(state: MessagesState) -> str:
    messages = state.get('messages', [])
    if not messages[LAST].tool_calls:
        return END

    return ACT

def main():
    print("LangGrap ReAct agent with function calling")

    flow = StateGraph(MessagesState)
    flow.add_node(AGENT_REASON, run_agent_reasoning)
    flow.add_node(ACT, tool_node)

    flow.set_entry_point(AGENT_REASON)
    flow.add_conditional_edges(
        AGENT_REASON,
        should_continue,
        {
            END: END,
            ACT: ACT
        }
    )
    flow.add_edge(ACT, AGENT_REASON)

    app = flow.compile()
    app.get_graph().draw_mermaid_png(output_file_path='flow.png')

    question = str(input('Please enter your question 🤔: '))

    response = app.invoke(
        {
            'messages': [
                HumanMessage(
                    content=question
                )
            ]
        }
    )
    print(response.get('messages', [])[LAST].content)

if __name__ == "__main__":
    main()

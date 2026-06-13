# LangGraph ReAct Agent

A minimal [ReAct](https://arxiv.org/abs/2210.03629) (Reasoning + Acting) agent built with
[LangGraph](https://langchain-ai.github.io/langgraph/) and OpenAI function calling. The agent
alternates between *reasoning* about a question and *acting* by calling tools, looping until it
has enough information to produce a final answer.

## Graph

![Agent flow](flow.png)

The graph is generated automatically on every run (`main.py:40`) via
`app.get_graph().draw_mermaid_png(...)`.

## How it works

The agent is a small state machine over a shared message history (`MessagesState`). It has two
nodes and one conditional branch:

1. **`agent_reason`** (`nodes.py:13`) — Sends the system prompt plus the full conversation to the
   LLM (`gpt-4o-mini`). The model either answers directly or decides to call one or more tools.
   This is the entry point of the graph.

2. **`should_continue`** (`main.py:14`) — A conditional edge that inspects the last message:
   - If the model requested tool calls → route to **`act`**.
   - Otherwise → route to **`END`** and return the answer.

3. **`act`** (`nodes.py:29`) — A prebuilt `ToolNode` that executes the requested tool calls and
   appends their results back into the message history. It then loops back to **`agent_reason`**,
   so the model can reason over the tool output.

This `agent_reason → act → agent_reason` loop continues until the model stops requesting tools.

```
START → agent_reason ──(tool calls?)──► act ──┐
                  ▲                            │
                  └────────────────────────────┘
                  │
                  └──(no tool calls)──► END
```

## Tools

Defined in `react.py:18`:

- **`TavilySearch`** — Web search (returns the top result) for answering questions that need
  fresh or external information.
- **`triple`** — A trivial example tool that multiplies a number by 3, demonstrating how custom
  `@tool` functions are wired into the agent.

## Project layout

| File          | Responsibility                                                        |
| ------------- | --------------------------------------------------------------------- |
| `main.py`     | Builds and compiles the LangGraph graph, runs the interactive loop.   |
| `nodes.py`    | The reasoning node and the tool-execution node.                       |
| `react.py`    | LLM configuration and tool definitions.                               |
| `flow.png`    | Auto-generated diagram of the compiled graph.                         |

## Setup

This project uses [uv](https://docs.astral.sh/uv/) and requires Python ≥ 3.12.

```bash
uv sync
```

Create a `.env` (or `.env.local`, which overrides `.env`) with your keys:

```dotenv
OPENAI_API_KEY=your-openai-key
TAVILY_API_KEY=your-tavily-key

# Optional — LangSmith tracing
LANGSMITH_TRACING=true
LANGSMITH_ENDPOINT=https://api.smith.langchain.com
LANGSMITH_API_KEY=your-langsmith-key
LANGSMITH_PROJECT="AI Agents"
```

## Run

```bash
uv run main.py
```

You'll be prompted for a question, e.g.:

```
Please enter your question 🤔: What is the population of France tripled?
```

The agent will search the web for the population, call the `triple` tool on the result, and print
the final answer.

# Simple LangGraph Agent

A minimal LangGraph agent that demonstrates the core tool-calling loop: the LLM decides when to call tools, results are fed back, and the loop continues until the LLM produces a final answer.

## How It Works

The agent is a two-node state machine built with [LangGraph](https://github.com/langchain-ai/langgraph):

```
User Message → [agent] → has tool calls? → yes → [tools] → back to [agent]
                              │
                              no → END
```

- **agent** — invokes the LLM with the current message history
- **tools** — executes any tool calls the LLM requested (using LangGraph's `ToolNode`)

The included example tool (`get_weather`) is a stub that returns a hardcoded response. Replace it with real implementations to build something useful.

## Supported Models

The default is **GPT-4o Mini** via `ChatOpenAI`. Commented-out blocks in `main.py` show how to swap in:

| Provider | Model | Method |
|----------|-------|--------|
| OpenAI | `gpt-4o-mini` | Direct (default) |
| Google | `gemini-2.5-flash` | OpenAI-compatible endpoint |
| xAI | `grok-4-1-fast-reasoning` | OpenAI-compatible endpoint |
| AWS Bedrock | `claude-3-sonnet` | Via [LiteLLM](https://github.com/BerriAI/litellm) proxy |

All providers use the `ChatOpenAI` adapter with a `base_url` override.

## Observability

Traces are sent to [Arize Phoenix](https://docs.arize.com/phoenix) via OpenTelemetry. The [OpenInference](https://github.com/Arize-ai/openinference) LangChain instrumentor auto-captures all LLM calls, tool invocations, and chain execution.

## Setup

1. **Clone the repo**

   ```bash
   git clone <repo-url>
   cd simple-langgraph-agent
   ```

2. **Create a virtual environment**

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies**

   ```bash
   pip install langchain-core langchain-openai langgraph arize-otel openinference-instrumentation-langchain python-dotenv
   ```

4. **Configure environment variables**

   ```bash
   cp env.example .env
   ```

   Edit `.env` and fill in your API keys. At minimum you need:
   - `OPENAI_API_KEY`
   - `ARIZE_SPACE_ID` and `ARIZE_API_KEY`

5. **Run**

   ```bash
   python main.py
   ```

   You should see output like:

   ```
   human: What's the weather in Seoul?
   ai:
   tool: The weather in Seoul is 72°F and sunny.
   ai: The current weather in Seoul is 72°F and sunny.
   ```

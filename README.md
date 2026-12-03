# Basic AI Agent

A minimal agent built on the Anthropic SDK: Claude + tools in a loop.

## Setup
```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY="your-key"
python agent.py
```

## Try
- "What's 15% of 2,480, then add 37?"
- "What time is it?"
- "Write a packing list for a weekend trip to packing.txt, then read it back."

## Files
- `agent.py`  – the agent loop and chat interface
- `tools.py`  – tool schemas + implementations (calculator, time, sandboxed file I/O)
- `workspace/` – the only folder the file tools can access

## Add your own tool
1. Write a Python function in `tools.py`.
2. Add it to `FUNCTIONS`.
3. Add a JSON schema to `SCHEMAS` describing it.

That's it — Claude decides when to call it.

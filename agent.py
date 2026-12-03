"""A minimal AI agent: Claude + tools in a loop.

The loop:
  1. Send the conversation + tool definitions to Claude.
  2. If Claude asks to use tools, run them and send the results back.
  3. Repeat until Claude replies with plain text (no more tool calls).
"""
import os
import anthropic
from tools import SCHEMAS, run_tool

MODEL = os.getenv("AGENT_MODEL", "claude-sonnet-5-5")
MAX_STEPS = 10  # safety cap so the agent can't loop forever

SYSTEM = (
    "You are a helpful assistant agent. Use your tools when they help: "
    "do math with the calculator, check the time, and read/write files in "
    "your workspace. Think step by step and be concise."
)

client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from the environment


def run_agent(history: list, verbose: bool = True) -> str:
    """Runs the agent loop on `history` (mutated in place). Returns final text."""
    for _ in range(MAX_STEPS):
        response = client.messages.create(
            model=MODEL,
            max_tokens=2000,
            system=SYSTEM,
            tools=SCHEMAS,
            messages=history,
        )
        history.append({"role": "assistant", "content": response.content})

        if response.stop_reason != "tool_use":
            return "".join(b.text for b in response.content if b.type == "text")

        results = []
        for block in response.content:
            if block.type == "tool_use":
                output, is_error = run_tool(block.name, block.input)
                if verbose:
                    print(f"  🔧 {block.name}({block.input}) -> {output[:100]}")
                results.append({"type": "tool_result", "tool_use_id": block.id,
                                "content": output, "is_error": is_error})
        history.append({"role": "user", "content": results})

    return "Stopped: reached the maximum number of steps."


def main():
    print("Agent ready. Type 'quit' to exit.\n")
    history = []
    while True:
        user = input("You: ").strip()
        if user.lower() in {"quit", "exit"}:
            break
        if not user:
            continue
        history.append({"role": "user", "content": user})
        print(f"\nAgent: {run_agent(history)}\n")


if __name__ == "__main__":
    main()

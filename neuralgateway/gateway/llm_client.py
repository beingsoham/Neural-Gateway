"""
Single chokepoint for all LLM calls. Every other file calls call_llm()
instead of importing anthropic/openai directly - so if your API key gets
rate-limited mid-hackathon, or you want to switch providers, you change
ONE file, not five.

Defaults to Claude. To swap to OpenAI, replace the body of call_llm()
and keep the same function signature.
"""

import os
import json
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()

_client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
_MODEL = "claude-sonnet-4-6"


async def call_llm(prompt: str, force_json: bool = True) -> str:
    """
    Sends a prompt, returns the raw text response.
    If force_json=True, the prompt should already instruct the model to
    respond with JSON only - this function just strips markdown fences
    as a safety net in case the model wraps its answer in ```json ```.
    """
    response = _client.messages.create(
        model=_MODEL,
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
    )
    text = "".join(block.text for block in response.content if block.type == "text")

    if force_json:
        text = text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()

    return text


async def call_llm_json(prompt: str) -> dict | list:
    """Convenience wrapper: call_llm() + json.loads(), with a clear error if parsing fails."""
    raw = await call_llm(prompt, force_json=True)
    try:
        return json.loads(raw)
    except json.JSONDecodeError as e:
        raise ValueError(f"LLM did not return valid JSON. Raw response:\n{raw}") from e

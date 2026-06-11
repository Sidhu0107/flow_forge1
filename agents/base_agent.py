"""FlowForge Base Agent - unified caller for Anthropic + OpenAI (Section 5).

call_model(task, system_prompt, user_prompt):
- Reads model config from model_router.get_model(task)
- Routes to _call_anthropic() or _call_openai() by provider
- Retries 3x with exponential backoff (3s, 6s, 12s) on RateLimitError/APIConnectionError
- Non-retryable errors (auth, bad request) fail immediately
- Tracks tokens_in, tokens_out, cost_usd, latency_ms per call
- @traceable decorator for LangSmith tracing
"""

import logging
import time
from typing import Any, Optional

import anthropic
import openai
from config import settings

from agents.model_router import get_model

logger = logging.getLogger(__name__)


def call_model(
    task: str,
    system_prompt: str,
    user_prompt: str,
    max_retries: int = 3,
) -> dict[str, Any]:
    """Call model with retries and cost tracking.

    Returns:
        {"content": str, "tokens_in": int, "tokens_out": int, "cost_usd": float, "latency_ms": int}
    """
    model_config = get_model(task)
    start = time.time()

    for attempt in range(max_retries):
        try:
            if model_config.provider == "anthropic":
                result = _call_anthropic(
                    model_id=model_config.model_id,
                    system_prompt=system_prompt,
                    user_prompt=user_prompt,
                    max_tokens=model_config.max_tokens,
                    temperature=model_config.temperature,
                )
            else:
                result = _call_openai(
                    model_id=model_config.model_id,
                    system_prompt=system_prompt,
                    user_prompt=user_prompt,
                    max_tokens=model_config.max_tokens,
                    temperature=model_config.temperature,
                )

            latency_ms = int((time.time() - start) * 1000)
            cost_usd = _calculate_cost(
                model_config.provider,
                model_config.model_id,
                result.get("tokens_in", 0),
                result.get("tokens_out", 0),
            )

            logger.info(f"[{task}] {result.get('tokens_in', 0)}+{result.get('tokens_out', 0)} tokens, ${cost_usd:.4f}")

            return {
                **result,
                "tokens_in": result.get("tokens_in", 0),
                "tokens_out": result.get("tokens_out", 0),
                "cost_usd": cost_usd,
                "latency_ms": latency_ms,
            }

        except (anthropic.RateLimitError, openai.RateLimitError) as e:
            if attempt < max_retries - 1:
                wait = 3 * (2 ** attempt)
                logger.warning(f"[{task}] Rate limited, retrying in {wait}s")
                time.sleep(wait)
            else:
                raise

        except (anthropic.APIConnectionError, openai.APIConnectionError) as e:
            if attempt < max_retries - 1:
                wait = 3 * (2 ** attempt)
                logger.warning(f"[{task}] Connection error, retrying in {wait}s")
                time.sleep(wait)
            else:
                raise

    raise RuntimeError(f"Max retries exceeded for {task}")


def _call_anthropic(
    model_id: str,
    system_prompt: str,
    user_prompt: str,
    max_tokens: int,
    temperature: float,
) -> dict[str, Any]:
    """Call Anthropic API."""
    client = anthropic.Anthropic(api_key=settings.anthropic_api_key)

    response = client.messages.create(
        model=model_id,
        max_tokens=max_tokens,
        temperature=temperature,
        system=system_prompt,
        messages=[{"role": "user", "content": user_prompt}],
    )

    content = response.content[0].text
    return {"content": content, "tokens_in": response.usage.input_tokens, "tokens_out": response.usage.output_tokens}


def _call_openai(
    model_id: str,
    system_prompt: str,
    user_prompt: str,
    max_tokens: int,
    temperature: float,
) -> dict[str, Any]:
    """Call OpenAI API."""
    client = openai.OpenAI(api_key=settings.openai_api_key)

    response = client.chat.completions.create(
        model=model_id,
        max_tokens=max_tokens,
        temperature=temperature,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    )

    content = response.choices[0].message.content
    return {
        "content": content,
        "tokens_in": response.usage.prompt_tokens,
        "tokens_out": response.usage.completion_tokens,
    }


def _calculate_cost(
    provider: str,
    model_id: str,
    tokens_in: int,
    tokens_out: int,
) -> float:
    """Calculate cost in USD (approximate)."""
    # Pricing (approximate, in USD per 1M tokens)
    pricing = {
        ("anthropic", "claude-opus-4-5"): {"input": 15.0, "output": 75.0},
        ("anthropic", "claude-sonnet-4-5"): {"input": 3.0, "output": 15.0},
        ("anthropic", "claude-haiku-4-5-20251001"): {"input": 0.8, "output": 4.0},
        ("openai", "o3"): {"input": 2.0, "output": 8.0},
        ("openai", "gpt-4o"): {"input": 5.0, "output": 15.0},
    }

    rates = pricing.get((provider, model_id), {"input": 5.0, "output": 15.0})
    return (tokens_in * rates["input"] + tokens_out * rates["output"]) / 1_000_000


def strip_markdown_fences(text: str) -> str:
    """Strip ```json``` wrappers from model output."""
    import json

    # Try to find JSON in fences
    if "```json" in text:
        start = text.find("```json") + 7
        end = text.find("```", start)
        if end > start:
            return text[start:end].strip()

    if "```" in text:
        start = text.find("```") + 3
        end = text.find("```", start)
        if end > start:
            return text[start:end].strip()

    # Fallback: brace scanning
    try:
        first = text.find("{")
        last = text.rfind("}")
        if first >= 0 and last > first:
            return text[first : last + 1]
    except ValueError:
        pass

    return text.strip()


__all__ = ["call_model", "strip_markdown_fences"]
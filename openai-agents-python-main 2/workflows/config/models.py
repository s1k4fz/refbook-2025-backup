from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from agents import ModelSettings


@dataclass
class DefaultModels:
    """Central place to keep default model choices for the workflow."""

    # Overall default model name (resolved by MultiProvider unless explicitly set)
    default_model: str = "gpt-4o"

    # Reasoning tasks (optional override)
    reasoning_model: Optional[str] = None

    # Voice / Realtime (placeholder - not used yet)
    voice_model: Optional[str] = None


def base_model_settings() -> ModelSettings:
    """Conservative generation settings used as a baseline across agents."""

    return ModelSettings(
        temperature=0.2,
        top_p=1.0,
        max_tokens=4096,
        # Enable parallel tool calls by default to speed up tool-heavy turns
        parallel_tool_calls=True,
    )






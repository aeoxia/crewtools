"""
LLM factory for crewtools.

Reads .claude/crewtools.json and returns the appropriate LangChain
chat model. Swap backends by changing "llm_backend" in that file —
no code changes needed.
"""

import json
from pathlib import Path
from typing import Any

_SETTINGS_PATH = Path(__file__).parent.parent / ".claude" / "crewtools.json"

_DEFAULTS: dict[str, Any] = {
    "llm_backend": "claude-code",
    "model": "claude-sonnet-4-6",
    "timeout_seconds": 300,
}


def _load_settings() -> dict[str, Any]:
    if _SETTINGS_PATH.exists():
        with _SETTINGS_PATH.open() as fh:
            data = json.load(fh)
        # Strip comment keys before merging
        data = {k: v for k, v in data.items() if not k.startswith("_")}
        return {**_DEFAULTS, **data}
    return _DEFAULTS.copy()


def get_llm():
    """
    Return a LangChain-compatible chat model based on the backend
    configured in .claude/crewtools.json.

    Backends
    --------
    claude-code     Uses the local `claude` CLI — subscription billing,
                    no API key required.
    anthropic-api   Direct Anthropic API — pay-per-token, needs
                    ANTHROPIC_API_KEY in .env.
    """
    settings = _load_settings()
    backend = settings["llm_backend"]

    if backend == "claude-code":
        from crewtools.backends.claude_code_llm import ClaudeCodeChatModel
        return ClaudeCodeChatModel(
            model=settings["model"],
            timeout=settings["timeout_seconds"],
        )

    if backend == "anthropic-api":
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic(model=settings["model"])

    raise ValueError(
        f"Unknown llm_backend '{backend}' in .claude/crewtools.json. "
        "Valid values: 'claude-code', 'anthropic-api'."
    )

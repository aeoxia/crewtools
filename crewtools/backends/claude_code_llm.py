"""
ClaudeCodeChatModel
-------------------
A LangChain-compatible BaseChatModel that delegates every LLM call to the
local `claude` CLI via subprocess (-p / --print mode).

Why this exists
---------------
CrewAI expects a LangChain chat model on each agent's `llm=` parameter.
By implementing BaseChatModel here we keep the full CrewAI / LangChain
agent/task/crew stack intact — the only thing that changes is *how* the
model is called: subprocess instead of a direct API request.

This means your Claude subscription covers all inference; no ANTHROPIC_API_KEY
and no per-token billing.

Key CLI flags used
------------------
--print (-p)        Non-interactive: print response and exit.
--model             Model alias or full ID (from .claude/crewtools.json).
--system-prompt     Passed separately so Claude honours it as a true system
                    instruction, not just another user turn.
--tools ""          Disables ALL Claude Code native tools (Bash, Edit, Read,
                    etc.) so Claude only outputs text — exactly what the
                    CrewAI ReAct loop needs. Without this, Claude might try
                    to use its own file tools instead of producing the
                    Thought/Action/Action Input format CrewAI expects.
"""

import subprocess
from typing import Any, List, Optional

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from langchain_core.outputs import ChatGeneration, ChatResult


class ClaudeCodeChatModel(BaseChatModel):
    """LangChain chat model backed by the local `claude` CLI."""

    model: str = "claude-sonnet-4-6"
    timeout: int = 300

    @property
    def _llm_type(self) -> str:
        return "claude-code"

    def _generate(
        self,
        messages: List[BaseMessage],
        stop: Optional[List[str]] = None,
        run_manager: Optional[Any] = None,
        **kwargs: Any,
    ) -> ChatResult:
        system_content, prompt = self._split_messages(messages)

        cmd = [
            "claude", "-p", prompt,
            "--model", self.model,
            "--tools", "",          # pure-text output — no native tool execution
        ]
        if system_content:
            cmd += ["--system-prompt", system_content]

        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=self.timeout,
        )

        if proc.returncode != 0:
            raise RuntimeError(
                f"claude CLI exited with code {proc.returncode}\n"
                f"stderr: {proc.stderr.strip()}"
            )

        return ChatResult(
            generations=[ChatGeneration(message=AIMessage(content=proc.stdout.strip()))]
        )

    @staticmethod
    def _split_messages(messages: List[BaseMessage]):
        """
        Separate system instructions from the conversation body.

        Returns
        -------
        system_content : str   Concatenated content of all SystemMessages.
        prompt         : str   Remaining messages formatted as a conversation.
        """
        system_parts: List[str] = []
        conversation_parts: List[str] = []

        for msg in messages:
            if isinstance(msg, SystemMessage):
                system_parts.append(msg.content)
            elif isinstance(msg, AIMessage):
                conversation_parts.append(f"Assistant: {msg.content}")
            else:
                conversation_parts.append(str(msg.content))

        return (
            "\n\n".join(system_parts),
            "\n\n".join(conversation_parts),
        )

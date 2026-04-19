"""LLM node for Claude and OpenAI integration."""

import json
import logging
from typing import Any

import httpx

from app.config import settings
from app.engine.context import ExecutionContext
from app.nodes.base import BaseNode
from app.nodes.registry import register_node

logger = logging.getLogger(__name__)


@register_node("llm")
class LLMNode(BaseNode):
    """Node for sending prompts to Claude or OpenAI APIs."""

    node_type = "llm"
    display_name = "LLM"
    description = "Send a prompt to Claude or OpenAI and get a response"

    input_schema = {
        "type": "object",
        "properties": {
            "user_message": {
                "type": "string",
                "description": "The user message to send to the LLM",
            }
        },
        "required": ["user_message"],
    }

    output_schema = {
        "type": "object",
        "properties": {
            "response": {
                "type": "string",
                "description": "Response from the LLM",
            }
        },
    }

    config_schema = {
        "type": "object",
        "properties": {
            "provider": {
                "type": "string",
                "enum": ["anthropic", "openai"],
                "description": "LLM provider",
            },
            "model": {
                "type": "string",
                "description": "Model name (e.g., claude-3-sonnet, gpt-4)",
            },
            "system_prompt": {
                "type": "string",
                "description": "System prompt to set context",
            },
            "temperature": {
                "type": "number",
                "minimum": 0,
                "maximum": 2,
                "default": 0.7,
                "description": "Temperature for randomness",
            },
            "max_tokens": {
                "type": "integer",
                "default": 1024,
                "description": "Maximum tokens in response",
            },
        },
        "required": ["provider", "model"],
    }

    async def execute(
        self,
        context: ExecutionContext,
        inputs: dict[str, Any],
        config: dict[str, Any],
    ) -> str:
        """Execute LLM node."""
        user_message = inputs.get("input") or inputs.get("user_message", "")
        if not user_message:
            raise ValueError("user_message or input is required")

        provider = config.get("provider", "anthropic")
        model = config.get("model", "claude-3-sonnet")
        system_prompt = config.get("system_prompt", "You are a helpful assistant.")
        temperature = config.get("temperature", 0.7)
        max_tokens = config.get("max_tokens", 1024)

        try:
            if provider == "anthropic":
                return await self._call_anthropic(
                    model, system_prompt, user_message, temperature, max_tokens
                )
            elif provider == "openai":
                return await self._call_openai(
                    model, system_prompt, user_message, temperature, max_tokens
                )
            else:
                raise ValueError(f"Unknown provider: {provider}")
        except Exception as e:
            logger.error(f"LLM node execution failed: {str(e)}")
            raise

    async def _call_anthropic(
        self,
        model: str,
        system_prompt: str,
        user_message: str,
        temperature: float,
        max_tokens: int,
    ) -> str:
        """Call Anthropic Claude API."""
        if not settings.anthropic_api_key:
            raise ValueError("ANTHROPIC_API_KEY not configured")

        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": settings.anthropic_api_key,
                    "anthropic-version": "2023-06-01",
                    "content-type": "application/json",
                },
                json={
                    "model": model,
                    "max_tokens": max_tokens,
                    "system": system_prompt,
                    "messages": [
                        {
                            "role": "user",
                            "content": user_message,
                        }
                    ],
                    "temperature": temperature,
                },
                timeout=30.0,
            )

            if response.status_code != 200:
                error_detail = response.text
                try:
                    error_detail = response.json().get("error", {}).get("message", error_detail)
                except Exception:
                    pass
                raise RuntimeError(f"Anthropic API error: {response.status_code} - {error_detail}")

            data = response.json()
            return data["content"][0]["text"]

    async def _call_openai(
        self,
        model: str,
        system_prompt: str,
        user_message: str,
        temperature: float,
        max_tokens: int,
    ) -> str:
        """Call OpenAI API."""
        if not settings.openai_api_key:
            raise ValueError("OPENAI_API_KEY not configured")

        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {settings.openai_api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": model,
                    "max_tokens": max_tokens,
                    "temperature": temperature,
                    "messages": [
                        {
                            "role": "system",
                            "content": system_prompt,
                        },
                        {
                            "role": "user",
                            "content": user_message,
                        },
                    ],
                },
                timeout=30.0,
            )

            if response.status_code != 200:
                error_detail = response.text
                try:
                    error_detail = response.json().get("error", {}).get("message", error_detail)
                except Exception:
                    pass
                raise RuntimeError(f"OpenAI API error: {response.status_code} - {error_detail}")

            data = response.json()
            return data["choices"][0]["message"]["content"]

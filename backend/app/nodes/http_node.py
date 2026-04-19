"""HTTP request node for making API calls."""

import json
import logging
from typing import Any

import httpx

from app.config import settings
from app.engine.context import ExecutionContext
from app.nodes.base import BaseNode
from app.nodes.registry import register_node

logger = logging.getLogger(__name__)


@register_node("http")
class HttpNode(BaseNode):
    """Node for making HTTP requests."""

    node_type = "http"
    display_name = "HTTP Request"
    description = "Make an HTTP request to an API endpoint"

    input_schema = {
        "type": "object",
        "properties": {
            "input": {
                "type": "object",
                "description": "Variables for template substitution in URL/body",
            }
        },
        "required": [],
    }

    output_schema = {
        "type": "object",
        "properties": {
            "status_code": {
                "type": "integer",
                "description": "HTTP status code",
            },
            "headers": {
                "type": "object",
                "description": "Response headers",
            },
            "body": {
                "description": "Response body (parsed JSON if applicable)",
            },
        },
    }

    config_schema = {
        "type": "object",
        "properties": {
            "method": {
                "type": "string",
                "enum": ["GET", "POST", "PUT", "DELETE", "PATCH", "HEAD"],
                "default": "GET",
                "description": "HTTP method",
            },
            "url": {
                "type": "string",
                "description": "Request URL (supports {variable} templates)",
            },
            "headers": {
                "type": "object",
                "description": "Request headers",
            },
            "body": {
                "description": "Request body (string or object, supports {variable} templates)",
            },
            "body_type": {
                "type": "string",
                "enum": ["json", "form", "text"],
                "default": "json",
                "description": "Request body type",
            },
        },
        "required": ["url"],
    }

    async def execute(
        self,
        context: ExecutionContext,
        inputs: dict[str, Any],
        config: dict[str, Any],
    ) -> dict[str, Any]:
        """Execute HTTP node."""
        method = config.get("method", "GET").upper()
        url = config.get("url")
        headers = config.get("headers", {})
        body = config.get("body")
        body_type = config.get("body_type", "json")

        if not url:
            raise ValueError("url is required in config")

        # Resolve input variables
        input_data = inputs.get("input", {})
        if isinstance(input_data, dict):
            url = self._template_string(url, input_data)
            headers = self._template_dict(headers, input_data)
            body = self._template_string(str(body)) if body else None
        else:
            logger.warning(f"Expected dict input, got {type(input_data)}")

        try:
            async with httpx.AsyncClient(timeout=settings.http_request_timeout) as client:
                # Prepare request kwargs
                kwargs = {"headers": headers or None}

                if method in ["POST", "PUT", "PATCH"] and body:
                    if body_type == "json":
                        try:
                            kwargs["json"] = json.loads(body) if isinstance(body, str) else body
                        except json.JSONDecodeError:
                            kwargs["content"] = body
                    elif body_type == "form":
                        kwargs["data"] = json.loads(body) if isinstance(body, str) else body
                    else:
                        kwargs["content"] = body

                response = await client.request(method, url, **kwargs)

                # Parse response body
                try:
                    response_body = response.json()
                except Exception:
                    response_body = response.text

                result = {
                    "status_code": response.status_code,
                    "headers": dict(response.headers),
                    "body": response_body,
                }

                logger.info(f"HTTP {method} {url} -> {response.status_code}")
                return result

        except httpx.TimeoutException as e:
            logger.error(f"HTTP request timeout: {str(e)}")
            raise RuntimeError(f"HTTP request timeout: {str(e)}") from e
        except Exception as e:
            logger.error(f"HTTP request failed: {str(e)}")
            raise

    @staticmethod
    def _template_string(text: str, variables: dict[str, Any]) -> str:
        """Apply variable substitution to a string using {variable} syntax."""
        if not text or not variables:
            return text

        result = text
        for key, value in variables.items():
            placeholder = f"{{{key}}}"
            result = result.replace(placeholder, str(value))
        return result

    @staticmethod
    def _template_dict(data: dict[str, Any], variables: dict[str, Any]) -> dict[str, Any]:
        """Apply variable substitution to all string values in a dict."""
        if not data or not variables:
            return data

        result = {}
        for key, value in data.items():
            if isinstance(value, str):
                result[key] = HttpNode._template_string(value, variables)
            else:
                result[key] = value
        return result

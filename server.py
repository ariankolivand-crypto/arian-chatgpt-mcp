import hmac
import os

import uvicorn
from mcp.server.fastmcp import FastMCP
from openai import AsyncOpenAI

mcp = FastMCP("Arian Free AI MCP")


@mcp.tool()
async def ask_ai(prompt: str) -> str:
    """Send a prompt to the configured free-tier Groq model."""
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        return "Server configuration error: GROQ_API_KEY is not set."
    if not prompt or not prompt.strip():
        return "Please provide a non-empty prompt."
    if len(prompt) > 20000:
        return "Prompt is too long. Maximum length is 20,000 characters."
    try:
        client = AsyncOpenAI(
            api_key=api_key,
            base_url="https://api.groq.com/openai/v1",
        )
        response = await client.chat.completions.create(
            model=os.environ.get("GROQ_MODEL", "openai/gpt-oss-120b"),
            messages=[{"role": "user", "content": prompt.strip()}],
        )
        return response.choices[0].message.content or "The model returned no text."
    except Exception as exc:
        return f"Groq API request failed: {type(exc).__name__}"


class BearerAuthMiddleware:
    """Require a private bearer token before allowing access to MCP."""
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            path = scope.get("path", "")
            if path == "/healthz" and scope.get("method") == "GET":
                body = b'{"ok":true}'
                await send({"type": "http.response.start", "status": 200,
                            "headers": [(b"content-type", b"application/json")]})
                await send({"type": "http.response.body", "body": body})
                return

            expected = os.environ.get("MCP_ACCESS_TOKEN", "")
            headers = dict(scope.get("headers", []))
            supplied = headers.get(b"authorization", b"").decode("utf-8", "ignore")
            valid = bool(expected) and hmac.compare_digest(
                supplied, f"Bearer {expected}"
            )
            if not valid:
                body = b'{"error":"Unauthorized"}'
                await send({"type": "http.response.start", "status": 401,
                            "headers": [(b"content-type", b"application/json"),
                                        (b"www-authenticate", b"Bearer")]})
                await send({"type": "http.response.body", "body": body})
                return
        await self.app(scope, receive, send)


if __name__ == "__main__":
    app = BearerAuthMiddleware(mcp.streamable_http_app())
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", "10000")))

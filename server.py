import os
from mcp.server.fastmcp import FastMCP
from openai import AsyncOpenAI

mcp = FastMCP("Arian ChatGPT MCP", host="0.0.0.0", port=int(os.environ.get("PORT", "10000")))

@mcp.tool()
async def ask_openai(prompt: str) -> str:
    """Send a prompt to the configured OpenAI model and return its response."""
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        return "Server configuration error: OPENAI_API_KEY is not set."
    if not prompt or not prompt.strip():
        return "Please provide a non-empty prompt."
    if len(prompt) > 20000:
        return "Prompt is too long. Maximum length is 20,000 characters."
    try:
        client = AsyncOpenAI(api_key=api_key)
        response = await client.responses.create(
            model=os.environ.get("OPENAI_MODEL", "gpt-4.1-mini"),
            input=prompt.strip(),
        )
        return response.output_text or "The model returned no text."
    except Exception as exc:
        # Return a concise error without exposing credentials or server internals.
        return f"OpenAI API request failed: {type(exc).__name__}"

if __name__ == "__main__":
    mcp.run(transport="streamable-http")

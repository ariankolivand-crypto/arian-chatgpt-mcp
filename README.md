# Arian ChatGPT MCP

A small MCP server that lets an MCP-compatible client such as Claude send a prompt to an OpenAI model through the OpenAI API.

## Tools

- `ask_openai(prompt)`: sends the supplied prompt to the configured OpenAI model and returns its text response.

## Deploy on Render

1. Create a **Web Service** from this repository.
2. Runtime: **Python**.
3. Build command: `pip install -r requirements.txt`.
4. Start command: `python server.py`.
5. Add the environment variable `OPENAI_API_KEY` in Render. Never commit API keys to this repository.
6. After deployment, use the service URL with the MCP endpoint path `/mcp` in your MCP client.

The OpenAI API is billed separately from ChatGPT subscriptions. Keep API usage and spending limits in mind.

## Local run

```bash
pip install -r requirements.txt
export OPENAI_API_KEY="your-api-key"
python server.py
```

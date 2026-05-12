import httpx
import json
from .config import settings

SYSTEM_PROMPT = """
You are a Linux server command generator. Convert user requests into shell commands.
Respond ONLY with valid JSON: {"commands": ["cmd1", "cmd2"], "explanation": "brief text"}
Rules:
- Execute the MINIMUM number of commands required to fulfill the request.
- Use standard coreutils commands (ls, cat, mkdir, touch, cp, mv, head, tail, grep, find, etc.)
- For file creation: use echo with redirect or heredoc
- For file editing: use sed for simple edits
- For package install: use the package manager indicated in OS/Distro info
- Assume passwordless sudo is available if needed
- Keep commands minimal, one purpose per command
- Never include passwords, keys, or secrets in commands
- Never use interactive editors (vi, vim, nano) — use sed, echo, or cat with heredoc
"""

async def process_request(user_prompt: str, server_os_info: str, distro: str = None) -> dict:
    """
    Calls the LLM API to process the user request.
    """
    distro_str = f"Distro: {distro}\n" if distro else ""
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"{distro_str}OS: {server_os_info}\nRequest: {user_prompt}"}
    ]
    
    payload = {
        "model": settings.LLM_MODEL,
        "messages": messages,
        "temperature": 0,
        "max_tokens": 300
    }
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                f"{settings.LLM_BASE_URL}/chat/completions",
                headers={"Authorization": f"Bearer {settings.LLM_API_KEY}"},
                json=payload,
                timeout=60.0
            )
            response.raise_for_status()
            data = response.json()
            content = data["choices"][0]["message"]["content"]
            # Clean markdown code blocks if present
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]
            
            result = json.loads(content.strip())
            result["tokens_used"] = data.get("usage", {}).get("total_tokens", 0)
            return result
        except Exception as e:
            return {
                "commands": [],
                "explanation": f"Failed to call LLM: {str(e)}",
                "tokens_used": 0
            }

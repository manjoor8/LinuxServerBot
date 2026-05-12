# LinuxServerBot — Full Implementation Specification

## Overview

An AI-powered web application that lets users manage multiple Linux servers through natural language. The agent translates user requests into SSH commands, executes them securely, and presents results through a modern dark-themed web UI.

---

## Technology Stack

| Layer | Technology | Version |
|-------|-----------|---------|
| Backend | Python / FastAPI | 3.11+ / 0.115+ |
| Database | SQLite via SQLAlchemy + aiosqlite | 2.0+ |
| SSH | Paramiko | 3.4+ |
| LLM | OpenAI-compatible API (GPT-4o-mini or Ollama) | — |
| Encryption | cryptography (Fernet) | 42+ |
| HTTP Client | httpx | 0.27+ |
| Frontend | Vanilla HTML + CSS + JavaScript | — |

---

## Project Structure

```
LinuxServerBot/
├── app/
│   ├── main.py                 # FastAPI entry, static mount, startup
│   ├── config.py               # Pydantic BaseSettings from .env
│   ├── database.py             # SQLAlchemy engine, session, init
│   ├── models.py               # ORM: Server, AuditLog
│   ├── schemas.py              # Pydantic request/response models
│   ├── encryption.py           # Fernet encrypt/decrypt helpers
│   ├── ssh_executor.py         # Paramiko SSH command execution
│   ├── security.py             # Command blocklist & data sanitization
│   ├── llm_agent.py            # LLM prompt building & response parsing
│   └── routers/
│       ├── servers.py          # Server CRUD endpoints
│       ├── agent.py            # POST /api/agent/execute
│       └── logs.py             # Audit log retrieval
├── frontend/
│   ├── index.html              # SPA shell (3 tabs: Chat, Servers, Logs)
│   ├── css/
│   │   └── style.css           # Complete design system
│   └── js/
│       ├── app.js              # Tab routing, state, init
│       ├── api.js              # Fetch wrapper for all endpoints
│       ├── servers.js          # Server CRUD UI
│       ├── chat.js             # Chat interface & agent interaction
│       └── logs.js             # Audit log viewer
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## Database Schema

### Table: `servers`

```sql
CREATE TABLE servers (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    name                VARCHAR(100) NOT NULL,
    host                VARCHAR(255) NOT NULL,
    port                INTEGER DEFAULT 22,
    username            VARCHAR(100) NOT NULL,
    encrypted_password  TEXT,
    encrypted_private_key TEXT,
    auth_type           VARCHAR(20) NOT NULL DEFAULT 'password',  -- 'password' or 'key'
    os_info             TEXT,          -- cached uname + os-release (for LLM context)
    created_at          DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at          DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

### Table: `audit_logs`

```sql
CREATE TABLE audit_logs (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    server_id         INTEGER REFERENCES servers(id) ON DELETE SET NULL,
    server_name       VARCHAR(100),   -- denormalized for log retention
    user_prompt       TEXT NOT NULL,
    generated_command TEXT,
    command_output    TEXT,
    status            VARCHAR(20) NOT NULL,  -- 'success', 'blocked', 'error'
    llm_tokens_used   INTEGER DEFAULT 0,
    created_at        DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

---

## File-by-File Specification

---

### `app/config.py`

```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite+aiosqlite:///./linuxbot.db"
    ENCRYPTION_KEY_PATH: str = "./secret.key"
    LLM_API_KEY: str = ""
    LLM_BASE_URL: str = "https://api.openai.com/v1"
    LLM_MODEL: str = "gpt-4o-mini"

    class Config:
        env_file = ".env"

settings = Settings()
```

---

### `app/database.py`

- Create async SQLAlchemy engine using `settings.DATABASE_URL`
- `AsyncSessionLocal` session factory
- `async def get_db()` — FastAPI dependency yielding sessions
- `async def init_db()` — create all tables via `Base.metadata.create_all`

---

### `app/models.py`

SQLAlchemy ORM classes matching the schema above. Use `mapped_column` style (SQLAlchemy 2.0).

---

### `app/schemas.py`

```python
# ServerCreate: name, host, port, username, password(optional), private_key(optional), auth_type
# ServerUpdate: all fields optional
# ServerResponse: id, name, host, port, username, auth_type, os_info, created_at, updated_at
#                 *** NEVER include encrypted_password or encrypted_private_key ***
# AgentRequest: server_id (int), prompt (str)
# AgentResponse: commands (list[str]), explanation (str), output (str),
#                status (str), blocked_commands (list[str])
# AuditLogResponse: all audit_log fields
```

---

### `app/encryption.py`

```python
from cryptography.fernet import Fernet
import os

def load_or_create_key(path: str) -> bytes:
    """Load Fernet key from file, or generate and save a new one."""
    if os.path.exists(path):
        with open(path, "rb") as f:
            return f.read()
    key = Fernet.generate_key()
    with open(path, "wb") as f:
        f.write(key)
    return key

# Module-level: fernet = Fernet(load_or_create_key(settings.ENCRYPTION_KEY_PATH))

def encrypt(plaintext: str) -> str:
    """Encrypt string, return base64-encoded ciphertext."""

def decrypt(ciphertext: str) -> str:
    """Decrypt base64-encoded ciphertext, return plaintext."""
```

---

### `app/ssh_executor.py`

```python
import paramiko

async def execute_command(server, command: str, decrypt_fn) -> dict:
    """
    1. Decrypt password or private key from server record
    2. Create SSHClient with AutoAddPolicy
    3. Connect (timeout=10s)
    4. exec_command with timeout=30s
    5. Read stdout, stderr
    6. Return {"stdout": str, "stderr": str, "exit_code": int}
    7. Close connection in finally block
    """
    # Use run_in_executor for paramiko (it's synchronous)
```

Also implement:
```python
async def test_connection(server, decrypt_fn) -> dict:
    """Test SSH connectivity, cache OS info. Return {"success": bool, "os_info": str, "error": str}"""
    # Run: uname -a && cat /etc/os-release 2>/dev/null
    # Store result in server.os_info
```

---

### `app/security.py`

**Blocked command patterns** — regex list:

```python
BLOCKED_PATTERNS = [
    r'\brm\s+(-[a-zA-Z]*f[a-zA-Z]*\s+)?/',       # rm -rf /
    r'\bmkfs\b',                                    # format disk
    r'\bdd\b\s+.*of=/',                             # dd overwrite disk
    r':\(\)\s*\{.*\|.*&\s*\}\s*;',                  # fork bomb
    r'\bshutdown\b',
    r'\breboot\b',
    r'\bhalt\b',
    r'\bpoweroff\b',
    r'\binit\s+0\b',
    r'\bsystemctl\s+(stop|disable)\s+(sshd|ssh|networking|network|firewalld)',
    r'\biptables\s+-F\b',                           # flush firewall
    r'\bchmod\s+000\s+/',                            # remove all perms on /
    r'\bchown\s+-R\s+.*\s+/\s*$',                   # recursive chown /
    r'\b>\s*/dev/sd',                                # overwrite disk device
    r'\bwget\b.*\|\s*(ba)?sh',                       # pipe url to shell
    r'\bcurl\b.*\|\s*(ba)?sh',
    r'\buserdel\b',
    r'\bpasswd\b',
    r'\bvisudo\b',
    r'\b/etc/shadow\b',                              # access shadow file
    r'\b/etc/passwd\b.*>',                           # overwrite passwd
]
```

```python
def validate_command(command: str) -> tuple[bool, str]:
    """Check command against all blocked patterns.
    Returns (True, "") if safe, (False, "reason") if blocked."""

def sanitize_for_llm(data: dict) -> dict:
    """Remove keys containing: password, key, secret, token, credential."""
```

---

### `app/llm_agent.py`

**SYSTEM PROMPT** (fixed, ~200 tokens — store as constant):

```
You are a Linux server command generator. Convert user requests into shell commands.
Respond ONLY with valid JSON: {"commands": ["cmd1", "cmd2"], "explanation": "brief text"}
Rules:
- Use standard coreutils commands (ls, cat, mkdir, touch, cp, mv, head, tail, grep, find, etc.)
- For file creation: use echo with redirect or heredoc
- For file editing: use sed for simple edits
- For package install: use the package manager indicated in OS info
- Assume passwordless sudo is available if needed
- Keep commands minimal, one purpose per command
- Never include passwords, keys, or secrets in commands
- Never use interactive editors (vi, vim, nano) — use sed, echo, or cat with heredoc
```

**Core function:**

```python
async def process_request(user_prompt: str, server_os_info: str) -> dict:
    """
    1. Build messages: [system_prompt, user_message]
       user_message = f"OS: {server_os_info}\nRequest: {user_prompt}"
    2. Call LLM API via httpx (POST to {base_url}/chat/completions)
       Set temperature=0, max_tokens=300
    3. Parse JSON from response content
    4. Return {"commands": [...], "explanation": "...", "tokens_used": int}
    
    IMPORTANT: Never include server credentials in the LLM request.
    IMPORTANT: Never send command output to the LLM.
    """
```

---

### `app/routers/servers.py`

| Method | Endpoint | Action |
|--------|----------|--------|
| GET | `/api/servers` | List all (exclude encrypted fields) |
| GET | `/api/servers/{id}` | Get one (exclude encrypted fields) |
| POST | `/api/servers` | Create — encrypt password/key before storing |
| PUT | `/api/servers/{id}` | Update — re-encrypt if credentials changed |
| DELETE | `/api/servers/{id}` | Delete server record |
| POST | `/api/servers/{id}/test` | Test SSH connection, update os_info cache |

---

### `app/routers/agent.py`

| Method | Endpoint | Action |
|--------|----------|--------|
| POST | `/api/agent/execute` | Main agent endpoint |

**Flow for POST `/api/agent/execute`:**

```
Input: { "server_id": 1, "prompt": "list files in /var/www" }

1. Fetch server from DB (404 if not found)
2. Call llm_agent.process_request(prompt, server.os_info)
3. For each command in response:
   a. validate_command() — if blocked, add to blocked_commands list
   b. If safe, execute via ssh_executor.execute_command()
   c. Collect outputs
4. Create AuditLog entry with: prompt, commands, output, status, tokens
5. Return AgentResponse to client

Output: {
    "commands": ["ls -la /var/www"],
    "explanation": "Listing all files in /var/www with details",
    "output": "total 12\ndrwxr-xr-x 3 root root ...",
    "status": "success",           // or "blocked" or "error"
    "blocked_commands": []
}
```

---

### `app/routers/logs.py`

| Method | Endpoint | Action |
|--------|----------|--------|
| GET | `/api/logs` | List logs. Query params: `server_id`, `status`, `limit` (default 50), `offset` |
| GET | `/api/logs/{id}` | Get single log with full output |

---

### `app/main.py`

```python
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app):
    await init_db()
    yield

app = FastAPI(title="LinuxServerBot", lifespan=lifespan)

# Include routers with /api prefix
app.include_router(servers_router, prefix="/api")
app.include_router(agent_router, prefix="/api")
app.include_router(logs_router, prefix="/api")

# Mount frontend static files
app.mount("/static", StaticFiles(directory="frontend"), name="static")

# Serve index.html at root
@app.get("/")
async def root():
    return FileResponse("frontend/index.html")
```

---

### `requirements.txt`

```
fastapi==0.115.0
uvicorn[standard]==0.30.0
sqlalchemy==2.0.35
aiosqlite==0.20.0
paramiko==3.4.0
cryptography==42.0.0
httpx==0.27.0
pydantic-settings==2.5.0
python-dotenv==1.0.0
```

---

### `.env.example`

```
LLM_API_KEY=your-api-key-here
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL=gpt-4o-mini
ENCRYPTION_KEY_PATH=./secret.key
DATABASE_URL=sqlite+aiosqlite:///./linuxbot.db
```

---

### `.gitignore`

```
__pycache__/
*.pyc
.env
secret.key
linuxbot.db
*.db-journal
.venv/
```

---

### `README.md`

```markdown
# LinuxServerBot

AI-powered Linux server management agent.

## Quick Start

1. Create virtual environment:
   python -m venv .venv && .venv\Scripts\activate  (Windows)

2. Install dependencies:
   pip install -r requirements.txt

3. Configure:
   cp .env.example .env
   # Edit .env with your LLM API key

4. Run:
   uvicorn app.main:app --reload

5. Open http://localhost:8000
```

# LinuxServerBot

LinuxServerBot is an AI-powered agent designed to manage multiple Linux servers through natural language. It translates your requests into secure SSH commands, executes them, and provides a real-time terminal output—all within a modern, premium web interface.

## Features

- **Natural Language Control:** Manage files, install packages, and check system status using plain English.
- **Multi-Server Management:** Store and manage credentials for multiple Linux servers.
- **Security Guardrails:** Built-in protection against destructive commands (e.g., `rm -rf /`).
- **Audit Logging:** Every prompt, generated command, and terminal output is logged in a local SQLite database.
- **Local & OpenAI Support:** Works with OpenAI models (like GPT-4o-mini) or local LLMs (via LM Studio, Ollama, etc.).
- **Secure Credentials:** Server passwords and private keys are encrypted at rest using Fernet encryption.
- **Premium UI:** Dark-mode interface with terminal-style outputs, glassmorphism, and copy-to-clipboard functionality.

---

## Setup Instructions

### 1. Prerequisites
- Python 3.11 or higher.
- A Linux server with SSH access (the agent handles sudo password prompts automatically).

### 2. Installation
Clone the repository and set up the environment:

```bash
# Create a virtual environment
python -m venv .venv

# Activate the environment (Windows)
.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configuration
Copy the `.env.example` file to `.env`:
```bash
cp .env.example .env
```

Edit the `.env` file to configure your LLM and database settings.

---

## LLM Configuration

LinuxServerBot supports any OpenAI-compatible API.

### Option A: Using OpenAI (Cloud)
To use OpenAI's official models:
1. Set `LLM_BASE_URL=https://api.openai.com/v1`
2. Set `LLM_MODEL=gpt-4o-mini` (or your preferred model).
3. Set `LLM_API_KEY` to your official OpenAI API key.

### Option B: Using Local LLMs (LM Studio / Ollama)
To run entirely locally for privacy and zero cost:
1. Start your local LLM server (e.g., LM Studio or Ollama).
2. Set `LLM_BASE_URL=http://127.0.0.1:1234/v1` (replace with your local server port).
3. Set `LLM_MODEL=meta-llama-3.1-8b-instruct` (or whichever model you have loaded).
4. Set `LLM_API_KEY=local-lm` (any placeholder works for local setups).

*Note: The agent is optimized to handle markdown code blocks and JSON formatting typical of local Llama models.*

---

## Running the Application

1. **Start the FastAPI server:**
   ```bash
   uvicorn app.main:app --reload
   ```

2. **Access the UI:**
   Open your browser and navigate to `http://127.0.0.1:8000`.

3. **Add a Server:**
   Go to the **Servers** tab, click **Add Server**, and enter your credentials. You can specify the Linux Distro (e.g., Ubuntu, CentOS) to help the AI be more precise.

4. **Chat:**
   Go to the **Chat** tab, select your server, and start managing your infrastructure!

---

## Security Notes
- **Encryption:** On first run, a `secret.key` file is generated. This key is required to decrypt your server credentials. **Do not lose this file.**
- **Privacy:** If using a Local LLM, no server data or command outputs are sent to the cloud.
- **Destructive Commands:** The agent will automatically block commands like `rm -rf /`, `mkfs`, etc., even if the LLM generates them.

## License
MIT

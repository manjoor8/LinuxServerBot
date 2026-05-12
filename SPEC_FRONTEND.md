# LinuxServerBot — Frontend Specification

## Architecture

Single-page app served as static files by FastAPI. Three tab views: **Chat**, **Servers**, **Logs**. No build step, no framework — vanilla HTML/CSS/JS only.

---

## `frontend/index.html`

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>LinuxServerBot — AI Server Manager</title>
    <meta name="description" content="AI-powered Linux server management agent">
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="/static/css/style.css">
</head>
<body>
    <!-- TOP NAV BAR (glassmorphism) -->
    <nav class="nav-bar">
        <div class="nav-brand">
            <span class="nav-icon">🤖</span>
            <span class="nav-title">LinuxServerBot</span>
        </div>
        <div class="nav-tabs">
            <button class="nav-tab active" data-tab="chat">💬 Chat</button>
            <button class="nav-tab" data-tab="servers">🖥️ Servers</button>
            <button class="nav-tab" data-tab="logs">📋 Logs</button>
        </div>
    </nav>

    <!-- CHAT VIEW (default) -->
    <main id="view-chat" class="view active">
        <div class="chat-container">
            <div class="chat-header">
                <!-- Server selector dropdown -->
                <select id="server-select" class="server-select">
                    <option value="">Select a server...</option>
                </select>
                <div id="server-status" class="server-status"></div>
            </div>
            <div id="chat-messages" class="chat-messages">
                <!-- Welcome message on empty state -->
                <div class="chat-welcome">
                    <h2>👋 Welcome to LinuxServerBot</h2>
                    <p>Select a server and ask me to manage files, install packages, or check system status.</p>
                    <div class="example-prompts">
                        <button class="example-btn">List files in /var/www</button>
                        <button class="example-btn">Check disk usage</button>
                        <button class="example-btn">Install nginx</button>
                        <button class="example-btn">Show system memory</button>
                    </div>
                </div>
            </div>
            <div class="chat-input-bar">
                <input type="text" id="chat-input" placeholder="Ask me to manage your server..." autocomplete="off">
                <button id="chat-send" class="btn-primary">Send</button>
            </div>
        </div>
    </main>

    <!-- SERVERS VIEW -->
    <main id="view-servers" class="view">
        <div class="servers-header">
            <h1>Server Management</h1>
            <button id="btn-add-server" class="btn-primary">+ Add Server</button>
        </div>
        <div id="server-grid" class="server-grid">
            <!-- Server cards rendered by JS -->
        </div>
    </main>

    <!-- LOGS VIEW -->
    <main id="view-logs" class="view">
        <div class="logs-header">
            <h1>Audit Logs</h1>
            <div class="log-filters">
                <select id="log-filter-server" class="filter-select">
                    <option value="">All Servers</option>
                </select>
                <select id="log-filter-status" class="filter-select">
                    <option value="">All Status</option>
                    <option value="success">Success</option>
                    <option value="blocked">Blocked</option>
                    <option value="error">Error</option>
                </select>
            </div>
        </div>
        <div id="logs-table-container" class="logs-table-container">
            <!-- Table rendered by JS -->
        </div>
    </main>

    <!-- MODAL: Add/Edit Server -->
    <div id="server-modal" class="modal-overlay hidden">
        <div class="modal">
            <div class="modal-header">
                <h2 id="modal-title">Add Server</h2>
                <button class="modal-close">&times;</button>
            </div>
            <form id="server-form" class="modal-form">
                <input type="hidden" id="form-server-id">
                <div class="form-group">
                    <label for="form-name">Display Name</label>
                    <input type="text" id="form-name" required placeholder="Production Web Server">
                </div>
                <div class="form-group">
                    <label for="form-host">Host / IP</label>
                    <input type="text" id="form-host" required placeholder="192.168.1.100">
                </div>
                <div class="form-row">
                    <div class="form-group">
                        <label for="form-port">Port</label>
                        <input type="number" id="form-port" value="22">
                    </div>
                    <div class="form-group">
                        <label for="form-auth-type">Auth Type</label>
                        <select id="form-auth-type">
                            <option value="password">Password</option>
                            <option value="key">Private Key</option>
                        </select>
                    </div>
                </div>
                <div class="form-group">
                    <label for="form-username">Username</label>
                    <input type="text" id="form-username" required placeholder="root">
                </div>
                <div class="form-group" id="password-group">
                    <label for="form-password">Password</label>
                    <input type="password" id="form-password" placeholder="••••••••">
                </div>
                <div class="form-group hidden" id="key-group">
                    <label for="form-private-key">Private Key (PEM)</label>
                    <textarea id="form-private-key" rows="4" placeholder="-----BEGIN RSA PRIVATE KEY-----"></textarea>
                </div>
                <div class="modal-actions">
                    <button type="button" class="btn-ghost modal-cancel">Cancel</button>
                    <button type="submit" class="btn-primary">Save Server</button>
                </div>
            </form>
        </div>
    </div>

    <script src="/static/js/api.js"></script>
    <script src="/static/js/servers.js"></script>
    <script src="/static/js/chat.js"></script>
    <script src="/static/js/logs.js"></script>
    <script src="/static/js/app.js"></script>
</body>
</html>
```

---

## `frontend/css/style.css` — Design System

### Design Tokens

```css
:root {
    /* Colors */
    --bg-primary: #0f1117;
    --bg-secondary: #1a1d27;
    --bg-tertiary: #242836;
    --bg-hover: #2a2e3d;
    --text-primary: #e4e6eb;
    --text-secondary: #8b8fa3;
    --text-muted: #5c6070;
    --accent: #6c5ce7;
    --accent-hover: #7c6ef7;
    --accent-glow: rgba(108, 92, 231, 0.3);
    --success: #00b894;
    --error: #e17055;
    --warning: #fdcb6e;
    --border: rgba(255, 255, 255, 0.08);

    /* Typography */
    --font-sans: 'Inter', -apple-system, sans-serif;
    --font-mono: 'JetBrains Mono', monospace;

    /* Spacing & Sizing */
    --radius-sm: 8px;
    --radius-md: 12px;
    --radius-lg: 16px;
    --shadow-card: 0 4px 24px rgba(0, 0, 0, 0.3);
    --shadow-modal: 0 16px 48px rgba(0, 0, 0, 0.5);

    /* Glassmorphism */
    --glass-bg: rgba(26, 29, 39, 0.8);
    --glass-blur: blur(12px);
}
```

### Key Component Styles

**Nav Bar**: Fixed top, glassmorphism (`backdrop-filter: blur`), border-bottom subtle glow.

**Server Cards** (`.server-card`):
- `bg-secondary` background, `radius-md`, `shadow-card`
- Status indicator dot (green=connected, gray=unknown) in top-right
- Hover: slight lift (`transform: translateY(-2px)`) + accent border glow
- Buttons row at bottom: Test | Edit | Delete

**Chat Messages**:
- User messages: aligned right, accent background, rounded corners (top-right square)
- Agent messages: aligned left, `bg-tertiary`, rounded corners (top-left square)
- Fade-in animation on new messages

**Command Output Block** (`.command-block`):
- Background: `#0d1117` (GitHub dark)
- Font: `var(--font-mono)`, 13px
- Green `$` prompt prefix
- Copy button in top-right corner
- Max-height with scroll overflow
- Border-left: 3px solid accent

**Status Badges** (`.status-badge`):
- `success`: green bg, white text
- `blocked`: yellow/orange bg, dark text
- `error`: red bg, white text
- Pill shape (border-radius: 100px), small padding

**Modal**: Centered with backdrop blur overlay, slide-down animation on open.

**Log Table**: Striped rows, hover highlight, monospace for command columns, expandable rows for full output.

**Buttons**:
- `.btn-primary`: accent bg, white text, hover glow
- `.btn-danger`: error bg, white text
- `.btn-ghost`: transparent, text-secondary, hover bg-hover

**Form Inputs**: `bg-tertiary`, border `var(--border)`, focus ring with accent glow.

**Animations**:
```css
@keyframes fadeIn { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: translateY(0); } }
@keyframes slideDown { from { opacity: 0; transform: translateY(-20px); } to { opacity: 1; transform: translateY(0); } }
@keyframes pulse { 0%,100% { opacity: 1; } 50% { opacity: 0.5; } }
```

**Responsive**: Single column layout below 768px, stack form rows, full-width cards.

---

## `frontend/js/api.js`

```javascript
const API = {
    async request(method, endpoint, body = null) {
        const opts = { method, headers: { 'Content-Type': 'application/json' } };
        if (body) opts.body = JSON.stringify(body);
        const res = await fetch(`/api${endpoint}`, opts);
        if (!res.ok) throw new Error((await res.json()).detail || res.statusText);
        return res.json();
    },

    // Servers
    getServers()              { return this.request('GET', '/servers'); },
    getServer(id)             { return this.request('GET', `/servers/${id}`); },
    createServer(data)        { return this.request('POST', '/servers', data); },
    updateServer(id, data)    { return this.request('PUT', `/servers/${id}`, data); },
    deleteServer(id)          { return this.request('DELETE', `/servers/${id}`); },
    testServer(id)            { return this.request('POST', `/servers/${id}/test`); },

    // Agent
    execute(serverId, prompt) { return this.request('POST', '/agent/execute', { server_id: serverId, prompt }); },

    // Logs
    getLogs(params = {})      { 
        const qs = new URLSearchParams(params).toString();
        return this.request('GET', `/logs${qs ? '?' + qs : ''}`); 
    },
    getLog(id)                { return this.request('GET', `/logs/${id}`); },
};
```

---

## `frontend/js/app.js`

```javascript
// State
const state = { currentTab: 'chat', servers: [], selectedServerId: null };

// Tab switching
document.querySelectorAll('.nav-tab').forEach(tab => {
    tab.addEventListener('click', () => switchTab(tab.dataset.tab));
});

function switchTab(tabName) {
    state.currentTab = tabName;
    // Toggle active class on tabs and views
    // Call refresh function for the activated tab:
    //   chat -> refreshChat()
    //   servers -> refreshServers()
    //   logs -> refreshLogs()
}

// Init on DOMContentLoaded
async function init() {
    state.servers = await API.getServers();
    populateServerDropdowns();
    switchTab('chat');
}

function populateServerDropdowns() {
    // Fill #server-select in chat view
    // Fill #log-filter-server in logs view
}

document.addEventListener('DOMContentLoaded', init);
```

---

## `frontend/js/servers.js`

```javascript
function refreshServers() {
    // Fetch servers, render cards into #server-grid
}

function renderServerCard(server) {
    // Create card element with: name, host:port, auth_type badge, status dot
    // Buttons: Test Connection | Edit | Delete
}

function openAddModal() {
    // Clear form, set title "Add Server", show modal
}

function openEditModal(server) {
    // Pre-fill form (except password — leave blank), set title "Edit Server", show modal
}

async function handleSaveServer(e) {
    e.preventDefault();
    // Collect form data
    // If form-server-id is set -> updateServer, else -> createServer
    // Refresh server list, close modal
    // Show toast notification on success/error
}

async function handleDeleteServer(id) {
    // Confirm dialog -> deleteServer(id) -> refresh
}

async function handleTestServer(id) {
    // Call testServer(id)
    // Update card status dot (green/red)
    // Show toast with result
}

// Auth type toggle: show/hide password vs private key fields
document.getElementById('form-auth-type').addEventListener('change', (e) => {
    // Toggle #password-group and #key-group visibility
});
```

---

## `frontend/js/chat.js`

```javascript
function refreshChat() {
    // Check if server is selected, show/hide welcome state
}

async function handleSend() {
    const prompt = document.getElementById('chat-input').value.trim();
    const serverId = state.selectedServerId;
    if (!prompt || !serverId) return;

    appendMessage('user', prompt);
    clearInput();
    showTypingIndicator();

    try {
        const result = await API.execute(serverId, prompt);
        removeTypingIndicator();

        // Show explanation
        appendMessage('agent', result.explanation);

        // Show commands executed
        if (result.commands?.length) {
            appendCommandBlock(result.commands, result.output);
        }

        // Show blocked commands with warning
        if (result.blocked_commands?.length) {
            appendBlockedWarning(result.blocked_commands);
        }
    } catch (err) {
        removeTypingIndicator();
        appendMessage('agent', `Error: ${err.message}`, 'error');
    }
}

function appendMessage(role, text, type = '') {
    // Create .chat-message element with role class
    // Apply fade-in animation
    // Scroll to bottom
}

function appendCommandBlock(commands, output) {
    // Create .command-block element
    // Show commands with $ prefix
    // Show output below
    // Add copy button
}

function appendBlockedWarning(commands) {
    // Create warning-styled message listing blocked commands
    // Use .status-badge.blocked styling
}

// Example prompt buttons
document.addEventListener('click', (e) => {
    if (e.target.classList.contains('example-btn')) {
        document.getElementById('chat-input').value = e.target.textContent;
        handleSend();
    }
});

// Enter key to send
document.getElementById('chat-input').addEventListener('keydown', (e) => {
    if (e.key === 'Enter') handleSend();
});
```

---

## `frontend/js/logs.js`

```javascript
async function refreshLogs() {
    const params = {};
    const serverFilter = document.getElementById('log-filter-server').value;
    const statusFilter = document.getElementById('log-filter-status').value;
    if (serverFilter) params.server_id = serverFilter;
    if (statusFilter) params.status = statusFilter;

    const logs = await API.getLogs(params);
    renderLogTable(logs);
}

function renderLogTable(logs) {
    // Create <table> with columns: Time, Server, Prompt, Command, Status
    // Each row is clickable to expand and show full command_output
    // Status column uses .status-badge
    // Prompt and Command columns: truncate with ellipsis, show full on expand
    // Empty state: "No logs found" message
}

// Filter change listeners -> refreshLogs()
```

---

## UI Behavior Summary

| Interaction | Behavior |
|------------|----------|
| Tab switch | Fade transition, refresh data for active tab |
| Add server | Modal slide-down, form validation, toast on save |
| Test connection | Button shows spinner, card dot turns green/red |
| Send prompt | User bubble appears, typing indicator, then agent response with command block |
| Blocked command | Orange/yellow warning card with shield icon |
| Error | Red-tinted message with error details |
| Log row click | Expands to show full command output in terminal block |
| Example prompts | Click fills input and auto-sends |

---

## Security Rules for Frontend

1. **Never display** `encrypted_password` or `encrypted_private_key` — API doesn't return them
2. Password input fields use `type="password"` — never shown in plaintext
3. On edit, password field is blank — user must re-enter to change
4. No sensitive data stored in localStorage or sessionStorage

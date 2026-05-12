async function refreshServers() {
    const grid = document.getElementById('server-grid');
    grid.innerHTML = '<div class="loading">Loading servers...</div>';
    
    try {
        state.servers = await API.getServers();
        grid.innerHTML = '';
        state.servers.forEach(server => {
            grid.appendChild(renderServerCard(server));
        });
        populateServerDropdowns();
    } catch (err) {
        grid.innerHTML = `<div class="error">Error: ${err.message}</div>`;
    }
}

function renderServerCard(server) {
    const card = document.createElement('div');
    card.className = 'server-card';
    
    const isOnline = server.os_info ? 'online' : '';
    
    card.innerHTML = `
        <div class="status-dot ${isOnline}"></div>
        <h3 style="margin-bottom: 8px;">${server.name}</h3>
        <p style="color: var(--text-secondary); font-size: 14px; margin-bottom: 4px;">${server.username}@${server.host}:${server.port}</p>
        <p style="color: var(--text-muted); font-size: 12px; margin-bottom: 4px;">Distro: ${server.distro || 'Unknown'}</p>
        <p style="color: var(--text-muted); font-size: 12px; margin-bottom: 16px;">Auth: ${server.auth_type}</p>
        <div class="card-actions" style="display: flex; gap: 8px;">
            <button class="btn-primary btn-sm test-btn" data-id="${server.id}" style="padding: 4px 12px; font-size: 12px;">Test</button>
            <button class="btn-ghost btn-sm edit-btn" data-id="${server.id}" style="padding: 4px 12px; font-size: 12px;">Edit</button>
            <button class="btn-ghost btn-sm delete-btn" data-id="${server.id}" style="padding: 4px 12px; font-size: 12px; color: var(--error);">Delete</button>
        </div>
    `;
    
    card.querySelector('.test-btn').addEventListener('click', () => handleTestServer(server.id));
    card.querySelector('.edit-btn').addEventListener('click', () => openEditModal(server));
    card.querySelector('.delete-btn').addEventListener('click', () => handleDeleteServer(server.id));
    
    return card;
}

const modal = document.getElementById('server-modal');
const serverForm = document.getElementById('server-form');

document.getElementById('btn-add-server').addEventListener('click', openAddModal);
document.querySelector('.modal-close').addEventListener('click', closeModal);
document.querySelector('.modal-cancel').addEventListener('click', closeModal);

function openAddModal() {
    document.getElementById('modal-title').textContent = 'Add Server';
    document.getElementById('form-server-id').value = '';
    serverForm.reset();
    toggleAuthFields();
    modal.classList.remove('hidden');
}

function openEditModal(server) {
    document.getElementById('modal-title').textContent = 'Edit Server';
    document.getElementById('form-server-id').value = server.id;
    document.getElementById('form-name').value = server.name;
    document.getElementById('form-host').value = server.host;
    document.getElementById('form-port').value = server.port;
    document.getElementById('form-distro').value = server.distro || '';
    document.getElementById('form-username').value = server.username;
    document.getElementById('form-auth-type').value = server.auth_type;
    toggleAuthFields();
    modal.classList.remove('hidden');
}

function closeModal() {
    modal.classList.add('hidden');
}

function toggleAuthFields() {
    const authType = document.getElementById('form-auth-type').value;
    // Password field is always needed (either for SSH login, private key passphrase, or sudo)
    document.getElementById('password-group').classList.remove('hidden');
    document.getElementById('key-group').classList.toggle('hidden', authType !== 'key');
}

document.getElementById('form-auth-type').addEventListener('change', toggleAuthFields);

serverForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const serverId = document.getElementById('form-server-id').value;
    const data = {
        name: document.getElementById('form-name').value,
        host: document.getElementById('form-host').value,
        port: parseInt(document.getElementById('form-port').value),
        distro: document.getElementById('form-distro').value,
        username: document.getElementById('form-username').value,
        auth_type: document.getElementById('form-auth-type').value
    };
    
    const pwd = document.getElementById('form-password').value;
    if (pwd) data.password = pwd;
    
    const key = document.getElementById('form-private-key').value;
    if (key) data.private_key = key;
    
    try {
        if (serverId) {
            await API.updateServer(serverId, data);
        } else {
            await API.createServer(data);
        }
        closeModal();
        refreshServers();
    } catch (err) {
        alert("Error saving server: " + err.message);
    }
});

async function handleDeleteServer(id) {
    if (confirm("Are you sure you want to delete this server?")) {
        try {
            await API.deleteServer(id);
            refreshServers();
        } catch (err) {
            alert("Error deleting server: " + err.message);
        }
    }
}

async function handleTestServer(id) {
    const btn = document.querySelector(`.test-btn[data-id="${id}"]`);
    const originalText = btn.textContent;
    btn.textContent = '...';
    btn.disabled = true;
    
    try {
        const result = await API.testServer(id);
        if (result.success) {
            alert("Connection successful! Cached OS info.");
        } else {
            alert("Connection failed: " + result.error);
        }
        refreshServers();
    } catch (err) {
        alert("Error testing server: " + err.message);
    } finally {
        btn.textContent = originalText;
        btn.disabled = false;
    }
}

// State
const state = { 
    currentTab: 'chat', 
    servers: [], 
    selectedServerId: null 
};

// Tab switching
document.querySelectorAll('.nav-tab').forEach(tab => {
    tab.addEventListener('click', () => switchTab(tab.dataset.tab));
});

function switchTab(tabName) {
    state.currentTab = tabName;
    
    // Toggle active class on tabs
    document.querySelectorAll('.nav-tab').forEach(t => {
        t.classList.toggle('active', t.dataset.tab === tabName);
    });
    
    // Toggle active class on views
    document.querySelectorAll('.view').forEach(v => {
        v.classList.toggle('active', v.id === `view-${tabName}`);
    });
    
    // Refresh data for the active tab
    if (tabName === 'chat') refreshChat();
    if (tabName === 'servers') refreshServers();
    if (tabName === 'logs') refreshLogs();
}

// Global server populate
async function populateServerDropdowns() {
    const servers = state.servers;
    
    // Chat selector
    const chatSelect = document.getElementById('server-select');
    chatSelect.innerHTML = '<option value="">Select a server...</option>';
    
    // Log filter
    const logSelect = document.getElementById('log-filter-server');
    logSelect.innerHTML = '<option value="">All Servers</option>';
    
    servers.forEach(s => {
        const opt = `<option value="${s.id}">${s.name} (${s.host})</option>`;
        chatSelect.innerHTML += opt;
        logSelect.innerHTML += opt;
    });
    
    if (state.selectedServerId) {
        chatSelect.value = state.selectedServerId;
    }
}

// Init on DOMContentLoaded
async function init() {
    try {
        state.servers = await API.getServers();
        populateServerDropdowns();
    } catch (err) {
        console.error("Failed to load servers:", err);
    }
    switchTab('chat');
}

document.addEventListener('DOMContentLoaded', init);

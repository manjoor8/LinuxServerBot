async function refreshLogs() {
    const container = document.getElementById('logs-table-container');
    container.innerHTML = '<div style="padding: 24px; text-align: center;">Loading logs...</div>';
    
    const params = {};
    const serverFilter = document.getElementById('log-filter-server').value;
    const statusFilter = document.getElementById('log-filter-status').value;
    
    if (serverFilter) params.server_id = serverFilter;
    if (statusFilter) params.status = statusFilter;

    try {
        const logs = await API.getLogs(params);
        renderLogTable(logs);
    } catch (err) {
        container.innerHTML = `<div style="padding: 24px; text-align: center; color: var(--error);">Error: ${err.message}</div>`;
    }
}

function renderLogTable(logs) {
    const container = document.getElementById('logs-table-container');
    if (logs.length === 0) {
        container.innerHTML = '<div style="padding: 40px; text-align: center; color: var(--text-secondary);">No logs found.</div>';
        return;
    }

    let html = `
        <table>
            <thead>
                <tr>
                    <th>Time</th>
                    <th>Server</th>
                    <th>Prompt</th>
                    <th>Status</th>
                </tr>
            </thead>
            <tbody>
    `;

    logs.forEach(log => {
        const date = new Date(log.created_at).toLocaleString();
        const cmd = log.generated_command || "(None)";
        const out = log.command_output || "(No output)";
        
        // Truncate massive outputs for the log view to avoid browser lag
        const displayOut = out.length > 50000 ? out.substring(0, 50000) + "\n... [TRUNCATED DUE TO SIZE] ..." : out;

        html += `
            <tr class="log-row" data-id="${log.id}" style="cursor: pointer;">
                <td style="white-space: nowrap;">${date}</td>
                <td>${log.server_name || 'Deleted Server'}</td>
                <td style="max-width: 300px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">${log.user_prompt}</td>
                <td><span class="status-badge ${log.status}">${log.status}</span></td>
            </tr>
            <tr id="details-${log.id}" class="hidden">
                <td colspan="4" style="background: var(--bg-tertiary); padding: 0;">
                    <div style="padding: 16px; border-bottom: 2px solid var(--accent);">
                        <p style="margin-bottom: 8px; font-weight: 600; color: var(--text-secondary); font-size: 12px;">FULL COMMAND:</p>
                        <pre style="background: #000; padding: 12px; border-radius: 4px; font-family: var(--font-mono); font-size: 11px; overflow-x: auto; color: var(--success); margin-bottom: 16px;">${cmd}</pre>
                        <p style="margin: 0 0 8px; font-weight: 600; color: var(--text-secondary); font-size: 12px;">COMMAND OUTPUT:</p>
                        <pre style="background: #000; padding: 12px; border-radius: 4px; font-family: var(--font-mono); font-size: 11px; overflow-x: auto; color: var(--text-primary); max-height: 400px; overflow-y: auto;">${displayOut}</pre>
                    </div>
                </td>
            </tr>
        `;
    });

    html += '</tbody></table>';
    container.innerHTML = html;

    // Add click events to expand
    document.querySelectorAll('.log-row').forEach(row => {
        row.addEventListener('click', () => {
            const details = document.getElementById(`details-${row.dataset.id}`);
            details.classList.toggle('hidden');
        });
    });
}

document.getElementById('log-filter-server').addEventListener('change', refreshLogs);
document.getElementById('log-filter-status').addEventListener('change', refreshLogs);

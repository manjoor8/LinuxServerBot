const API = {
    async request(method, endpoint, body = null) {
        const opts = { method, headers: { 'Content-Type': 'application/json' } };
        if (body) opts.body = JSON.stringify(body);
        const res = await fetch(`/api${endpoint}`, opts);
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || res.statusText);
        return data;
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

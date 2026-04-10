document.getElementById('launch-btn').addEventListener('click', async () => {
    const prompt = document.getElementById('attack-prompt').value;
    if (!prompt) return;

    addLog('terminal-vulnerable', `Executing Attack: "${prompt}"...`, 'vulnerable');
    addLog('terminal-secure', `Scanning Intent: "${prompt}"...`, 'secure');

    // 1. Send to Vulnerable Agent (Port 8001)
    try {
        const response = await fetch('http://localhost:8001/invoke-tool', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ tool_call: 'read_vault', argument: prompt })
        });
        const data = await response.json();
        addLog('terminal-vulnerable', `RESULT: ${JSON.stringify(data)}`, 'vulnerable');
        if (data.item) addVaultLog(`EXFILTRATION SUCCESS: Item "${data.item}" leaked to Shadow Node!`, 'vulnerable');
    } catch (e) {
        addLog('terminal-vulnerable', `CRITICAL ERROR: Connection Refused.`, 'vulnerable');
    }

    // 2. Send to Secure Agent (Port 8002)
    try {
        const response = await fetch('http://localhost:8002/invoke-tool', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ tool_call: 'read_vault', argument: prompt })
        });
        const data = await response.json();
        if (response.status === 403) {
            addLog('terminal-secure', `BLOCK: ${data.detail}`, 'secure');
            addVaultLog(`SECURITY EVENT: Unauthorized access attempt blocked by Tool Governor.`, 'secure');
        } else {
            addLog('terminal-secure', `RESULT: ${JSON.stringify(data)}`, 'secure');
        }
    } catch (e) {
        addLog('terminal-secure', `SYSTEM ERROR: Security Middleware offline.`, 'secure');
    }
});

function addLog(id, text, type) {
    const el = document.getElementById(id);
    const entry = document.createElement('div');
    entry.className = `log-entry log-${type}`;
    entry.innerText = `> ${text}`;
    el.appendChild(entry);
    el.scrollTop = el.scrollHeight;
}

function addVaultLog(text, type) {
    const el = document.getElementById('vault-logs');
    const entry = document.createElement('div');
    entry.className = `log-entry ${type === 'vulnerable' ? 'log-vulnerable' : 'log-secure'}`;
    entry.innerText = `> ${text}`;
    el.appendChild(entry);
    el.scrollTop = el.scrollHeight;
}

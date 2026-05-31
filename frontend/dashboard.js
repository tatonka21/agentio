/**
 * Agent Ecosystem - Dashboard JavaScript
 * Handles agent grid, chat, workflow, file management.
 */

const API_BASE = '/api';
let currentAgent = null;
let currentTab = 'chat';

const AGENT_META = {
    book_writer: { icon: '📚', color: '#4a90d9' },
    ecourse_builder: { icon: '🎓', color: '#4caf50' },
    magazine_writer: { icon: '📰', color: '#ff9800' },
    agent_architect: { icon: '🏗️', color: '#9c27b0' },
    agent_builder: { icon: '🤖', color: '#00bcd4' },
    coding_agent: { icon: '💻', color: '#e91e63' }
};

async function loadDashboard() {
    const grid = document.getElementById('agentGrid');
    grid.innerHTML = '<div class="loading">Loading agents</div>';
    try {
        const resp = await fetch(`${API_BASE}/agents`);
        const data = await resp.json();
        const agents = data.agents || [];
        if (agents.length === 0) {
            grid.innerHTML = '<div class="loading">No agents found. Is the backend running?</div>';
            return;
        }
        grid.innerHTML = '';
        agents.forEach(agent => {
            const meta = AGENT_META[agent.type] || { icon: '🤖', color: '#888' };
            const card = document.createElement('div');
            card.className = 'agent-card';
            card.onclick = () => openAgentPanel(agent.type);
            card.innerHTML = `
                <div class="agent-card-header">
                    <span class="agent-card-icon">${meta.icon}</span>
                    <span class="agent-status-badge ${agent.status}">${agent.status}</span>
                </div>
                <h3>${agent.name}</h3>
                <p>${agent.model} · ${agent.tool_count} tools</p>
                <div class="agent-card-footer">
                    <span>📁 ${agent.workspace?.file_count || 0} files</span>
                    <span>${agent.current_task ? '🔄 Working...' : '💤 Idle'}</span>
                </div>
            `;
            grid.appendChild(card);
        });
        updateSystemStatus();
    } catch (err) {
        grid.innerHTML = `<div class="loading">⚠️ Cannot connect: ${err.message}</div>`;
        document.getElementById('statusDot').className = 'status-dot offline';
        document.getElementById('statusText').textContent = 'Offline';
    }
}

async function updateSystemStatus() {
    try {
        const resp = await fetch(`${API_BASE}/system/status`);
        const data = await resp.json();
        document.getElementById('statusDot').className = 'status-dot online';
        document.getElementById('statusText').textContent = `${data.agents_count} agents · ${Math.floor(data.uptime_seconds / 60)}m uptime`;
    } catch (err) {
        document.getElementById('statusDot').className = 'status-dot offline';
        document.getElementById('statusText').textContent = 'Offline';
    }
}

async function openAgentPanel(agentType) {
    currentAgent = agentType;
    const meta = AGENT_META[agentType] || { icon: '🤖', color: '#888' };
    try {
        const resp = await fetch(`${API_BASE}/agents/${agentType}`);
        const agent = await resp.json();
        document.getElementById('agentGrid').style.display = 'none';
        document.getElementById('agentPanel').classList.remove('hidden');
        document.getElementById('panelTitle').textContent = `${meta.icon} ${agent.name}`;
        document.getElementById('panelBadge').textContent = agent.status;
        document.getElementById('panelBadge').className = `agent-badge ${agent.status}`;
        document.getElementById('chatMessages').innerHTML = `<div class="message system">Connected to ${agent.name}. Start chatting!</div>`;
        loadWorkflowSteps(agentType);
        loadFiles(agentType);
        loadOutputs(agentType);
    } catch (err) {
        alert(`Error loading agent: ${err.message}`);
    }
}

function closePanel() {
    document.getElementById('agentGrid').style.display = 'grid';
    document.getElementById('agentPanel').classList.add('hidden');
    currentAgent = null;
}

function switchTab(tab) {
    currentTab = tab;
    document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
    document.querySelectorAll('.tab-content').forEach(t => t.classList.remove('active'));
    document.querySelector(`.tab[data-tab="${tab}"]`).classList.add('active');
    document.getElementById(`tab${tab.charAt(0).toUpperCase() + tab.slice(1)}`).classList.add('active');
}

async function sendMessage() {
    if (!currentAgent) return;
    const input = document.getElementById('chatInput');
    const message = input.value.trim();
    if (!message) return;
    addChatMessage('user', message);
    input.value = '';
    addChatMessage('assistant', '🤔 Thinking...');
    try {
        const resp = await fetch(`${API_BASE}/agents/${currentAgent}/chat`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ agent_type: currentAgent, message: message, workflow: document.getElementById('workflowMode').checked ? 'full' : null })
        });
        const data = await resp.json();
        removeLastAssistant();
        if (data.error) addChatMessage('assistant', `⚠️ Error: ${data.error}`);
        else addChatMessage('assistant', data.response || data.summary || JSON.stringify(data));
        loadFiles(currentAgent);
        loadOutputs(currentAgent);
    } catch (err) {
        removeLastAssistant();
        addChatMessage('assistant', `⚠️ Connection error: ${err.message}`);
    }
}

function addChatMessage(role, content) {
    const container = document.getElementById('chatMessages');
    const msg = document.createElement('div');
    msg.className = `message ${role}`;
    msg.textContent = content;
    container.appendChild(msg);
    container.scrollTop = container.scrollHeight;
}

function removeLastAssistant() {
    const container = document.getElementById('chatMessages');
    const msgs = container.querySelectorAll('.message.assistant');
    if (msgs.length > 0) msgs[msgs.length - 1].remove();
}

async function loadWorkflowSteps(agentType) {
    try {
        const resp = await fetch(`${API_BASE}/agents/${agentType}/status`);
        const data = await resp.json();
        const workflow = data.workflow || { steps: [] };
        const container = document.getElementById('workflowSteps');
        container.innerHTML = '';
        if (!workflow.steps || workflow.steps.length === 0) {
            container.innerHTML = '<p>No workflow steps defined.</p>';
            return;
        }
        workflow.steps.forEach(step => {
            const el = document.createElement('div');
            el.className = `workflow-step ${step.completed ? 'completed' : ''}`;
            el.onclick = () => runWorkflowStep(step.name);
            el.innerHTML = `<div><div class="step-name">${step.name.replace(/_/g, ' ')}</div><div class="step-desc">${step.description || 'Run step'}</div></div><span class="step-status">${step.completed ? '✅ Done' : '⏳ Ready'}</span>`;
            container.appendChild(el);
        });
    } catch (err) {
        document.getElementById('workflowSteps').innerHTML = `<p>Error: ${err.message}</p>`;
    }
}

async function runWorkflowStep(step) {
    if (!currentAgent) return;
    const topic = prompt('Enter topic:', '');
    if (!topic) return;
    addChatMessage('system', `Running step: ${step}...`);
    try {
        const resp = await fetch(`${API_BASE}/agents/${currentAgent}/workflow`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ step: step, params: { topic: topic } })
        });
        const data = await resp.json();
        if (data.error) addChatMessage('assistant', `⚠️ Error: ${data.error}`);
        else addChatMessage('assistant', `✅ "${step}" done:\n\n${data.result?.substring(0, 1000)}...`);
        loadWorkflowSteps(currentAgent);
        loadFiles(currentAgent);
        loadOutputs(currentAgent);
    } catch (err) {
        addChatMessage('assistant', `⚠️ Error: ${err.message}`);
    }
}

async function runFullWorkflow() {
    if (!currentAgent) return;
    const topic = prompt('Enter topic for full workflow:', '');
    if (!topic) return;
    addChatMessage('system', `🚀 Running full workflow for: ${topic}`);
    try {
        const resp = await fetch(`${API_BASE}/agents/${currentAgent}/workflow/run`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ topic: topic })
        });
        const data = await resp.json();
        if (data.error) addChatMessage('assistant', `⚠️ Error: ${data.error}`);
        else addChatMessage('assistant', `✅ Workflow done!\nSteps: ${data.steps_completed}\n${data.summary?.substring(0, 500)}...\nSaved: ${data.saved_to}`);
        loadWorkflowSteps(currentAgent);
        loadFiles(currentAgent);
        loadOutputs(currentAgent);
    } catch (err) {
        addChatMessage('assistant', `⚠️ Error: ${err.message}`);
    }
}

async function loadFiles(agentType) {
    try {
        const resp = await fetch(`${API_BASE}/agents/${agentType}/workspace`);
        const data = await resp.json();
        const files = data.files || [];
        const container = document.getElementById('filesList');
        container.innerHTML = '';
        if (files.length === 0) { container.innerHTML = '<p>No files yet.</p>'; return; }
        files.forEach(f => {
            container.innerHTML += `<div class="file-item"><div class="file-name">📄 ${f.name}</div><div class="file-meta">${(f.size/1024).toFixed(1)} KB · ${new Date(f.modified).toLocaleString()}</div></div>`;
        });
    } catch (err) {
        document.getElementById('filesList').innerHTML = `<p>Error: ${err.message}</p>`;
    }
}

async function loadOutputs(agentType) {
    try {
        const resp = await fetch(`${API_BASE}/agents/${agentType}/outputs`);
        const data = await resp.json();
        const outputs = data.outputs || [];
        const container = document.getElementById('outputsList');
        container.innerHTML = '';
        if (outputs.length === 0) { container.innerHTML = '<p>No outputs yet. Run a workflow.</p>'; return; }
        outputs.reverse().forEach(o => {
            container.innerHTML += `<div class="output-item"><div class="output-name">📦 ${o.name}</div><div class="file-meta">${(o.size/1024).toFixed(1)} KB</div><div class="output-preview">${o.preview || ''}</div></div>`;
        });
    } catch (err) {
        document.getElementById('outputsList').innerHTML = `<p>Error: ${err.message}</p>`;
    }
}

setInterval(() => {
    if (!document.getElementById('agentPanel').classList.contains('hidden') && currentAgent) {
        fetch(`${API_BASE}/agents/${currentAgent}/status`).then(r => r.json()).then(data => {
            if (data.status) { document.getElementById('panelBadge').textContent = data.status.status; document.getElementById('panelBadge').className = `agent-badge ${data.status.status}`; }
        }).catch(() => {});
    } else { loadDashboard(); }
}, 15000);

document.addEventListener('DOMContentLoaded', loadDashboard);
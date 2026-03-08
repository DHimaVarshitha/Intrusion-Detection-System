
document.addEventListener('DOMContentLoaded', () => {
    const fileInput = document.querySelector('.file-input');
    const dropArea = document.getElementById('drop-area');
    const fileMsg = document.querySelector('.file-msg');
    const analyzeBtn = document.querySelector('.analyze-btn');
    const resultsArea = document.getElementById('results-area');
    const logContainer = document.getElementById('log-container');
    const loader = document.querySelector('.loader');
    const btnText = document.querySelector('.btn-text');

    // Initial load of logs
    fetchLogs();

    async function fetchLogs() {
        console.log("Fetching logs...");
        try {
            const response = await fetch('/logs');
            console.log("Logs response status:", response.status);
            const logs = await response.json();
            console.log("Logs data received:", logs);

            if (logs.length === 0) {
                logContainer.innerHTML = '<div class="log-entry" style="text-align: center; color: var(--text-dim);">No recent activity recorded.</div>';
                return;
            }

            logContainer.innerHTML = '';
            logs.forEach((log, index) => {
                const div = document.createElement('div');
                div.className = 'log-entry';
                if (index === 0) div.classList.add('newest');
                div.textContent = log;
                logContainer.appendChild(div);
            });
        } catch (error) {
            console.error('Error fetching logs:', error);
            logContainer.innerHTML = '<div class="log-entry" style="color: var(--danger);">Failed to load activity logs. Check console for details.</div>';
        }
    }

    // File Input Logic
    fileInput.addEventListener('change', () => {
        if (fileInput.files.length > 0) {
            fileMsg.textContent = `Selected: ${fileInput.files[0].name}`;
            analyzeBtn.disabled = false;
        } else {
            fileMsg.textContent = "Drag & Drop Traffic Data";
            analyzeBtn.disabled = true;
        }
    });

    // Drag and Drop
    ['dragenter', 'dragover'].forEach(eventName => {
        fileInput.addEventListener(eventName, () => dropArea.classList.add('is-active'), false);
    });
    ['dragleave', 'drop'].forEach(eventName => {
        fileInput.addEventListener(eventName, () => dropArea.classList.remove('is-active'), false);
    });

    // Analysis Logic
    analyzeBtn.addEventListener('click', async () => {
        if (fileInput.files.length === 0) return;

        const formData = new FormData();
        formData.append('file', fileInput.files[0]);

        // UI Feedback
        analyzeBtn.disabled = true;
        btnText.style.display = 'none';
        loader.style.display = 'inline-block';
        resultsArea.style.display = 'none';

        try {
            const response = await fetch('/predict', {
                method: 'POST',
                body: formData
            });

            const result = await response.json();

            if (response.ok) {
                renderResults(result);
                fetchLogs(); // Refresh logs after new prediction
            } else {
                alert(`Analysis Error: ${result.error}`);
            }
        } catch (error) {
            console.error('Prediction error:', error);
            alert('A network error occurred during analysis.');
        } finally {
            analyzeBtn.disabled = false;
            btnText.style.display = 'inline-block';
            loader.style.display = 'none';
        }
    });

    function renderResults(data) {
        // Basic Metrics
        const attackEl = document.getElementById('attack-type');
        const confEl = document.getElementById('confidence');
        const sevEl = document.getElementById('severity');
        const detailsEl = document.getElementById('analysis-details');

        attackEl.textContent = data.attack_type;
        confEl.textContent = `${data.confidence}%`;
        sevEl.textContent = data.severity;
        detailsEl.textContent = data.details;

        // Colors
        attackEl.className = 'metric-value';
        sevEl.className = 'metric-value';

        const type = data.attack_type.toLowerCase();
        const sev = data.severity.toLowerCase();

        attackEl.classList.add(`status-${type}`);
        sevEl.classList.add(`status-${sev}`);

        // Precautions
        const pList = document.getElementById('precautions-list');
        pList.innerHTML = '';

        const steps = data.precautions.split('\n');
        steps.forEach((step, i) => {
            const cleanStep = step.replace(/^\d+\.\s*/, '');
            if (cleanStep.trim()) {
                const itemDiv = document.createElement('div');
                itemDiv.className = 'p-item';
                itemDiv.innerHTML = `
                    <div class="p-icon">${i + 1}</div>
                    <div class="p-text">${cleanStep}</div>
                `;
                pList.appendChild(itemDiv);
            }
        });

        // Show Section
        resultsArea.style.display = 'block';
        resultsArea.scrollIntoView({ behavior: 'smooth' });
    }
});

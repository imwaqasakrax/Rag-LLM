const API_URL = "http://localhost:8000";

// Handle File Selection UI
function handleFileSelect() {
    const fileInput = document.getElementById('fileInput');
    const statusDiv = document.getElementById('selectedFiles');
    const uploadBtn = document.getElementById('uploadBtn');

    if (fileInput.files.length > 0) {
        statusDiv.textContent = `${fileInput.files.length} file(s) selected`;
        uploadBtn.disabled = false;
        uploadBtn.style.opacity = "1";
    } else {
        statusDiv.textContent = "";
        uploadBtn.disabled = true;
        uploadBtn.style.opacity = "0.5";
    }
}

async function uploadFiles() {
    const fileInput = document.getElementById('fileInput');
    const statusDiv = document.getElementById('uploadStatus');
    const uploadBtn = document.getElementById('uploadBtn');

    if (fileInput.files.length === 0) return;

    const formData = new FormData();
    for (const file of fileInput.files) {
        formData.append('files', file);
    }

    statusDiv.textContent = "Uploading & Indexing...";
    statusDiv.style.color = "var(--text-muted)";
    uploadBtn.disabled = true;

    try {
        const response = await fetch(`${API_URL}/documents`, {
            method: 'POST',
            body: formData
        });

        if (!response.ok) throw new Error('Upload failed');

        const result = await response.json();
        statusDiv.textContent = "✓ Upload complete";
        statusDiv.style.color = "var(--success)";

        // Reset input
        fileInput.value = "";
        handleFileSelect();
        fetchDocuments();

        setTimeout(() => { statusDiv.textContent = ""; }, 3000);

    } catch (error) {
        statusDiv.textContent = "❌ Error: " + error.message;
        statusDiv.style.color = "var(--error)";
        uploadBtn.disabled = false;
    }
}

function appendMessage(text, type, sources = null) {
    const container = document.getElementById('messageContainer');
    const msgDiv = document.createElement('div');
    msgDiv.className = `message ${type}`;

    // Convert newlines to breaks for AI responses
    if (type === 'ai') {
        text = text.replace(/\n/g, '<br>');
    }

    msgDiv.innerHTML = text;

    if (sources && sources.length > 0) {
        const sourceDiv = document.createElement('div');
        sourceDiv.className = 'sources';
        sourceDiv.innerHTML = '📚 Sources: ' + sources.join(', ');
        msgDiv.appendChild(sourceDiv);
    }

    container.appendChild(msgDiv);
    container.scrollTop = container.scrollHeight;
}

async function askQuestion() {
    const input = document.getElementById('questionInput');
    const question = input.value.trim();

    if (!question) return;

    // Add user message
    appendMessage(question, 'user');
    input.value = '';

    // Add loading placeholder
    const container = document.getElementById('messageContainer');
    const loadingDiv = document.createElement('div');
    loadingDiv.className = 'message ai loading-dots';
    loadingDiv.textContent = "Thinking";
    loadingDiv.id = "loadingMsg";
    container.appendChild(loadingDiv);
    container.scrollTop = container.scrollHeight;

    try {
        const response = await fetch(`${API_URL}/query`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ question: question })
        });

        const result = await response.json();

        // Remove loading
        document.getElementById('loadingMsg').remove();

        appendMessage(result.answer, 'ai', result.sources);

    } catch (error) {
        document.getElementById('loadingMsg').remove();
        appendMessage("Sorry, I encountered an error: " + error.message, 'ai');
    }
}

function handleEnter(e) {
    if (e.key === 'Enter') askQuestion();
}

async function fetchDocuments() {
    const list = document.getElementById('docList');
    try {
        const response = await fetch(`${API_URL}/documents`);
        const docs = await response.json();
        list.innerHTML = '';

        if (docs.length === 0) {
            list.innerHTML = '<li style="padding:1rem; color:var(--text-muted); text-align:center;">No documents</li>';
            return;
        }

        docs.forEach(doc => {
            const li = document.createElement('li');
            li.className = 'doc-item';

            li.innerHTML = `
                <div class="doc-name" title="${doc.title}">📄 ${doc.title}</div>
                <button class="delete-btn" onclick="deleteDocument('${doc.id}')" title="Delete">🗑</button>
            `;
            list.appendChild(li);
        });
    } catch (error) {
        console.error("Failed to fetch docs", error);
    }
}

async function deleteDocument(docId) {
    if (!confirm('Are you sure you want to delete this document?')) return;

    try {
        const res = await fetch(`${API_URL}/documents/${docId}`, { method: 'DELETE' });
        if (res.ok) fetchDocuments();
        else alert("Failed to delete");
    } catch (error) {
        alert("Delete failed");
    }
}

// Initial load
fetchDocuments();

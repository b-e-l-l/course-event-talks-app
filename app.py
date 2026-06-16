import re
import urllib.request
import feedparser
from flask import Flask, jsonify, render_template_string

app = Flask(__name__)

FEED_URL = "https://docs.cloud.google.com/feeds/bigquery-release-notes.xml"

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>BigQuery Release Notes Tracker</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg-primary: #0b0f19;
            --bg-secondary: #161f30;
            --bg-tertiary: #1f2d44;
            --accent-primary: #3b82f6;
            --accent-hover: #2563eb;
            --accent-gradient: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%);
            --tweet-color: #1d9bf0;
            --tweet-hover: #1a8cd8;
            --text-primary: #f8fafc;
            --text-secondary: #94a3b8;
            --text-muted: #64748b;
            --border-color: #2e3e56;
            --shadow-primary: 0 4px 20px 0 rgba(0, 0, 0, 0.3);
            --card-shadow: 0 8px 30px 0 rgba(0, 0, 0, 0.4);
            --radius-lg: 16px;
            --radius-md: 12px;
            --radius-sm: 8px;
            --transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }

        body {
            background-color: var(--bg-primary);
            color: var(--text-primary);
            font-family: 'Plus Jakarta Sans', sans-serif;
            line-height: 1.6;
            padding: 2rem 1rem;
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            align-items: center;
        }

        header {
            width: 100%;
            max-width: 1000px;
            margin-bottom: 2.5rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 1.5rem;
            border-bottom: 1px solid var(--border-color);
            padding-bottom: 1.5rem;
        }

        .brand-container {
            display: flex;
            align-items: center;
            gap: 0.75rem;
        }

        .brand-logo {
            width: 42px;
            height: 42px;
            background: var(--accent-gradient);
            border-radius: var(--radius-md);
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 800;
            font-size: 1.5rem;
            color: #fff;
            box-shadow: 0 0 15px rgba(59, 130, 246, 0.5);
            font-family: 'Outfit', sans-serif;
        }

        h1 {
            font-family: 'Outfit', sans-serif;
            font-size: 1.75rem;
            font-weight: 700;
            letter-spacing: -0.02em;
            background: linear-gradient(135deg, #fff 0%, #cbd5e1 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        .actions-bar {
            display: flex;
            align-items: center;
            gap: 1rem;
        }

        .btn {
            background-color: var(--bg-secondary);
            color: var(--text-primary);
            border: 1px solid var(--border-color);
            padding: 0.75rem 1.25rem;
            border-radius: var(--radius-md);
            font-family: 'Outfit', sans-serif;
            font-weight: 600;
            cursor: pointer;
            display: inline-flex;
            align-items: center;
            gap: 0.5rem;
            font-size: 0.95rem;
            transition: var(--transition);
            user-select: none;
        }

        .btn:hover {
            background-color: var(--bg-tertiary);
            border-color: var(--text-secondary);
            transform: translateY(-2px);
        }

        .btn-primary {
            background: var(--accent-gradient);
            border: none;
            color: white;
            box-shadow: 0 4px 12px rgba(59, 130, 246, 0.3);
        }

        .btn-primary:hover {
            background: var(--accent-gradient);
            filter: brightness(1.1);
            border-color: transparent;
            box-shadow: 0 6px 16px rgba(59, 130, 246, 0.4);
        }

        .btn-tweet {
            background-color: var(--tweet-color);
            color: white;
            border: none;
            padding: 0.5rem 1rem;
            font-size: 0.85rem;
            border-radius: var(--radius-sm);
        }

        .btn-tweet:hover {
            background-color: var(--tweet-hover);
            border-color: transparent;
            box-shadow: 0 4px 12px rgba(29, 155, 240, 0.3);
        }

        .spinner {
            width: 18px;
            height: 18px;
            border: 3px solid rgba(255,255,255,0.2);
            border-radius: 50%;
            border-top-color: white;
            animation: spin 0.8s linear infinite;
            display: none;
        }

        @keyframes spin {
            to { transform: rotate(360deg); }
        }

        .loading .spinner {
            display: inline-block;
        }
        
        .loading .btn-text {
            display: none;
        }

        main {
            width: 100%;
            max-width: 1000px;
            display: flex;
            flex-direction: column;
            gap: 1.5rem;
        }

        .search-container {
            position: relative;
            width: 100%;
        }

        .search-input {
            width: 100%;
            background-color: var(--bg-secondary);
            border: 1px solid var(--border-color);
            border-radius: var(--radius-md);
            padding: 0.9rem 1.2rem;
            color: var(--text-primary);
            font-family: inherit;
            font-size: 1rem;
            transition: var(--transition);
        }

        .search-input:focus {
            outline: none;
            border-color: var(--accent-primary);
            box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.2);
        }

        .updates-container {
            display: flex;
            flex-direction: column;
            gap: 1.5rem;
        }

        .card {
            background-color: var(--bg-secondary);
            border: 1px solid var(--border-color);
            border-radius: var(--radius-lg);
            padding: 1.75rem;
            box-shadow: var(--card-shadow);
            transition: var(--transition);
            position: relative;
            overflow: hidden;
        }

        .card::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            width: 4px;
            height: 100%;
            background: var(--accent-gradient);
            opacity: 0.7;
        }

        .card:hover {
            transform: translateY(-4px);
            border-color: #3b82f6aa;
            box-shadow: 0 12px 40px 0 rgba(0, 0, 0, 0.5);
        }

        .card-header {
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            margin-bottom: 1rem;
            gap: 1rem;
        }

        .card-title {
            font-family: 'Outfit', sans-serif;
            font-size: 1.25rem;
            font-weight: 700;
            color: var(--text-primary);
        }

        .card-date {
            font-size: 0.85rem;
            color: var(--text-muted);
            font-weight: 500;
        }

        .card-body {
            font-size: 0.975rem;
            color: var(--text-secondary);
            margin-bottom: 1.5rem;
        }

        .card-body a {
            color: var(--accent-primary);
            text-decoration: none;
            border-bottom: 1px dashed var(--accent-primary);
            transition: var(--transition);
        }

        .card-body a:hover {
            color: var(--text-primary);
            border-bottom-style: solid;
        }

        .card-body code {
            background-color: var(--bg-tertiary);
            padding: 0.15rem 0.4rem;
            border-radius: var(--radius-sm);
            font-family: monospace;
            font-size: 0.9em;
            color: #f43f5e;
        }

        .card-body pre {
            background-color: var(--bg-primary);
            padding: 1rem;
            border-radius: var(--radius-md);
            overflow-x: auto;
            margin: 1rem 0;
            border: 1px solid var(--border-color);
        }

        .card-body ul, .card-body ol {
            margin-left: 1.5rem;
            margin-top: 0.5rem;
            margin-bottom: 0.5rem;
        }

        .card-footer {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding-top: 1rem;
            border-top: 1px solid var(--border-color);
        }

        .type-badge {
            display: inline-flex;
            align-items: center;
            padding: 0.25rem 0.75rem;
            border-radius: 9999px;
            font-size: 0.75rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }

        .badge-feature { background: rgba(16, 185, 129, 0.15); color: #10b981; }
        .badge-change { background: rgba(59, 130, 246, 0.15); color: #3b82f6; }
        .badge-deprecation { background: rgba(245, 158, 11, 0.15); color: #f59e0b; }
        .badge-general { background: rgba(148, 163, 184, 0.15); color: #94a3b8; }

        .empty-state {
            text-align: center;
            padding: 4rem 2rem;
            background-color: var(--bg-secondary);
            border-radius: var(--radius-lg);
            border: 1px dashed var(--border-color);
            color: var(--text-secondary);
        }

        .empty-state h3 {
            font-family: 'Outfit', sans-serif;
            color: var(--text-primary);
            font-size: 1.25rem;
            margin-bottom: 0.5rem;
        }

        /* Tweet Generator Modal */
        .modal-overlay {
            position: fixed;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background-color: rgba(0,0,0,0.7);
            backdrop-filter: blur(8px);
            display: flex;
            align-items: center;
            justify-content: center;
            z-index: 1000;
            opacity: 0;
            pointer-events: none;
            transition: var(--transition);
        }

        .modal-overlay.active {
            opacity: 1;
            pointer-events: auto;
        }

        .modal {
            background-color: var(--bg-secondary);
            border: 1px solid var(--border-color);
            border-radius: var(--radius-lg);
            width: 90%;
            max-width: 600px;
            padding: 2rem;
            box-shadow: 0 20px 50px rgba(0,0,0,0.6);
            transform: scale(0.9);
            transition: var(--transition);
        }

        .modal-overlay.active .modal {
            transform: scale(1);
        }

        .modal-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 1.5rem;
        }

        .modal-title {
            font-family: 'Outfit', sans-serif;
            font-size: 1.5rem;
            font-weight: 700;
        }

        .close-btn {
            background: none;
            border: none;
            color: var(--text-secondary);
            font-size: 1.5rem;
            cursor: pointer;
            transition: var(--transition);
        }

        .close-btn:hover {
            color: var(--text-primary);
        }

        .tweet-textarea {
            width: 100%;
            height: 150px;
            background-color: var(--bg-primary);
            border: 1px solid var(--border-color);
            border-radius: var(--radius-md);
            padding: 1rem;
            color: var(--text-primary);
            font-family: inherit;
            font-size: 1rem;
            resize: none;
            margin-bottom: 1rem;
            transition: var(--transition);
        }

        .tweet-textarea:focus {
            outline: none;
            border-color: var(--tweet-color);
            box-shadow: 0 0 0 3px rgba(29, 155, 240, 0.2);
        }

        .tweet-stats {
            display: flex;
            justify-content: space-between;
            align-items: center;
            font-size: 0.875rem;
            color: var(--text-muted);
            margin-bottom: 1.5rem;
        }

        .char-counter.danger {
            color: #ef4444;
            font-weight: 700;
        }

        .modal-footer {
            display: flex;
            justify-content: flex-end;
            gap: 1rem;
        }
    </style>
</head>
<body>

    <header>
        <div class="brand-container">
            <div class="brand-logo">BQ</div>
            <div>
                <h1>BigQuery Release Notes</h1>
                <p style="font-size: 0.85rem; color: var(--text-muted)">Real-time Google Cloud Platform updates &amp; Twitter sharing</p>
            </div>
        </div>
        <div class="actions-bar">
            <button id="refreshBtn" class="btn btn-primary">
                <span class="spinner" id="spinner"></span>
                <span class="btn-text" id="btnText">Refresh Feed</span>
            </button>
        </div>
    </header>

    <main>
        <div class="search-container">
            <input type="text" id="searchInput" class="search-input" placeholder="Search updates by keyword, type, or date...">
        </div>

        <div id="updatesContainer" class="updates-container">
            <!-- Updates will be loaded dynamically here -->
            <div style="text-align: center; padding: 3rem;">
                <span class="spinner" style="display: inline-block; width: 32px; height: 32px; border-width: 4px; border-top-color: var(--accent-primary)"></span>
                <p style="margin-top: 1rem; color: var(--text-secondary)">Loading release notes...</p>
            </div>
        </div>
    </main>

    <!-- Modal for Tweeting -->
    <div class="modal-overlay" id="tweetModal">
        <div class="modal">
            <div class="modal-header">
                <h3 class="modal-title">Share on Twitter / X</h3>
                <button class="close-btn" onclick="closeTweetModal()">&times;</button>
            </div>
            <textarea class="tweet-textarea" id="tweetText" maxlength="280"></textarea>
            <div class="tweet-stats">
                <span>Select updates to share or edit text directly</span>
                <span id="charCount" class="char-counter">280 characters remaining</span>
            </div>
            <div class="modal-footer">
                <button class="btn" onclick="closeTweetModal()">Cancel</button>
                <button class="btn btn-tweet" id="sendTweetBtn">
                    <svg style="width: 16px; height: 16px; fill: currentColor; vertical-align: middle; margin-right: 0.25rem;" viewBox="0 0 24 24">
                        <path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z"></path>
                    </svg>
                    Tweet Now
                </button>
            </div>
        </div>
    </div>

    <script>
        let currentUpdates = [];

        async function fetchUpdates() {
            const refreshBtn = document.getElementById('refreshBtn');
            const spinner = document.getElementById('spinner');
            const btnText = document.getElementById('btnText');
            
            refreshBtn.classList.add('loading');
            spinner.style.display = 'inline-block';
            btnText.style.display = 'none';

            try {
                const response = await fetch('/api/releases');
                const data = await response.json();
                if (data.status === 'success') {
                    currentUpdates = data.data;
                    renderUpdates(currentUpdates);
                } else {
                    renderError(data.message || 'Failed to fetch release notes.');
                }
            } catch (error) {
                renderError('Connection error while fetching release notes.');
            } finally {
                refreshBtn.classList.remove('loading');
                spinner.style.display = 'none';
                btnText.style.display = 'inline-block';
            }
        }

        function renderUpdates(updates) {
            const container = document.getElementById('updatesContainer');
            if (updates.length === 0) {
                container.innerHTML = `
                    <div class="empty-state">
                        <h3>No release notes found</h3>
                        <p>Try refining your search filter.</p>
                    </div>
                `;
                return;
            }

            container.innerHTML = updates.map((update, index) => {
                const badgeClass = getBadgeClass(update.type);
                return `
                    <article class="card" data-index="${index}">
                        <div class="card-header">
                            <h2 class="card-title">${update.title || 'BigQuery Update'}</h2>
                            <span class="card-date">${update.published}</span>
                        </div>
                        <div class="card-body">
                            ${update.description}
                        </div>
                        <div class="card-footer">
                            <span class="type-badge ${badgeClass}">${update.type}</span>
                            <button class="btn btn-tweet" onclick="openTweetModal(${index})">
                                <svg style="width: 14px; height: 14px; fill: currentColor; vertical-align: middle; margin-right: 0.25rem;" viewBox="0 0 24 24">
                                    <path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z"></path>
                                </svg>
                                Share
                            </button>
                        </div>
                    </article>
                `;
            }).join('');
        }

        function renderError(message) {
            const container = document.getElementById('updatesContainer');
            container.innerHTML = `
                <div class="empty-state" style="border-color: #ef4444;">
                    <h3 style="color: #ef4444;">Error</h3>
                    <p>${message}</p>
                    <button class="btn" style="margin-top: 1rem;" onclick="fetchUpdates()">Try Again</button>
                </div>
            `;
        }

        function getBadgeClass(type) {
            switch(type.toLowerCase()) {
                case 'feature': return 'badge-feature';
                case 'change': return 'badge-change';
                case 'deprecation': return 'badge-deprecation';
                default: return 'badge-general';
            }
        }

        // Search feature
        document.getElementById('searchInput').addEventListener('input', function(e) {
            const term = e.target.value.toLowerCase();
            const filtered = currentUpdates.filter(update => {
                const titleMatch = (update.title || '').toLowerCase().includes(term);
                const descMatch = (update.description || '').toLowerCase().includes(term);
                const typeMatch = (update.type || '').toLowerCase().includes(term);
                const dateMatch = (update.published || '').toLowerCase().includes(term);
                return titleMatch || descMatch || typeMatch || dateMatch;
            });
            renderUpdates(filtered);
        });

        // Twitter sharing
        const tweetModal = document.getElementById('tweetModal');
        const tweetText = document.getElementById('tweetText');
        const charCount = document.getElementById('charCount');

        function openTweetModal(index) {
            const update = currentUpdates[index];
            if (!update) return;

            // Remove HTML tags to get clean text for the tweet
            const tempDiv = document.createElement('div');
            tempDiv.innerHTML = update.description;
            let plainText = tempDiv.textContent || tempDiv.innerText || "";
            
            // Format tweet text nicely
            let tweetString = `BigQuery Update [${update.published}]:\\n`;
            
            // Limit the length of the update description to fit tweet format
            const maxDescLen = 280 - tweetString.length - 25; // leave room for hashtag/link
            if (plainText.length > maxDescLen) {
                plainText = plainText.substring(0, maxDescLen - 3) + "...";
            }
            
            tweetString += plainText + "\\n\\n#GoogleCloud #BigQuery";
            
            tweetText.value = tweetString;
            updateCharCount();
            tweetModal.classList.add('active');
        }

        function closeTweetModal() {
            tweetModal.classList.remove('active');
        }

        function updateCharCount() {
            const remaining = 280 - tweetText.value.length;
            charCount.textContent = `${remaining} characters remaining`;
            if (remaining < 0) {
                charCount.classList.add('danger');
            } else {
                charCount.classList.remove('danger');
            }
        }

        tweetText.addEventListener('input', updateCharCount);

        document.getElementById('sendTweetBtn').addEventListener('click', function() {
            const text = encodeURIComponent(tweetText.value);
            const twitterUrl = `https://twitter.com/intent/tweet?text=${text}`;
            window.open(twitterUrl, '_blank');
            closeTweetModal();
        });

        // Event Listeners
        document.getElementById('refreshBtn').addEventListener('click', fetchUpdates);

        // Initial fetch
        fetchUpdates();
    </script>
</body>
</html>
"""

def extract_type_from_desc(html_content):
    """
    Categorizes the release note based on text indicators.
    """
    text = re.sub('<[^<]+?>', '', html_content).lower()
    if 'deprecated' in text or 'deprecation' in text or 'discontinued' in text:
        return 'deprecation'
    elif 'feature' in text or 'introduced' in text or 'new' in text or 'support for' in text:
        return 'feature'
    elif 'change' in text or 'changed' in text or 'updated' in text or 'improved' in text:
        return 'change'
    return 'general'

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/releases')
def get_releases():
    try:
        # Use urllib with a user-agent to avoid potential bot blocks
        req = urllib.request.Request(
            FEED_URL, 
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        )
        with urllib.request.urlopen(req, timeout=15) as response:
            xml_data = response.read()
            
        feed = feedparser.parse(xml_data)
        
        releases = []
        for entry in feed.entries:
            desc = entry.get('summary', entry.get('description', ''))
            update_type = extract_type_from_desc(desc)
            
            releases.append({
                'id': entry.get('id', ''),
                'title': entry.get('title', 'BigQuery Update'),
                'published': entry.get('updated', entry.get('published', '')),
                'description': desc,
                'link': entry.get('link', ''),
                'type': update_type
            })
            
        return jsonify({
            'status': 'success',
            'data': releases
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)

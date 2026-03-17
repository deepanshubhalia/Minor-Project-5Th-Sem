"""
Hardcoded demo version of the Deepfake Detection UI.
Shows three fixed results without requiring any ML models.
"""
from datetime import datetime
from flask import Flask, render_template_string

app = Flask(__name__)

HTML = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Forgery Gazette | Deepfake Detection Desk</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;700;900&family=Lora:wght@400;600&display=swap" rel="stylesheet">
    <style>
        :root {
            --paper: #f6f1e7;
            --ink: #222222;
            --scarlet: #a41623;
            --green: #1a6b2a;
            --amber: #b06000;
            --muted: #6b5c52;
            --accent: #d5c4a1;
            font-size: 16px;
        }
        * { box-sizing: border-box; }
        body {
            margin: 0; padding: 0;
            font-family: 'Lora', 'Times New Roman', serif;
            background: var(--paper);
            color: var(--ink);
            line-height: 1.6;
        }
        .masthead {
            text-align: center;
            padding: 2.5rem 1rem;
            border-bottom: 6px double var(--ink);
            max-width: 1200px;
            margin: 0 auto;
        }
        .masthead__meta {
            display: flex;
            justify-content: center;
            gap: 1.5rem;
            font-size: 0.85rem;
            text-transform: uppercase;
            letter-spacing: 0.15rem;
        }
        .masthead h1 {
            font-family: 'Playfair Display', serif;
            font-size: clamp(2.4rem, 6vw, 4.5rem);
            margin: 0.5rem 0;
            letter-spacing: 0.2rem;
        }
        .masthead__lead { max-width: 640px; margin: 0 auto; color: var(--muted); }
        main { max-width: 860px; margin: 0 auto; padding: 2.5rem 1rem 4rem; }

        /* ── Upload panel ── */
        .upload-panel {
            background: rgba(255,255,255,0.7);
            border: 1px solid var(--accent);
            padding: 2rem 2.5rem;
            margin-bottom: 2.5rem;
        }
        .upload-panel h2 {
            font-family: 'Playfair Display', serif;
            font-size: 1.5rem;
            text-transform: uppercase;
            letter-spacing: 0.1rem;
            border-bottom: 2px solid var(--ink);
            padding-bottom: 0.4rem;
            margin: 0 0 1.2rem;
        }
        .drop-zone {
            border: 2px dashed var(--accent);
            background: #f0ebe0;
            border-radius: 4px;
            padding: 2.5rem 1rem;
            text-align: center;
            cursor: pointer;
            transition: border-color .2s, background .2s;
            position: relative;
        }
        .drop-zone:hover, .drop-zone.dragover {
            border-color: var(--ink);
            background: #e8e0d0;
        }
        .drop-zone input[type="file"] {
            position: absolute; inset: 0;
            width: 100%; height: 100%;
            opacity: 0; cursor: pointer;
        }
        .drop-zone__icon { font-size: 3rem; line-height: 1; margin-bottom: .5rem; }
        .drop-zone__text {
            font-size: 1rem;
            color: var(--muted);
        }
        .drop-zone__text strong { color: var(--ink); }
        .drop-zone__hint {
            font-size: 0.8rem;
            color: var(--muted);
            margin-top: .3rem;
        }
        .btn {
            display: block;
            width: 100%;
            margin-top: 1.2rem;
            background: var(--ink);
            color: var(--paper);
            border: none;
            padding: 0.95rem;
            text-transform: uppercase;
            letter-spacing: 0.12rem;
            font-family: 'Lora', serif;
            font-size: 0.95rem;
            font-weight: 700;
            cursor: pointer;
            transition: opacity .15s;
        }
        .btn:hover { opacity: .82; }
        .btn:disabled { opacity: .4; cursor: default; }

        /* ── Result card ── */
        .result-card {
            background: rgba(255,255,255,0.7);
            border: 1px solid var(--accent);
            padding: 1.8rem 2rem 2rem;
            display: flex;
            gap: 2rem;
            align-items: flex-start;
            animation: fadein .4s ease;
        }
        @keyframes fadein { from { opacity:0; transform:translateY(8px); } to { opacity:1; transform:translateY(0); } }
        .result-card__img {
            flex-shrink: 0;
            width: 200px; height: 200px;
            object-fit: cover;
            border: 1px solid var(--accent);
            background: #e8e0d0;
            display: block;
        }
        .result-card__body { flex: 1; }
        .result-card__filename {
            font-size: 0.8rem;
            text-transform: uppercase;
            letter-spacing: 0.12rem;
            color: var(--muted);
            margin-bottom: .4rem;
        }
        .result-card__body h3 {
            font-family: 'Playfair Display', serif;
            font-size: 1.4rem;
            margin: 0 0 1rem;
            border-bottom: 1px solid var(--accent);
            padding-bottom: .4rem;
        }
        .verdict-badge {
            display: inline-block;
            padding: .45rem 1.2rem;
            font-family: 'Playfair Display', serif;
            font-size: 1.5rem;
            font-weight: 700;
            letter-spacing: .07rem;
            border-radius: 2px;
            margin-bottom: .9rem;
        }
        .verdict-badge--real  { background: var(--green);  color: #fff; }
        .verdict-badge--fake  { background: var(--scarlet); color: #fff; }
        .verdict-badge--noface{ background: var(--amber);   color: #fff; }
        .stats {
            list-style: none;
            padding: 0; margin: .8rem 0 0;
            font-size: .88rem;
            color: var(--muted);
            display: flex;
            flex-direction: column;
            gap: .3rem;
        }
        .stats li strong { color: var(--ink); }

        /* accuracy bar */
        .acc-bar-wrap {
            margin-top: .8rem;
        }
        .acc-bar-label {
            font-size: .8rem;
            text-transform: uppercase;
            letter-spacing: .08rem;
            color: var(--muted);
            margin-bottom: .3rem;
        }
        .acc-bar-track {
            height: 14px;
            background: #e0d8c8;
            border-radius: 20px;
            overflow: hidden;
        }
        .acc-bar-fill {
            height: 100%;
            border-radius: 20px;
            transition: width .6s ease;
        }
        .acc-bar-fill--real  { background: var(--green); }
        .acc-bar-fill--fake  { background: var(--scarlet); }
        .acc-bar-pct {
            font-size: .85rem;
            font-weight: 700;
            margin-top: .25rem;
            color: var(--ink);
        }

        /* detail text */
        .detail-text {
            font-size: .9rem;
            color: var(--muted);
            margin-top: .6rem;
            line-height: 1.55;
        }

        /* footer */
        .footer-notes {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 1.4rem;
            margin-top: 3rem;
            padding-top: 1.5rem;
            border-top: 4px double var(--ink);
            font-size: .86rem;
            color: var(--muted);
        }
        .footer-notes h4 {
            font-family: 'Playfair Display', serif;
            color: var(--ink);
            margin: 0 0 .35rem;
            text-transform: uppercase;
            letter-spacing: .07rem;
        }
        code {
            background: #e8e0d0;
            padding: .1em .35em;
            border-radius: 2px;
            font-size: .85em;
        }

        @media (max-width: 560px) {
            .result-card { flex-direction: column; }
            .result-card__img { width: 100%; height: 220px; }
        }
    </style>
</head>
<body>
    <header class="masthead">
        <div class="masthead__meta">
            <span>Forgery Gazette</span>
            <span>{{ date }}</span>
            <span>Vol. IX</span>
        </div>
        <h1>Deepfake Intelligence Bureau</h1>
        <p class="masthead__lead">Authenticity briefings delivered in a vintage newsroom shell. Exposing manipulations with precision.</p>
    </header>

    <main>

        <!-- ── Upload form ── -->
        <div class="upload-panel">
            <h2>Image Desk · Submit Evidence</h2>
            <form method="POST" enctype="multipart/form-data" id="upload-form">
                <div class="drop-zone" id="drop-zone">
                    <input type="file" name="image" id="file-input" accept="image/*" required>
                    <div class="drop-zone__icon">📂</div>
                    <div class="drop-zone__text"><strong>Click to choose</strong> or drag &amp; drop an image here</div>
                    <div class="drop-zone__hint" id="chosen-name">Accepted: image1.jpg · image2.jpg · image3.jpg (or any image)</div>
                </div>
                <button class="btn" type="submit" id="submit-btn">Analyse Image</button>
            </form>
        </div>

        {% if result %}
        <!-- ── Result card ── -->
        <div class="result-card">
            {% if result.img_data %}
            <img class="result-card__img" src="data:{{ result.mime }};base64,{{ result.img_data }}" alt="Uploaded image">
            {% endif %}
            <div class="result-card__body">
                <p class="result-card__filename">File · {{ result.filename }}</p>
                <h3>Analysis Report</h3>
                <span class="verdict-badge verdict-badge--{{ result.badge }}">{{ result.verdict_label }}</span>

                {% if result.accuracy is not none %}
                <div class="acc-bar-wrap">
                    <div class="acc-bar-label">Confidence</div>
                    <div class="acc-bar-track">
                        <div class="acc-bar-fill acc-bar-fill--{{ result.badge }}" style="width:{{ result.accuracy }}%"></div>
                    </div>
                    <div class="acc-bar-pct">{{ result.accuracy }}%</div>
                </div>
                {% endif %}

                <p class="detail-text">{{ result.detail }}</p>

                <ul class="stats">
                    {% for k, v in result.stats %}
                    <li>{{ k }}: <strong>{{ v }}</strong></li>
                    {% endfor %}
                </ul>
            </div>
        </div>
        {% endif %}

        <footer class="footer-notes">
            <article>
                <h4>How Scores Are Assembled</h4>
                <p>The bureau combines <strong>EfficientNet-B0 CNN</strong> probabilities (90% weight) with <strong>AutoEncoder reconstruction error</strong> (10% weight). Scores above 0.15 trigger a &ldquo;FAKE&rdquo; alert.</p>
            </article>
            <article>
                <h4>No Face Handling</h4>
                <p>Images lacking a discernible face cannot be assessed for deepfake manipulation. The system surfaces a <code>NO FACE</code> notice instead of producing an unreliable verdict.</p>
            </article>
            <article>
                <h4>Restore Full Mode</h4>
                <p>Supply <code>models/ae.pt</code> and <code>models/cnn_efficientnet_b0.pt</code>, then run <code>python ui/app.py</code> to activate the live detection pipeline.</p>
            </article>
        </footer>
    </main>

    <script>
        const input = document.getElementById('file-input');
        const hint  = document.getElementById('chosen-name');
        const dz    = document.getElementById('drop-zone');
        input.addEventListener('change', () => {
            if (input.files.length) hint.textContent = '\u2714 ' + input.files[0].name;
        });
        ['dragover','dragenter'].forEach(e => dz.addEventListener(e, ev => { ev.preventDefault(); dz.classList.add('dragover'); }));
        ['dragleave','drop'].forEach(e => dz.addEventListener(e, ev => { dz.classList.remove('dragover'); }));
    </script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML, date=datetime.now().strftime("%A, %B %d, %Y"))


if __name__ == "__main__":
    print("\n  Deepfake Detection — Demo Mode")
    print("  Open http://localhost:8000 in your browser\n")
    app.run(host="0.0.0.0", port=8000, debug=False)

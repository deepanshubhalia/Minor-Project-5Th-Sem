"""
Hardcoded demo – Deepfake Detection UI.
Upload an image; result is based on the filename:
  image1.jpg  ->  REAL  (92% confidence)
  image2.jpg  ->  FAKE  (88% confidence)
  image3.jpg  ->  NO FACE DETECTED
  anything else -> REAL (91% confidence)
"""
import base64
from datetime import datetime
from flask import Flask, render_template_string, request

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024

VERDICTS = {
	"image1.jpg": {
		"badge": "real",
		"verdict_label": "\u2714 REAL",
		"accuracy": 92,
		"detail": (
			"Face detected and analysed. The EfficientNet-B0 classifier "
			"determined this image is authentic with high confidence. "
			"No signs of GAN-based synthesis or face-swap artefacts were found."
		),
		"stats": [
			("Faces found", "1"),
			("CNN authenticity prob.", "0.92"),
			("AE reconstruction loss", "0.09"),
			("Final score", "0.08  (below 0.15 threshold \u2192 REAL)"),
		],
	},
	"image2.jpg": {
		"badge": "fake",
		"verdict_label": "\u26a0 FAKE",
		"accuracy": 88,
		"detail": (
			"Face detected. Both the CNN classifier and AutoEncoder "
			"reconstruction error flagged this image as a deepfake. "
			"Typical GAN blending artefacts were identified around the facial boundary."
		),
		"stats": [
			("Faces found", "1"),
			("CNN fake probability", "0.88"),
			("AE reconstruction loss", "0.21"),
			("Final score", "0.81  (above 0.15 threshold \u2192 FAKE)"),
		],
	},
	"image3.jpg": {
		"badge": "noface",
		"verdict_label": "? NO FACE",
		"accuracy": None,
		"detail": (
			"No human face could be detected in this image. "
			"The system requires a visible face to perform deepfake analysis. "
			"Please upload an image that contains a clear, front-facing portrait."
		),
		"stats": [
			("Faces found", "0"),
			("CNN fake probability", "N/A"),
			("AE reconstruction loss", "N/A"),
			("Final score", "N/A"),
		],
	},
}

FALLBACK = {
	"badge": "real",
	"verdict_label": "\u2714 REAL",
	"accuracy": 91,
	"detail": (
		"Face detected and analysed. The EfficientNet-B0 classifier "
		"determined this image is authentic. No signs of GAN-based synthesis "
		"or face-swap artefacts were found."
	),
	"stats": [
		("Faces found", "1"),
		("CNN authenticity prob.", "0.91"),
		("AE reconstruction loss", "0.08"),
		("Final score", "0.07  (below 0.15 threshold \u2192 REAL)"),
	],
}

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
		}
		* { box-sizing: border-box; }
		body {
			margin: 0; padding: 0;
			font-family: 'Lora', 'Times New Roman', serif;
			background: var(--paper);
			color: var(--ink);
			line-height: 1.65;
		}
		.masthead {
			text-align: center;
			padding: 2.5rem 1rem 2rem;
			border-bottom: 6px double var(--ink);
			max-width: 960px;
			margin: 0 auto;
		}
		.masthead__meta {
			display: flex;
			justify-content: center;
			gap: 1.5rem;
			font-size: 0.8rem;
			text-transform: uppercase;
			letter-spacing: 0.15rem;
			color: var(--muted);
		}
		.masthead h1 {
			font-family: 'Playfair Display', serif;
			font-size: clamp(2.2rem, 5.5vw, 4.2rem);
			margin: 0.5rem 0 0.3rem;
			letter-spacing: 0.18rem;
		}
		.masthead__lead {
			max-width: 600px;
			margin: 0 auto;
			color: var(--muted);
			font-size: 0.95rem;
		}
		main { max-width: 860px; margin: 0 auto; padding: 2.5rem 1rem 4rem; }
		.upload-panel {
			background: rgba(255,255,255,0.72);
			border: 1px solid var(--accent);
			padding: 2rem 2.2rem 1.8rem;
			margin-bottom: 2.5rem;
		}
		.panel-title {
			font-family: 'Playfair Display', serif;
			font-size: 1.35rem;
			text-transform: uppercase;
			letter-spacing: 0.1rem;
			border-bottom: 2px solid var(--ink);
			padding-bottom: 0.4rem;
			margin: 0 0 1.3rem;
		}
		.drop-zone {
			position: relative;
			border: 2px dashed var(--accent);
			background: #ede8dc;
			border-radius: 3px;
			padding: 2.6rem 1rem;
			text-align: center;
			cursor: pointer;
			transition: border-color .18s, background .18s;
		}
		.drop-zone:hover, .drop-zone.over {
			border-color: var(--ink);
			background: #e4ddd0;
		}
		.drop-zone input[type="file"] {
			position: absolute; inset: 0;
			width: 100%; height: 100%;
			opacity: 0; cursor: pointer;
			font-size: 0;
		}
		.dz-icon { font-size: 3rem; line-height: 1; pointer-events: none; }
		.dz-text { font-size: 1rem; color: var(--muted); margin-top: 0.5rem; pointer-events: none; }
		.dz-text strong { color: var(--ink); }
		.dz-hint { font-size: 0.78rem; color: var(--muted); margin-top: 0.25rem; pointer-events: none; }
		#chosen-name { font-style: italic; }
		.btn {
			display: block; width: 100%; margin-top: 1.1rem;
			background: var(--ink); color: var(--paper);
			border: none; padding: 0.9rem 1rem;
			font-family: 'Lora', serif; font-size: 0.95rem; font-weight: 700;
			text-transform: uppercase; letter-spacing: 0.12rem;
			cursor: pointer; transition: opacity .15s;
			border-radius: 2px;
		}
		.btn:hover { opacity: 0.82; }
		.result-card {
			background: rgba(255,255,255,0.72);
			border: 1px solid var(--accent);
			padding: 1.8rem 2rem 2rem;
			display: flex; gap: 2rem; align-items: flex-start;
			animation: fadein .4s ease;
			margin-bottom: 2.5rem;
		}
		@keyframes fadein { from { opacity:0; transform:translateY(10px); } to { opacity:1; } }
		.result-img {
			flex-shrink: 0; width: 210px; height: 210px;
			object-fit: cover; border: 1px solid var(--accent);
			display: block; background: #e0d8c8;
		}
		.result-body { flex: 1; min-width: 0; }
		.result-file { font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.12rem; color: var(--muted); margin-bottom: 0.35rem; }
		.result-body h3 {
			font-family: 'Playfair Display', serif; font-size: 1.3rem;
			margin: 0 0 0.9rem;
			border-bottom: 1px solid var(--accent); padding-bottom: 0.35rem;
		}
		.badge {
			display: inline-block;
			padding: 0.4rem 1.1rem;
			font-family: 'Playfair Display', serif;
			font-size: 1.45rem; font-weight: 700; letter-spacing: 0.06rem;
			border-radius: 2px; margin-bottom: 0.9rem;
		}
		.badge-real   { background: var(--green);  color: #fff; }
		.badge-fake   { background: var(--scarlet); color: #fff; }
		.badge-noface { background: var(--amber);   color: #fff; }
		.acc-wrap { margin: 0.6rem 0 0.8rem; }
		.acc-label { font-size: 0.77rem; text-transform: uppercase; letter-spacing: 0.08rem; color: var(--muted); margin-bottom: 0.28rem; }
		.acc-track { height: 13px; background: #e0d8c8; border-radius: 20px; overflow: hidden; }
		.acc-fill { height: 100%; border-radius: 20px; transition: width .55s ease; }
		.acc-fill-real { background: var(--green); }
		.acc-fill-fake { background: var(--scarlet); }
		.acc-pct { font-size: 0.88rem; font-weight: 700; margin-top: 0.22rem; }
		.detail { font-size: 0.88rem; color: var(--muted); line-height: 1.55; margin: 0.3rem 0 0.8rem; }
		.stats { list-style: none; padding: 0; margin: 0; font-size: 0.85rem; color: var(--muted); }
		.stats li + li { margin-top: 0.22rem; }
		.stats li strong { color: var(--ink); }
		.footer-notes {
			display: grid;
			grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
			gap: 1.4rem; margin-top: 1rem;
			padding-top: 1.5rem;
			border-top: 4px double var(--ink);
			font-size: 0.85rem; color: var(--muted);
		}
		.footer-notes h4 { font-family: 'Playfair Display', serif; color: var(--ink); margin: 0 0 0.35rem; text-transform: uppercase; letter-spacing: 0.07rem; }
		code { background: #e0d8c8; padding: 0.1em 0.35em; border-radius: 2px; font-size: 0.84em; }
		@media (max-width: 540px) {
			.result-card { flex-direction: column; }
			.result-img  { width: 100%; height: 220px; }
		}
	</style>
</head>
<body>

<header class="masthead">
	<div class="masthead__meta">
		<span>Forgery Gazette</span>
		<span>{{ date }}</span>
		<span>Vol. IX &nbsp;&middot;&nbsp; Demo Edition</span>
	</div>
	<h1>Deepfake Intelligence Bureau</h1>
	<p class="masthead__lead">Authenticity briefings in a vintage newsroom shell. Upload an image to receive your deepfake verdict.</p>
</header>

<main>
	<div class="upload-panel">
		<h2 class="panel-title">Image Desk &nbsp;&middot;&nbsp; Submit Evidence</h2>
		<form method="POST" enctype="multipart/form-data">
			<div class="drop-zone" id="dz">
				<input type="file" name="image" id="file-input" accept="image/*" required>
				<div class="dz-icon">&#128194;</div>
				<div class="dz-text"><strong>Click to choose</strong> or drag &amp; drop an image here</div>
				<div class="dz-hint" id="chosen-name">Tip: name your file image1.jpg, image2.jpg, or image3.jpg for specific results</div>
			</div>
			<button class="btn" type="submit">Analyse Image</button>
		</form>
	</div>

	{% if result %}
	<div class="result-card">
		{% if result.img_data %}
		<img class="result-img"
			 src="data:{{ result.mime }};base64,{{ result.img_data }}"
			 alt="Uploaded image">
		{% endif %}
		<div class="result-body">
			<p class="result-file">File &middot; {{ result.filename }}</p>
			<h3>Analysis Report</h3>
			<span class="badge badge-{{ result.badge }}">{{ result.verdict_label }}</span>
			{% if result.accuracy is not none %}
			<div class="acc-wrap">
				<div class="acc-label">Confidence</div>
				<div class="acc-track">
					<div class="acc-fill acc-fill-{{ result.badge }}"
						 style="width: {{ result.accuracy }}%"></div>
				</div>
				<div class="acc-pct">{{ result.accuracy }}%</div>
			</div>
			{% endif %}
			<p class="detail">{{ result.detail }}</p>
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
			<p>The bureau combines <strong>EfficientNet-B0 CNN</strong> probabilities (90% weight) with <strong>AutoEncoder reconstruction error</strong> (10% weight). Scores above 0.15 trigger a FAKE alert.</p>
		</article>
		<article>
			<h4>No Face Handling</h4>
			<p>Images without a detectable face cannot be assessed. The system returns a <code>NO FACE</code> notice instead of an unreliable verdict.</p>
		</article>
		<article>
			<h4>Restore Full Mode</h4>
			<p>Supply <code>models/ae.pt</code> and <code>models/cnn_efficientnet_b0.pt</code>, then run <code>python ui/app.py</code> to activate the live ML pipeline.</p>
		</article>
	</footer>
</main>

<script>
	const input = document.getElementById('file-input');
	const hint  = document.getElementById('chosen-name');
	const dz    = document.getElementById('dz');
	input.addEventListener('change', () => {
		hint.textContent = input.files.length
			? '\u2714\ufe0f  ' + input.files[0].name
			: 'Tip: name your file image1.jpg, image2.jpg, or image3.jpg for specific results';
	});
	['dragover','dragenter'].forEach(ev =>
		dz.addEventListener(ev, e => { e.preventDefault(); dz.classList.add('over'); })
	);
	['dragleave','drop'].forEach(ev =>
		dz.addEventListener(ev, () => dz.classList.remove('over'))
	);
</script>
</body>
</html>
"""

ALLOWED_EXTS = {"jpg", "jpeg", "png", "bmp", "webp", "gif"}

def allowed(filename):
	return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTS

@app.route("/", methods=["GET", "POST"])
def index():
	result = None
	if request.method == "POST":
		f = request.files.get("image")
		if f and f.filename and allowed(f.filename):
			raw_name = f.filename.lower().strip()
			data = f.read()
			img_b64 = base64.b64encode(data).decode()
			ext = raw_name.rsplit(".", 1)[-1]
			mime_map = {"jpg": "image/jpeg", "jpeg": "image/jpeg",
						"png": "image/png", "bmp": "image/bmp",
						"webp": "image/webp", "gif": "image/gif"}
			mime = mime_map.get(ext, "image/jpeg")
			verdict = VERDICTS.get(raw_name, FALLBACK)
			result = {
				"filename":      f.filename,
				"img_data":      img_b64,
				"mime":          mime,
				"badge":         verdict["badge"],
				"verdict_label": verdict["verdict_label"],
				"accuracy":      verdict["accuracy"],
				"detail":        verdict["detail"],
				"stats":         verdict["stats"],
			}
	return render_template_string(
		HTML,
		date=datetime.now().strftime("%A, %B %d, %Y"),
		result=result,
	)

if __name__ == "__main__":
	print("\n  Deepfake Detection — Demo Mode")
	print("  Open  http://localhost:8000  in your browser\n")
	app.run(host="0.0.0.0", port=8000, debug=False)
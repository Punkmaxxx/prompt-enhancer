"""
Web interface for Prompt Enhancer — a local web UI to enhance prompts.
"""

from pathlib import Path

from . import enhancer
from .templates import DOMAIN_PATTERNS

HERE = Path(__file__).parent
TEMPLATES_DIR = HERE / ".." / "templates"
STATIC_DIR = HERE / ".." / "static"

HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Prompt Enhancer</title>
<style>
  :root {
    --bg: #0d1117;
    --surface: #161b22;
    --border: #30363d;
    --text: #e6edf3;
    --muted: #8b949e;
    --accent: #58a6ff;
    --accent-hover: #79c0ff;
    --green: #3fb950;
    --orange: #d29922;
    --font: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif;
    --mono: 'SF Mono', 'Cascadia Code', 'Fira Code', 'Consolas', monospace;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    background: var(--bg);
    color: var(--text);
    font-family: var(--font);
    min-height: 100vh;
    display: flex;
    flex-direction: column;
  }
  .container { max-width: 900px; margin: 0 auto; padding: 2rem 1.5rem; width: 100%; }
  header { text-align: center; margin-bottom: 2rem; }
  header h1 { font-size: 2rem; font-weight: 700; letter-spacing: -0.02em; }
  header h1 span { color: var(--accent); }
  header p { color: var(--muted); margin-top: 0.4rem; font-size: 0.95rem; }
  .badge {
    display: inline-block;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 999px;
    padding: 0.15rem 0.75rem;
    font-size: 0.75rem;
    color: var(--muted);
    margin-top: 0.5rem;
  }
  .card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 1.5rem;
    margin-bottom: 1rem;
  }
  textarea {
    width: 100%;
    min-height: 120px;
    padding: 0.75rem;
    background: var(--bg);
    border: 1px solid var(--border);
    border-radius: 6px;
    color: var(--text);
    font-family: var(--mono);
    font-size: 0.9rem;
    resize: vertical;
    transition: border-color 0.15s;
  }
  textarea:focus { outline: none; border-color: var(--accent); }
  textarea::placeholder { color: var(--muted); }
  .options { display: flex; gap: 1rem; align-items: center; flex-wrap: wrap; margin: 1rem 0; }
  .options label { display: flex; align-items: center; gap: 0.4rem; font-size: 0.85rem; color: var(--muted); cursor: pointer; }
  .options input[type="checkbox"] { accent-color: var(--accent); }
  button {
    background: var(--accent);
    color: #fff;
    border: none;
    border-radius: 6px;
    padding: 0.6rem 1.5rem;
    font-size: 0.9rem;
    font-weight: 600;
    cursor: pointer;
    transition: background 0.15s, transform 0.1s;
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
  }
  button:hover { background: var(--accent-hover); }
  button:active { transform: scale(0.98); }
  button:disabled { opacity: 0.5; cursor: not-allowed; }
  .btn-secondary {
    background: var(--surface);
    color: var(--text);
    border: 1px solid var(--border);
  }
  .btn-secondary:hover { background: var(--border); }
  .result { display: none; margin-top: 1rem; }
  .result.visible { display: block; }
  .result-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.75rem;
    flex-wrap: wrap;
    gap: 0.5rem;
  }
  .result-meta { display: flex; gap: 1rem; font-size: 0.8rem; color: var(--muted); flex-wrap: wrap; }
  .result-meta span { display: flex; align-items: center; gap: 0.3rem; }
  .result-meta .dot { display: inline-block; width: 8px; height: 8px; border-radius: 50%; }
  .dot.template { background: var(--orange); }
  .dot.llm { background: var(--green); }
  .output {
    background: var(--bg);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 1rem;
    font-family: var(--mono);
    font-size: 0.82rem;
    line-height: 1.6;
    white-space: pre-wrap;
    word-wrap: break-word;
    max-height: 600px;
    overflow-y: auto;
  }
  .actions { display: flex; gap: 0.5rem; margin-top: 0.75rem; }
  .loading { display: none; align-items: center; gap: 0.5rem; color: var(--muted); font-size: 0.85rem; margin-top: 0.5rem; }
  .loading.visible { display: flex; }
  .spinner { width: 16px; height: 16px; border: 2px solid var(--border); border-top-color: var(--accent); border-radius: 50%; animation: spin 0.6s linear infinite; }
  @keyframes spin { to { transform: rotate(360deg); } }
  .toast { position: fixed; bottom: 1.5rem; right: 1.5rem; background: var(--surface); border: 1px solid var(--border); border-radius: 8px; padding: 0.75rem 1rem; font-size: 0.85rem; display: none; z-index: 100; }
  .toast.visible { display: block; }
  .domain-tag {
    display: inline-block;
    background: rgba(88, 166, 255, 0.1);
    color: var(--accent);
    border: 1px solid rgba(88, 166, 255, 0.2);
    border-radius: 4px;
    padding: 0.05rem 0.5rem;
    font-size: 0.75rem;
    text-transform: capitalize;
  }
  footer { text-align: center; color: var(--muted); font-size: 0.8rem; margin-top: 2rem; padding: 1rem; border-top: 1px solid var(--border); }
</style>
</head>
<body>
<div class="container">
  <header>
    <h1>🤠 <span>Prompt</span> Enhancer</h1>
    <p>Turn lazy prompts into robust, structured LLM prompts</p>
    <span class="badge">⚡ Powered by LM Studio · 🧩 Template fallback</span>
  </header>

  <div class="card">
    <textarea id="input" placeholder="e.g. write a business plan for a coffee shop near a university campus..." spellcheck="false"></textarea>
    <div class="options">
      <label><input type="checkbox" id="useLLM" checked> Use LLM (falls back to template)</label>
    </div>
    <button id="enhanceBtn">✨ Enhance Prompt</button>
    <div class="loading" id="loading"><div class="spinner"></div> Enhancing with <span id="loadingMethod">LLM</span>...</div>
  </div>

  <div class="result card" id="resultCard">
    <div class="result-header">
      <div class="result-meta">
        <span id="methodBadge"><span class="dot llm"></span> Method: LLM</span>
        <span id="domainBadge"><span class="domain-tag">general</span></span>
      </div>
      <button class="btn-secondary" id="copyBtn" style="padding:0.3rem 0.8rem;font-size:0.8rem;">📋 Copy</button>
    </div>
    <div class="output" id="output"></div>
    <div class="actions">
      <button class="btn-secondary" id="newBtn" style="padding:0.3rem 0.8rem;font-size:0.8rem;">↻ New Prompt</button>
    </div>
  </div>

  <footer>Prompt Enhancer v1.0.0 · Open source · <a href="https://github.com/Punkmaxxx/prompt-enhancer" style="color:var(--accent);">GitHub</a></footer>
</div>

<div class="toast" id="toast"></div>

<script>
  const input = document.getElementById('input');
  const enhanceBtn = document.getElementById('enhanceBtn');
  const useLLMCheckbox = document.getElementById('useLLM');
  const resultCard = document.getElementById('resultCard');
  const output = document.getElementById('output');
  const copyBtn = document.getElementById('copyBtn');
  const newBtn = document.getElementById('newBtn');
  const loading = document.getElementById('loading');
  const loadingMethod = document.getElementById('loadingMethod');
  const methodBadge = document.getElementById('methodBadge');
  const domainBadge = document.getElementById('domainBadge');
  const toast = document.getElementById('toast');

  let toastTimer = null;

  function showToast(msg) {
    toast.textContent = msg;
    toast.classList.add('visible');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toast.classList.remove('visible'), 2500);
  }

  async function enhance() {
    const text = input.value.trim();
    if (!text) { showToast('Please enter a prompt first'); return; }

    enhanceBtn.disabled = true;
    loading.classList.add('visible');
    resultCard.classList.remove('visible');
    loadingMethod.textContent = useLLMCheckbox.checked ? 'LLM' : 'template';

    try {
      const resp = await fetch('/api/enhance', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ prompt: text, use_llm: useLLMCheckbox.checked })
      });
      const data = await resp.json();

      if (!resp.ok) throw new Error(data.detail || 'Enhancement failed');

      output.textContent = data.enhanced_prompt;

      // Update badges
      const methodDot = data.method === 'llm' ? '<span class="dot llm"></span>' : '<span class="dot template"></span>';
      methodBadge.innerHTML = methodDot + ' Method: ' + data.method.charAt(0).toUpperCase() + data.method.slice(1);
      domainBadge.innerHTML = '<span class="domain-tag">' + data.domain + '</span>';

      resultCard.classList.add('visible');
    } catch (err) {
      showToast('Error: ' + err.message);
    } finally {
      enhanceBtn.disabled = false;
      loading.classList.remove('visible');
    }
  }

  enhanceBtn.addEventListener('click', enhance);

  input.addEventListener('keydown', (e) => {
    if (e.ctrlKey && e.key === 'Enter') enhance();
  });

  copyBtn.addEventListener('click', () => {
    navigator.clipboard.writeText(output.textContent).then(
      () => showToast('Copied to clipboard!'),
      () => showToast('Failed to copy')
    );
  });

  newBtn.addEventListener('click', () => {
    input.value = '';
    input.focus();
    resultCard.classList.remove('visible');
  });
</script>
</body>
</html>
"""


def run_web(host: str = "127.0.0.1", port: int = 8080, use_llm: bool = True) -> None:
    """Start the FastAPI web server with the prompt enhancer UI."""
    from fastapi import FastAPI, HTTPException
    from fastapi.responses import HTMLResponse, JSONResponse
    from fastapi.middleware.cors import CORSMiddleware
    import uvicorn

    app = FastAPI(title="Prompt Enhancer", version="1.0.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/", response_class=HTMLResponse)
    async def index():
        return HTML_PAGE

    @app.post("/api/enhance")
    async def api_enhance(data: dict):
        prompt = data.get("prompt", "").strip()
        use_llm_flag = data.get("use_llm", True)

        if not prompt:
            raise HTTPException(status_code=400, detail="Prompt is required")

        try:
            result = enhancer.enhance(prompt, use_llm=use_llm_flag)
            return JSONResponse({
                "enhanced_prompt": result.enhanced_prompt,
                "method": result.method,
                "domain": result.domain,
                "model_used": result.model_used,
            })
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    uvicorn.run(app, host=host, port=port, log_level="info")
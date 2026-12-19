# 🤠 Prompt Enhancer

**Turn lazy prompts into robust, structured LLM prompts.**

Inspired by [Prompt Cowboy](https://www.promptcowboy.ai/) — your simple "write a business plan" becomes a complete prompt with **ROLE, CONTEXT, ASSIGNMENT, TASKS, OUTPUT FORMAT, CONSTRAINTS, EXAMPLE, and EVALUATION CRITERIA**.

![CLI screenshot](https://img.shields.io/badge/CLI-ready-brightgreen) ![Web UI](https://img.shields.io/badge/Web%20UI-ready-blue) ![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue)

## ✨ Features

- **Two enhancement modes**: LLM-powered (via LM Studio) or template-based fallback
- **10 domain templates**: Business, Career, Writing, Coding, Research, Meetings, Education, Lifestyle, Creative, and General
- **Auto-detection**: Identifies the domain from your prompt keywords
- **CLI tool**: Pipe, args, or interactive input
- **Web UI**: Clean, dark-themed interface with copy-to-clipboard
- **No API key required**: Works fully offline with a local LLM
- **Fallback**: Template-based enhancement works without any LLM

## 🚀 Quick Start

```bash
# Install
pip install prompt-enhancer

# Or with web support
pip install 'prompt-enhancer[web]'

# CLI: enhance a prompt
prompt-enhancer enhance "write a business plan for a coffee shop near a university campus"

# Pipe input
echo "explain quantum computing in simple terms" | prompt-enhancer enhance

# Launch web UI
prompt-enhancer serve
```

## 🖥️ Desktop GUI

Launch the beautiful **Flet** desktop app:

```bash
prompt-enhancer-gui
```

Or directly:

```bash
python -m prompt_enhancer.gui
```

![GUI screenshot coming soon]

The GUI features:
- **Two-pane layout** — Input panel on the left, enhanced output on the right
- **Dark theme** — Premium Material 3 dark design matching the web UI
- **Quick example chips** — Click any example to try it instantly
- **LLM / Template toggle** — Switch between AI-powered and template-based enhancement
- **Domain badge** — See which domain was detected (business, coding, writing, etc.)
- **Method badge** — Know whether LLM or template was used
- **One-click copy** — Copy the enhanced prompt to your clipboard
- **Settings dialog** — Configure LM Studio URL, model, and temperature
- **Connection test** — Verify your LLM endpoint from within the app
- **Keyboard shortcuts** — `Ctrl+Enter` to enhance, `Tab` between fields
- **Status bar** — Always know what's happening

## 📋 CLI Usage

```bash
# Basic enhancement (tries LM Studio, falls back to template)
prompt-enhancer "draft a cover letter for a senior developer role"

# Template-only (no LLM call)
prompt-enhancer --no-llm "summarise this meeting transcript"

# Save to file
prompt-enhancer "research the EV market in Europe" -o enhanced_prompt.md

# Quiet mode (plain text output)
prompt-enhancer -q "write a poem about AI"

# Check LLM availability
prompt-enhancer config

# See supported domains
prompt-enhancer --list-domains
```

## 🌐 Web UI

```bash
prompt-enhancer serve
# Opens at http://127.0.0.1:8080
```

Options: `--host 0.0.0.0 --port 3000` to change address.

## 🧩 How It Works

1. **Domain Detection** — Your prompt is scanned for keywords to determine the domain (business, coding, writing, etc.)
2. **Enhancement** — Either an LLM (LM Studio at `127.0.0.1:1234`) crafts a structured prompt, or the template engine builds one from domain-specific rules
3. **Output** — A complete prompt with all sections ready to use with any LLM

### Template Sections

| Section | Purpose |
|---|---|
| **ROLE** | Expert persona the AI should adopt |
| **CONTEXT** | Background information for the task |
| **ASSIGNMENT** | One-sentence task summary |
| **TASKS** | Step-by-step numbered instructions |
| **OUTPUT FORMAT** | Expected response structure |
| **CONSTRAINTS** | Hard rules and boundaries |
| **EXAMPLE** | Illustrative output sample |
| **EVALUATION CRITERIA** | How to judge response quality |

## ⚙️ Configuration

Configure the LLM endpoint by setting environment variables:

```bash
export LM_STUDIO_URL="http://127.0.0.1:1234/v1"
```

Or use LM Studio's built-in API server (no config needed if running on default port).

## 💡 Examples

**Input:**
```
write a business plan for a coffee shop near a university campus
```

**Output:**
```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  ENHANCED PROMPT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

## ROLE
You are a seasoned business strategist and consultant...

## CONTEXT
write a business plan for a coffee shop near a university campus

## ASSIGNMENT
write a business plan for a coffee shop near a university campus

## TASKS
1. Analyse the following request and identify the key objective...
...

## OUTPUT FORMAT
Present the response with clear headings, bullet points...

## CONSTRAINTS
- Do not ask follow-up questions...
...

## EVALUATION CRITERIA
1. Is the response directly relevant to the original request?
...
```

## 🏗️ Development

```bash
git clone https://github.com/Punkmaxxx/prompt-enhancer.git
cd prompt-enhancer
pip install -e ".[web]"
prompt-enhancer --help
```

## 📄 License

MIT
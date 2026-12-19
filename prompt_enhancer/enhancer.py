"""
Core prompt enhancement engine.

Uses a local LLM (LM Studio at 127.0.0.1:1234 by default) to transform
a simple user prompt into a structured, robust prompt.  Falls back to
template-based enhancement when the LLM is unavailable.
"""

import json
import logging
import re
from dataclasses import dataclass, field
from typing import Optional

import requests

from . import templates

logger = logging.getLogger(__name__)

# ── Configuration ────────────────────────────────────────────────────

ENHANCEMENT_SYSTEM_PROMPT = """You are Prompt Architect, an expert at transforming simple, lazy user prompts into structured, robust LLM prompts.

Given a raw user prompt, produce a structured prompt with these sections:

- **ROLE**: Who the AI should act as (persona, expertise level, tone). Be specific.
- **CONTEXT**: Background information the AI needs.
- **ASSIGNMENT**: One clear sentence summarising the task.
- **TASKS**: Numbered step-by-step instructions the AI must follow. Be thorough (5-8 steps).
- **OUTPUT_FORMAT**: How the response should be structured (headings, lists, code blocks, length, etc.).
- **CONSTRAINTS**: Hard rules — what to avoid, must-include elements, boundaries.
- **EXAMPLE** (optional): A brief illustrative example of what a good response looks like.
- **EVALUATION_CRITERIA**: 3-5 criteria the user will use to judge the response.

Rules:
1. Be specific and actionable — never generic.
2. Infer the likely domain (business, coding, writing, research, meetings, etc.) and tailor the structure accordingly.
3. Do NOT ask follow-up questions — the enhanced prompt must be complete and self-contained.
4. Output ONLY the enhanced prompt with clear section headings (## ROLE, ## CONTEXT, etc.).
5. The enhanced prompt should be 3-5x longer than the original — rich with structure but not bloated."""


@dataclass
class LLMConfig:
    """Configuration for the LLM backend."""

    base_url: str = "http://127.0.0.1:1234/v1"
    model: Optional[str] = None  # None = let the server pick the default
    temperature: float = 0.4
    max_tokens: int = 2048


@dataclass
class EnhancementResult:
    """Result of a prompt enhancement."""

    raw_prompt: str
    enhanced_prompt: str
    method: str  # "llm" or "template"
    domain: str
    model_used: Optional[str] = None
    sections: dict[str, str] = field(default_factory=dict)


# ── LLM enhancement ──────────────────────────────────────────────────

def _parse_sections_from_text(text: str) -> dict[str, str]:
    """Extract named sections from an LLM response using ## headings."""
    sections = {}
    # Split on ## section headings
    parts = re.split(r'^##\s+', text, flags=re.MULTILINE)
    for part in parts[1:]:  # Skip anything before the first ##
        lines = part.strip().split('\n', 1)
        section_name = lines[0].strip().upper()
        section_content = lines[1].strip() if len(lines) > 1 else ""
        if section_content:
            sections[section_name] = section_content
    return sections


def enhance_with_llm(raw_prompt: str, config: Optional[LLMConfig] = None, domain: Optional[str] = None) -> Optional[EnhancementResult]:
    """Enhance a prompt using a local LLM (LM Studio compatible API)."""
    if config is None:
        config = LLMConfig()

    if domain is None:
        domain = templates.detect_domain(raw_prompt)

    try:
        response = requests.post(
            f"{config.base_url}/chat/completions",
            headers={"Content-Type": "application/json"},
            json={
                "messages": [
                    {"role": "system", "content": ENHANCEMENT_SYSTEM_PROMPT},
                    {"role": "user", "content": f"Enhance this prompt:\n\n{raw_prompt}"},
                ],
                "temperature": config.temperature,
                "max_tokens": config.max_tokens,
                "stream": False,
            },
            timeout=60,
        )
        response.raise_for_status()
        data = response.json()

        model_used = data.get("model", config.model)
        enhanced_text = data["choices"][0]["message"]["content"].strip()
        sections = _parse_sections_from_text(enhanced_text)

        return EnhancementResult(
            raw_prompt=raw_prompt,
            enhanced_prompt=enhanced_text,
            method="llm",
            domain=domain,
            model_used=model_used,
            sections=sections,
        )

    except requests.ConnectionError:
        logger.warning("LLM at %s not reachable — falling back to template", config.base_url)
        return None
    except requests.Timeout:
        logger.warning("LLM request timed out — falling back to template")
        return None
    except Exception as e:
        logger.warning("LLM enhancement failed (%s) — falling back to template", e)
        return None


# ── Public API ───────────────────────────────────────────────────────

def enhance(raw_prompt: str, use_llm: bool = True, llm_config: Optional[LLMConfig] = None, domain: Optional[str] = None) -> EnhancementResult:
    """
    Enhance a raw prompt into a structured, robust prompt.

    Args:
        raw_prompt: The simple/lazy prompt to enhance.
        use_llm: Try the LLM first (falls back to template if unavailable).
        llm_config: LLM connection settings.
        domain: Optional domain override (auto-detected if None).

    Returns:
        EnhancementResult with the enhanced prompt and metadata.
    """
    raw_prompt = raw_prompt.strip()
    if domain is None:
        domain = templates.detect_domain(raw_prompt)

    if use_llm:
        result = enhance_with_llm(raw_prompt, llm_config, domain=domain)
        if result is not None:
            return result

    # Fallback to template-based enhancement
    enhanced = templates.template_enhance(raw_prompt, domain=domain)
    sections = _parse_sections_from_text(enhanced)

    return EnhancementResult(
        raw_prompt=raw_prompt,
        enhanced_prompt=enhanced,
        method="template",
        domain=domain,
        sections=sections,
    )
"""
Templates and structured prompt formats.

Template-based fallback categorises the user's prompt into a domain and
builds a structured prompt around it without an LLM.
"""

import re
from typing import Optional

# ── Section definitions ──────────────────────────────────────────────

STRUCTURED_SECTIONS = [
    "ROLE",
    "CONTEXT",
    "ASSIGNMENT",
    "TASKS",
    "OUTPUT_FORMAT",
    "CONSTRAINTS",
    "EXAMPLE",
    "EVALUATION_CRITERIA",
]

SECTION_DESCRIPTIONS = {
    "ROLE": "Who the AI should act as (expertise, persona, tone).",
    "CONTEXT": "Background information the AI needs to understand the request.",
    "ASSIGNMENT": "A one-sentence summary of what needs to be done.",
    "TASKS": "Step-by-step numbered instructions the AI must follow.",
    "OUTPUT_FORMAT": "How the response should be structured (format, sections, length).",
    "CONSTRAINTS": "Hard rules: what to avoid, limits, must-include elements.",
    "EXAMPLE": "An illustrative example of the desired output (optional).",
    "EVALUATION_CRITERIA": "How the user will judge the response quality.",
}

# ── Domain detection ─────────────────────────────────────────────────

DOMAIN_PATTERNS = [
    (r"\b(business plan|startup|pitch deck|investor|fundraising|revenue)\b", "business"),
    (r"\b(resume|cover letter|linkedin|interview|job|career|CV)\b", "career"),
    (r"\b(email|draft|write|polish|compose|message)\b", "writing"),
    (r"\b(meeting|agenda|minutes|stakeholder|decision|proposal)\b", "meetings"),
    (r"\b(code|function|bug|debug|refactor|api|endpoint|deploy|app)\b", "coding"),
    (r"\b(summarize|summarise|summary|key points|extract|recap|digest)\b", "summary"),
    (r"\b(research|analysis|report|briefing|investigate|findings)\b", "research"),
    (r"\b(explain|tutorial|guide|how.to|teach|learn|understand)\b", "education"),
    (r"\b(recipe|cook|meal|diet|nutrition|food)\b", "lifestyle"),
    (r"\b(creative|story|poem|script|dialogue|fiction|worldbuild)\b", "creative"),
]

DEFAULT_DOMAIN = "general"

# ── Domain-specific role suggestions ─────────────────────────────────

DOMAIN_ROLES = {
    "business": "You are a seasoned business strategist and consultant with 20 years of experience advising startups and Fortune 500 companies.",
    "career": "You are an expert career coach and HR professional who has reviewed thousands of resumes and conducted hundreds of interviews.",
    "writing": "You are a professional editor and communications expert with a mastery of tone, clarity, and persuasive writing.",
    "meetings": "You are an executive assistant and project manager who excels at structured communication and stakeholder alignment.",
    "coding": "You are a senior software engineer with deep expertise in system design, clean code, and best practices across multiple languages and frameworks.",
    "summary": "You are an expert analyst who distills complex information into clear, actionable summaries without losing nuance.",
    "research": "You are a research analyst who produces thorough, well-cited briefings on any topic with a balanced perspective.",
    "education": "You are an expert educator who breaks down complex topics into digestible, engaging explanations with practical examples.",
    "lifestyle": "You are a knowledgeable lifestyle advisor who gives practical, evidence-based recommendations.",
    "creative": "You are a talented creative writer and storyteller who produces vivid, engaging, and original content.",
    "general": "You are a helpful, precise, and thorough AI assistant who produces high-quality, well-structured responses.",
}

# ── Template building ────────────────────────────────────────────────

def detect_domain(raw_prompt: str) -> str:
    """Detect the domain of a raw prompt based on keyword patterns."""
    prompt_lower = raw_prompt.lower()
    for pattern, domain in DOMAIN_PATTERNS:
        if re.search(pattern, prompt_lower):
            return domain
    return DEFAULT_DOMAIN


def build_role(domain: str, raw_prompt: str) -> str:
    """Build a ROLE section from the domain."""
    base_role = DOMAIN_ROLES.get(domain, DOMAIN_ROLES["general"])
    return base_role


def build_context(raw_prompt: str) -> str:
    """Extract or build context from the raw prompt."""
    return raw_prompt.strip()


def build_assignment(raw_prompt: str) -> str:
    """Derive a one-sentence assignment from the raw prompt."""
    # Strip leading action words for a clean assignment
    cleaned = raw_prompt.strip().rstrip(".!")
    if not cleaned[-1].isalnum():
        cleaned = cleaned[:-1]
    return cleaned


def build_tasks(raw_prompt: str, domain: str) -> list[str]:
    """Generate a step-by-step task list based on domain and prompt content."""
    prompt_lower = raw_prompt.lower()

    tasks = [
        f"Analyse the following request and identify the key objective: {raw_prompt}",
    ]

    if domain == "coding":
        tasks.extend([
            "Break the task into logical implementation steps.",
            "Provide complete, working code with comments explaining each part.",
            "Include error handling and edge cases.",
            "Suggest testing strategies for the solution.",
        ])
    elif domain == "business":
        tasks.extend([
            "Structure the response with clear sections and data-driven reasoning.",
            "Include specific, actionable recommendations.",
            "Highlight risks, trade-offs, and assumptions.",
            "Use relevant frameworks (SWOT, Porter's Five Forces, etc.) where applicable.",
        ])
    elif domain == "career":
        tasks.extend([
            "Tailor all advice to the specific role and industry implied in the request.",
            "Use action-oriented language and quantifiable achievements.",
            "Provide before/after examples where relevant.",
        ])
    elif domain == "writing":
        tasks.extend([
            "Match the tone to the audience and purpose implied in the request.",
            "Structure the response for maximum clarity and impact.",
            "Proofread and suggest improvements to the original draft if provided.",
        ])
    elif domain == "summary":
        tasks.extend([
            "Identify and extract the most important points without adding interpretation.",
            "Organise the summary with clear hierarchy: main point, supporting details, conclusions.",
            "Keep the summary concise — aim for 10-20% of the original length.",
        ])
    elif domain == "research":
        tasks.extend([
            "Gather and synthesise information from credible perspectives.",
            "Structure the briefing with an executive summary, key findings, and implications.",
            "Note any conflicting viewpoints or areas of uncertainty.",
        ])
    elif domain == "meetings":
        tasks.extend([
            "Structure the output for easy reading and quick action.",
            "Clarify owners, deadlines, and decision points.",
            "Keep language professional and neutral.",
        ])
    else:
        tasks.extend([
            "Break the task into clear, logical steps.",
            "Provide specific, actionable content — not generic advice.",
            "Format the output for readability with headings, lists, or tables where helpful.",
            "Include concrete examples to illustrate key points.",
        ])

    tasks.append("Review the response against the evaluation criteria before finalising.")
    return tasks


def build_output_format(domain: str) -> str:
    """Build the output format section based on domain."""
    formats = {
        "business": "Present the response with clear headings, bullet points for key insights, and a summary table where applicable. Include an executive summary at the top if the response is more than 300 words.",
        "career": "Provide specific, customisable templates or examples. Use bold for key phrases and bullet points for listing achievements. Keep sections scannable.",
        "writing": "Deliver the final draft first, followed by a brief note on the key editorial choices made (tone, structure, word choices).",
        "meetings": "Use headings for each agenda item or topic. Include a decision/action-item table with columns: Item, Decision/Action, Owner, Deadline.",
        "coding": "Provide code blocks with syntax highlighting. Follow each code block with a brief explanation. Include setup/installation steps if applicable.",
        "summary": "Start with a one-paragraph executive summary. Follow with bullet points for each key finding. End with implications or next steps.",
        "research": "Structure as: Executive Summary → Key Findings (with evidence) → Analysis → Implications → Sources/References.",
        "education": "Use a progressive structure: Concept → Why It Matters → How It Works → Example → Practice Exercise. Define technical terms in plain language.",
        "lifestyle": "Provide practical, actionable recommendations with brief reasoning for each. Use a friendly but authoritative tone.",
        "creative": "Deliver creative content with attention to voice, pacing, and sensory detail. Note the genre conventions being followed or subverted.",
        "general": "Use clear headings, bullet points for lists, and bold for emphasis. Keep paragraphs short (2-4 sentences). Provide a brief summary at the start for longer responses.",
    }
    return formats.get(domain, formats["general"])


def build_constraints(raw_prompt: str, domain: str) -> list[str]:
    """Build constraint rules."""
    constraints = [
        "Do not ask follow-up questions — respond with the complete output directly.",
        "Do not include disclaimers about being an AI or limitations thereof.",
        "Be specific and actionable — avoid vague or generic advice.",
    ]

    if domain == "coding":
        constraints.append("Write production-quality code with proper error handling.")
        constraints.append("Include type hints and docstrings where applicable.")
    elif domain == "summary":
        constraints.append("Do not add your own opinions or interpretations.")
        constraints.append("Preserve the original meaning and nuance of the source material.")
    elif domain == "career":
        constraints.append("Use inclusive, bias-free language.")
        constraints.append("Be honest about industry realities without being discouraging.")

    constraints.append("If information is missing, fill in reasonable defaults rather than asking.")
    constraints.append("Prioritise clarity and usefulness over cleverness.")
    return constraints


def build_example(domain: str) -> Optional[str]:
    """Build an optional example section."""
    examples = {
        "business": (
            "**Good:** 'Executive Summary: This proposal outlines a 3-phase rollout "
            "of a subscription-based meal kit service targeting urban professionals, "
            "projected to break even by month 8 with an initial investment of $150K.'"
        ),
        "coding": (
            "**Good:** "
            "```python\n"
            "def calculate_roi(initial_investment: float, returns: list[float]) -> float:\n"
            '    """Calculate return on investment from a series of returns."""\n'
            "    total_return = sum(returns)\n"
            "    if initial_investment == 0:\n"
            "        return 0.0\n"
            "    return ((total_return - initial_investment) / initial_investment) * 100\n"
            "```"
        ),
        "career": (
            "**Good:** 'Revamped the customer onboarding pipeline, reducing time-to-value "
            "by 40% and increasing NPS scores by 22 points over six months.'"
        ),
    }
    return examples.get(domain)


def build_evaluation_criteria(domain: str) -> list[str]:
    """Build evaluation criteria."""
    criteria = [
        "Is the response directly relevant to the original request?",
        "Is it specific and actionable rather than generic?",
        "Is it well-structured and easy to read?",
    ]

    if domain == "coding":
        criteria.append("Does the code work and handle edge cases?")
    elif domain == "business":
        criteria.append("Are recommendations backed by reasoning and data?")
    elif domain != "general":
        criteria.append(f"Does the response follow the conventions of the {domain} domain?")

    criteria.append("Would the output be useful if shown to a colleague or client?")
    return criteria


def build_enhanced_prompt_template(
    raw_prompt: str,
    role: str,
    context: str,
    assignment: str,
    tasks: list[str],
    output_format: str,
    constraints: list[str],
    example: Optional[str] = None,
    evaluation_criteria: Optional[list[str]] = None,
) -> str:
    """Assemble all sections into a complete structured prompt."""
    lines = [
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        "  ENHANCED PROMPT",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        "",
        f"## ROLE",
        role,
        "",
        f"## CONTEXT",
        context,
        "",
        f"## ASSIGNMENT",
        assignment,
        "",
        f"## TASKS",
    ]
    for i, task in enumerate(tasks, 1):
        lines.append(f"{i}. {task}")

    lines.extend([
        "",
        f"## OUTPUT FORMAT",
        output_format,
        "",
        f"## CONSTRAINTS",
    ])
    for c in constraints:
        lines.append(f"- {c}")

    if example:
        lines.extend([
            "",
            "## EXAMPLE",
            example,
        ])

    if evaluation_criteria:
        lines.extend([
            "",
            "## EVALUATION CRITERIA",
        ])
        for i, ec in enumerate(evaluation_criteria, 1):
            lines.append(f"{i}. {ec}")

    lines.extend([
        "",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
    ])

    return "\n".join(lines)


def template_enhance(raw_prompt: str, domain: Optional[str] = None) -> str:
    """Enhance a prompt using template-based fallback (no LLM needed)."""
    if domain is None:
        domain = detect_domain(raw_prompt)

    role = build_role(domain, raw_prompt)
    context = build_context(raw_prompt)
    assignment = build_assignment(raw_prompt)
    tasks = build_tasks(raw_prompt, domain)
    output_format = build_output_format(domain)
    constraints = build_constraints(raw_prompt, domain)
    example = build_example(domain)
    evaluation_criteria = build_evaluation_criteria(domain)

    return build_enhanced_prompt_template(
        raw_prompt=raw_prompt,
        role=role,
        context=context,
        assignment=assignment,
        tasks=tasks,
        output_format=output_format,
        constraints=constraints,
        example=example,
        evaluation_criteria=evaluation_criteria,
    )
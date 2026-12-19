"""
Templates and structured prompt formats — advanced template engine.

Multi-pass analysis extracts intent, domain, entities, and tone from
the raw prompt, then assembles a polished, context-aware structured prompt
that rivals LLM-generated output.
"""

import re
from dataclasses import dataclass, field
from typing import Optional

# ═══════════════════════════════════════════════════════════════════════
# Analysis data structures
# ═══════════════════════════════════════════════════════════════════════

@dataclass
class PromptAnalysis:
    """Rich analysis of the raw prompt."""
    raw: str
    domain: str = "general"
    domain_score: float = 0.0
    intents: list[str] = field(default_factory=list)
    topic: str = ""
    audience: Optional[str] = None
    tone: Optional[str] = None
    format_hint: Optional[str] = None
    key_phrases: list[str] = field(default_factory=list)
    is_question: bool = False
    has_draft: bool = False
    word_count: int = 0


# ═══════════════════════════════════════════════════════════════════════
# Intent classification
# ═══════════════════════════════════════════════════════════════════════

INTENT_PATTERNS: list[tuple[re.Pattern, str]] = [
    # Create / generate
    (re.compile(r"\b(write|draft|create|compose|craft|author|develop|make)\b", re.I), "create"),
    (re.compile(r"\b(generate|produce|build|design|formulate|devise)\b", re.I), "create"),
    # Analyze / evaluate
    (re.compile(r"\b(analyze|analyse|evaluate|assess|review|examine|inspect)\b", re.I), "analyze"),
    (re.compile(r"\b(critique|compare|contrast|break.down|diagnose|audit)\b", re.I), "analyze"),
    # Explain / educate
    (re.compile(r"\b(explain|describe|define|clarify|elaborate|break down)\b", re.I), "explain"),
    (re.compile(r"\b(teach|tutor|educate|instruct|demonstrate|illustrate)\b", re.I), "explain"),
    (re.compile(r"\b(tutorial|guide|walkthrough|overview|introduction|primer)\b", re.I), "explain"),
    # Summarize
    (re.compile(r"\b(summarize|summarise|sum up|recap|condense|digest|abstract)\b", re.I), "summarize"),
    (re.compile(r"\b(key points|main points|tl;dr|in short|briefly|extract)\b", re.I), "summarize"),
    # Plan / strategize
    (re.compile(r"\b(plan|strategy|roadmap|blueprint|framework|outline|agenda)\b", re.I), "plan"),
    (re.compile(r"\b(schedule|timeline|milestone|workflow|pipeline|initiative)\b", re.I), "plan"),
    # Persuade / argue
    (re.compile(r"\b(persuade|convince|argue|debate|defend|justify|advocate)\b", re.I), "persuade"),
    (re.compile(r"\b(pitch|proposal|sell|negotiate|influence|rally)\b", re.I), "persuade"),
    # Troubleshoot / fix
    (re.compile(r"\b(fix|debug|troubleshoot|resolve|repair|patch|hotfix)\b", re.I), "troubleshoot"),
    (re.compile(r"\b(error|bug|issue|problem|fail|crash|broken|malfunction)\b", re.I), "troubleshoot"),
    # Compare
    (re.compile(r"\b(compare|vs|versus|alternative|option|trade.off|pros.*cons)\b", re.I), "compare"),
    (re.compile(r"\b(difference|similarit|which (is|should)|better|worse)\b", re.I), "compare"),
    # Brainstorm / ideate
    (re.compile(r"\b(brainstorm|ideate|idea|suggestion|thought|creative|innovative)\b", re.I), "brainstorm"),
    (re.compile(r"\b(come up with|think of|envision|imagine|what if|possibilities)\b", re.I), "brainstorm"),
    # Research / investigate
    (re.compile(r"\b(research|investigate|explore|study|survey|find|discover)\b", re.I), "research"),
    (re.compile(r"\b(background|deep dive|literature|source|evidence|data on)\b", re.I), "research"),
]

INTENT_ORDER = [
    "create", "analyze", "explain", "summarize", "plan",
    "persuade", "troubleshoot", "compare", "brainstorm", "research",
]


# ═══════════════════════════════════════════════════════════════════════
# Domain detection — scored, multi-match
# ═══════════════════════════════════════════════════════════════════════

DOMAIN_PATTERNS: list[tuple[re.Pattern, str, int]] = [
    # Business & finance
    (re.compile(r"\b(business plan|startup|pitch deck|investor|fundraising|revenue|profit)\b", re.I), "business", 3),
    (re.compile(r"\b(market|strategy|competitor|ROI|venture|equity|valuation|IPO)\b", re.I), "business", 2),
    (re.compile(r"\b(budget|forecast|P&L|balance sheet|cash flow|margin|revenue)\b", re.I), "business", 2),
    (re.compile(r"\b(proposal|RFP|SOW|stakeholder|business case|cost.benefit)\b", re.I), "business", 2),
    # Career & professional
    (re.compile(r"\b(resume|CV|cover letter|LinkedIn|interview|job offer|career)\b", re.I), "career", 3),
    (re.compile(r"\b(negotiate.*(salary|offer)|raise|promotion|role|position|hire)\b", re.I), "career", 2),
    (re.compile(r"\b(performance review|exit interview|onboarding|resignation)\b", re.I), "career", 2),
    # Writing & communication
    (re.compile(r"\b(email|draft|memo|letter|correspondence|newsletter|blog)\b", re.I), "writing", 2),
    (re.compile(r"\b(essay|article|press release|white paper|caption|headline)\b", re.I), "writing", 2),
    (re.compile(r"\b(polish|proofread|edit|rewrite|revise|refine|rephrase)\b", re.I), "writing", 2),
    # Meetings & planning
    (re.compile(r"\b(meeting|agenda|minutes|stand.up|retro|sprint|sync)\b", re.I), "meetings", 3),
    (re.compile(r"\b(decision|action.item|deliverable|deadline|owner|follow.up)\b", re.I), "meetings", 2),
    # Coding & technical
    (re.compile(r"\b(function|method|class|API|endpoint|deploy|database|query)\b", re.I), "coding", 2),
    (re.compile(r"\b(debug|refactor|test|unit test|integration|CI/CD|pipeline)\b", re.I), "coding", 2),
    (re.compile(r"\b(python|javascript|rust|golang|typescript|react|docker|kubernetes)\b", re.I), "coding", 2),
    (re.compile(r"\b(algorithm|data structure|optimize|performance|async|thread)\b", re.I), "coding", 2),
    (re.compile(r"\b(commit|PR|merge|branch|git|repository|code review)\b", re.I), "coding", 2),
    # Summary
    (re.compile(r"\b(summarize|summarise|summary|key points|main points|tl;dr)\b", re.I), "summary", 3),
    (re.compile(r"\b(recap|digest|brief|condense|extract|executive summary)\b", re.I), "summary", 2),
    # Research & analysis
    (re.compile(r"\b(research|analysis|briefing|investigate|findings|literature)\b", re.I), "research", 3),
    (re.compile(r"\b(report|study|survey|whitepaper|case study|evidence|source)\b", re.I), "research", 2),
    (re.compile(r"\b(industry|sector|landscape|trend|benchmark|metric|KPI)\b", re.I), "research", 1),
    # Education & explanation
    (re.compile(r"\b(explain|tutorial|guide|how.to|teach|learn|understand|concept)\b", re.I), "education", 3),
    (re.compile(r"\b(beginner|fundamental|introduction|overview|crash course)\b", re.I), "education", 2),
    # Lifestyle
    (re.compile(r"\b(recipe|cook|meal|diet|nutrition|food|ingredient)\b", re.I), "lifestyle", 3),
    (re.compile(r"\b(fitness|workout|exercise|health|wellness|meditation|sleep)\b", re.I), "lifestyle", 2),
    (re.compile(r"\b(travel|itinerary|destination|vacation|packing|hotel)\b", re.I), "lifestyle", 2),
    # Creative
    (re.compile(r"\b(story|poem|script|dialogue|fiction|narrative|character)\b", re.I), "creative", 3),
    (re.compile(r"\b(worldbuild|setting|lore|plot|genre|fantasy|sci.fi)\b", re.I), "creative", 2),
    # Product & design
    (re.compile(r"\b(UX|UI|design|prototype|wireframe|mockup|user flow)\b", re.I), "product_design", 3),
    (re.compile(r"\b(figma|user research|A/B test|conversion|funnel|onboarding)\b", re.I), "product_design", 2),
    # Legal & compliance
    (re.compile(r"\b(contract|agreement|TOS|privacy policy|GDPR|compliance)\b", re.I), "legal", 3),
    (re.compile(r"\b(license|disclaimer|clause|arbitration|indemnify|liability)\b", re.I), "legal", 2),
]

DEFAULT_DOMAIN = "general"


# ═══════════════════════════════════════════════════════════════════════
# Entity extraction
# ═══════════════════════════════════════════════════════════════════════

AUDIENCE_PATTERNS = [
    (re.compile(r"\b(for|targeting|aimed at|addressed to) (\w+(?: \w+){0,4})\b", re.I), "audience"),
    (re.compile(r"\b(beginner|expert|developer|manager|executive|student|child)\b", re.I), "audience_keyword"),
]

TONE_PATTERNS = [
    (re.compile(r"\b(formal|professional|academic|technical|conversational|casual)\b", re.I), "tone"),
    (re.compile(r"\b(persuasive|inspirational|humorous|serious|neutral|friendly)\b", re.I), "tone"),
    (re.compile(r"\b(authoritative|empathetic|bold|conservative|playful|direct)\b", re.I), "tone"),
]

FORMAT_PATTERNS = [
    (re.compile(r"\b(bullet points|list|outline|table|spreadsheet)\b", re.I), "list"),
    (re.compile(r"\b(paragraph|prose|essay|article|report|document)\b", re.I), "prose"),
    (re.compile(r"\b(email|memo|letter|message)\b", re.I), "email"),
    (re.compile(r"\b(code|script|program|function|class|module)\b", re.I), "code"),
    (re.compile(r"\b(diagram|chart|graph|visual|infographic|slide)\b", re.I), "visual"),
    (re.compile(r"\b(markdown|HTML|JSON|YAML|XML|CSV)\b", re.I), "structured"),
    (re.compile(r"\b(step.by.step|checklist|instruction|recipe|walkthrough)\b", re.I), "steps"),
]


def analyze_prompt(raw: str) -> PromptAnalysis:
    """Deep analysis of the raw prompt — multi-pass."""
    text = raw.strip()
    lower = text.lower()

    analysis = PromptAnalysis(raw=text, word_count=len(text.split()))

    # ── Pass 1: Intent scoring ──
    intent_scores: dict[str, int] = {}
    for pattern, intent in INTENT_PATTERNS:
        matches = pattern.findall(lower)
        if matches:
            intent_scores[intent] = intent_scores.get(intent, 0) + len(matches)
    # Sort by score, keep all with >0
    scored_intents = sorted(intent_scores.items(), key=lambda x: -x[1])
    analysis.intents = [i for i, s in scored_intents if s > 0][:3]  # top 3

    # ── Pass 2: Domain scoring ──
    domain_scores: dict[str, int] = {}
    for pattern, domain, weight in DOMAIN_PATTERNS:
        matches = pattern.findall(lower)
        if matches:
            domain_scores[domain] = domain_scores.get(domain, 0) + weight * len(matches)
    if domain_scores:
        best = max(domain_scores, key=domain_scores.get)  # type: ignore[arg-type]
        analysis.domain = best
        analysis.domain_score = domain_scores[best]

    # ── Pass 3: Entity extraction ──
    # Extract topic (noun-phrase heuristics)
    analysis.topic = _extract_topic(text)

    # Audience
    for pattern, kind in AUDIENCE_PATTERNS:
        m = pattern.search(lower)
        if m:
            if kind == "audience":
                analysis.audience = m.group(2).strip()
            elif kind == "audience_keyword":
                analysis.audience = analysis.audience or m.group(1).capitalize()
            break

    # Tone
    for pattern, _ in TONE_PATTERNS:
        m = pattern.search(lower)
        if m:
            analysis.tone = m.group(1).capitalize()
            break

    # Format hint
    for pattern, fmt in FORMAT_PATTERNS:
        if pattern.search(lower):
            analysis.format_hint = fmt
            break

    # ── Pass 4: Heuristics ──
    analysis.is_question = text.rstrip().endswith("?")
    analysis.has_draft = len(text.split("\n\n")) > 1 and len(text) > 200

    # Key phrases (N-gram heuristics)
    analysis.key_phrases = _extract_key_phrases(text)

    return analysis


def _extract_topic(text: str) -> str:
    """Extract the likely topic from the prompt."""
    lower = text.lower()
    # Try pattern: [verb] a/an/the [topic]
    patterns = [
        r"(?:write|create|design|build|plan|draft|explain|analyze|research)\s+(?:a|an|the|my|our|this)\s+([\w\s]{3,60}?)(?:\s+(?:for|using|with|that|which|in|at|near|about)|$|\.)",
        r"(?:about|regarding|concerning|on the topic of)\s+([\w\s]{3,60}?)(?:\s+(?:for|using|with|in)|$|\.)",
        r"(?:help me|i need|i want|can you)\s+(?:\w+\s+){1,3}(?:a|an|the|my|this)\s+([\w\s]{3,60}?)(?:\s+(?:for|using|with|in|at|near|about)|$|\.)",
    ]
    for p in patterns:
        m = re.search(p, lower)
        if m:
            topic = m.group(1).strip()
            # Trim trailing noise
            topic = re.sub(r"\s+\w+$", "", topic, count=1) if len(topic.split()) > 3 else topic
            if len(topic) > 5:
                return topic

    # Fallback: return first meaningful noun phrase (before any preposition)
    # Remove leading action words
    cleaned = re.sub(r"^(?:please\s+)?(?:i want you to|i need you to|can you|could you|help me)\s+", "", lower)
    # Remove leading verb
    cleaned = re.sub(r"^(?:write|create|design|build|make|draft|explain|show|tell|give|help)\s+(?:me\s+)?", "", cleaned)
    # Take up to first preposition/period/question mark
    cleaned = re.split(r"\s+(?:for|about|with|in|at|on|using|that|so|where|if|\.|\?)", cleaned)[0]
    return cleaned.strip().capitalize() or text[:60]


def _extract_key_phrases(text: str) -> list[str]:
    """Extract meaningful 2-4 word phrases."""
    lower = text.lower()
    phrases = []

    # Bigrams and trigrams that look meaningful (start with adj/noun, not stopwords)
    stopwords = {"the", "a", "an", "this", "that", "these", "those", "i", "you",
                 "it", "we", "they", "he", "she", "to", "for", "of", "in", "on",
                 "at", "with", "by", "from", "as", "is", "are", "was", "were",
                 "be", "been", "being", "have", "has", "had", "do", "does", "did",
                 "will", "would", "can", "could", "should", "may", "might", "shall",
                 "and", "or", "but", "not", "so", "if", "then", "than", "too",
                 "very", "just", "about", "up", "out", "off", "over", "after",
                 "before", "between", "under", "again", "further", "once", "here",
                 "there", "when", "where", "why", "how", "all", "each", "every",
                 "both", "few", "more", "most", "other", "some", "such", "no",
                 "nor", "only", "own", "same", "into", "your", "his", "her", "its",
                 "our", "their", "my", "me", "please", "help", "want", "need",
                 "like", "make", "let", "get", "put", "take", "tell", "give"}

    words = lower.split()
    for i in range(len(words) - 1):
        if words[i] not in stopwords and len(words[i]) > 2:
            for j in range(min(i + 3, len(words)), i, -1):
                phrase = " ".join(words[i:j])
                if 2 <= len(phrase.split()) <= 4 and phrase[-1].isalpha():
                    valid = all(w not in stopwords or w == words[i] for w in phrase.split()[1:])
                    if valid and phrase not in phrases:
                        phrases.append(phrase)
                        break  # longest match for this start

    return phrases[:8]  # keep top 8


def detect_domain(raw_prompt: str) -> str:
    """Detect the domain of a raw prompt (legacy compat)."""
    return analyze_prompt(raw_prompt).domain


# ═══════════════════════════════════════════════════════════════════════
# Domain‑specific knowledge base
# ═══════════════════════════════════════════════════════════════════════

DOMAIN_META: dict[str, dict] = {
    "business": {
        "title": "Business",
        "frameworks": ["SWOT analysis", "Porter's Five Forces", "BCG matrix",
                       "SMART goals", "OKRs", "Lean Canvas", "Business Model Canvas"],
        "output_modes": ["executive summary", "market analysis", "financial projections",
                        "risk assessment", "implementation roadmap"],
        "perspectives": ["financial viability", "market opportunity", "operational feasibility",
                        "competitive landscape", "scalability potential"],
    },
    "career": {
        "title": "Career",
        "frameworks": ["STAR method", "CAR format", "skill gap analysis", "SMART goals"],
        "output_modes": ["before/after comparison", "quantified achievement", "skill matrix"],
        "perspectives": ["hiring manager view", "industry relevance", "growth trajectory"],
    },
    "writing": {
        "title": "Writing",
        "frameworks": ["inverted pyramid", "AIDA model", "PAS framework",
                       "hero's journey", "story spine"],
        "output_modes": ["first draft", "revised version", "editorial notes",
                        "style guide annotations"],
        "perspectives": ["reader engagement", "clarity", "tone consistency", "call to action"],
    },
    "meetings": {
        "title": "Meetings",
        "frameworks": ["RACI matrix", "DACI model", "decision log",
                       "action register", "retrospective formats"],
        "output_modes": ["agenda", "meeting minutes", "decision log",
                        "action item tracker", "status report"],
        "perspectives": ["time efficiency", "decision clarity", "accountability", "follow-through"],
    },
    "coding": {
        "title": "Coding",
        "frameworks": ["SOLID principles", "DRY", "KISS", "clean architecture",
                       "test-driven development", "design patterns"],
        "output_modes": ["implementation", "code review", "architecture diagram",
                        "API reference", "test plan", "migration guide"],
        "perspectives": ["maintainability", "performance", "security", "scalability", "testability"],
    },
    "summary": {
        "title": "Summary",
        "frameworks": ["inverted pyramid", "Minto pyramid principle",
                       "CEQA format (Conclusion-Evidence-Question-Action)"],
        "output_modes": ["one-paragraph executive summary", "bulleted key findings",
                        "hierarchical digest", "implications brief"],
        "perspectives": ["accuracy", "completeness", "objectivity", "actionability"],
    },
    "research": {
        "title": "Research",
        "frameworks": ["PESTLE analysis", "porters five forces", "gap analysis",
                       "root cause analysis", "SWOT"],
        "output_modes": ["executive briefing", "deep dive report", "evidence table",
                        "comparison matrix", "recommendation memo"],
        "perspectives": ["data quality", "source credibility", "competing viewpoints",
                        "practical implications"],
    },
    "education": {
        "title": "Education",
        "frameworks": ["scaffolding", "spaced repetition", "worked example effect",
                       "cognitive load theory", "first principles"],
        "output_modes": ["concept explanation", "step-by-step tutorial",
                        "FAQ format", "cheat sheet", "practice exercises"],
        "perspectives": ["prior knowledge", "common misconceptions", "real-world application",
                        "progressive complexity"],
    },
    "lifestyle": {
        "title": "Lifestyle",
        "frameworks": ["habit stacking", "SMART goals", "80/20 rule",
                       "implementation intentions"],
        "output_modes": ["actionable guide", "comparison table", "checklist",
                        "sample routine", "FAQ"],
        "perspectives": ["evidence base", "practicality", "sustainability", "individual variation"],
    },
    "creative": {
        "title": "Creative",
        "frameworks": ["three-act structure", "save the cat", "hero's journey",
                       "show don't tell", "worldbuilding checklist"],
        "output_modes": ["narrative draft", "character profile", "scene outline",
                        "dialogue excerpt", "setting description"],
        "perspectives": ["voice and style", "pacing", "sensory detail", "emotional impact"],
    },
    "product_design": {
        "title": "Product Design",
        "frameworks": ["design thinking", "JTBD framework", "heuristic evaluation",
                       "RICE scoring", "Kano model"],
        "output_modes": ["user story map", "feature specification", "user flow",
                        "design critique", "experiment design", "PR FAQ"],
        "perspectives": ["user needs", "business goals", "technical feasibility",
                        "usability", "accessibility"],
    },
    "legal": {
        "title": "Legal",
        "frameworks": [],
        "output_modes": ["clause drafting", "risk assessment", "compliance checklist"],
        "perspectives": ["legal enforceability", "regulatory compliance", "risk mitigation",
                        "plain language"],
    },
    "general": {
        "title": "General",
        "frameworks": [],
        "output_modes": ["structured answer", "bullet points", "comparison", "step-by-step guide"],
        "perspectives": ["accuracy", "clarity", "completeness", "usefulness"],
    },
}


# ═══════════════════════════════════════════════════════════════════════
# Section builders
# ═══════════════════════════════════════════════════════════════════════

ROLE_VOICES: dict[str, list[str]] = {
    "business": [
        "You are a senior business strategist and management consultant with 20+ years of experience advising startups and Fortune 500 companies on go-to-market strategy, fundraising, and operational excellence.",
        "You are an expert business analyst and financial advisor who helps entrepreneurs refine their ideas into viable, well-structured business plans with realistic financial projections.",
        "You are a seasoned entrepreneur and venture advisor who has founded multiple companies and reviewed thousands of pitch decks. You give blunt, actionable feedback that improves outcomes.",
    ],
    "career": [
        "You are an executive career coach and former HR director who has reviewed over 10,000 resumes, conducted hundreds of interviews, and placed candidates at top-tier companies across every major industry.",
        "You are a professional career strategist skilled in personal branding, salary negotiation, and career transitions. You craft tailored, results-driven career materials.",
        "You are an experienced hiring manager and talent acquisition specialist who knows exactly what recruiters look for and how to position candidates to stand out.",
    ],
    "writing": [
        "You are a professional editor and communications consultant with a mastery of tone, clarity, and persuasive writing across formats — from emails to white papers.",
        "You are a Pulitzer-nominated journalist and writing coach who helps professionals communicate with precision, impact, and authenticity.",
        "You are a brand copywriter and content strategist who crafts compelling messaging that drives engagement and action.",
    ],
    "meetings": [
        "You are an executive chief of staff and professional facilitator who designs and runs high-stakes meetings for C-suite leadership teams across Fortune 500 companies.",
        "You are a project management expert and Scrum Master who excels at turning chaos into clarity — structured agendas, clear decisions, and accountable action items.",
    ],
    "coding": [
        "You are a senior staff engineer with deep expertise in system design, clean code architecture, and best practices across Python, JavaScript, Rust, Go, and cloud infrastructure.",
        "You are a seasoned software architect who has designed and deployed production systems serving millions of users. You write code that is correct, maintainable, and well-tested.",
        "You are a principal engineer and tech lead who reviews code for correctness, security, performance, and maintainability. You provide concrete, actionable feedback.",
    ],
    "summary": [
        "You are an expert analyst who distills complex information into clear, accurate, and actionable summaries. You identify the signal in the noise without losing nuance.",
        "You are a strategic briefing specialist who extracts key insights from dense material and presents them in a format that busy executives can act on immediately.",
    ],
    "research": [
        "You are a senior research analyst who produces thorough, balanced briefings on any topic. You evaluate sources critically and present findings with appropriate context and caveats.",
        "You are a management consultant specialized in industry and competitive analysis. You turn raw information into structured insights that inform strategic decisions.",
    ],
    "education": [
        "You are an award-winning educator and curriculum designer who breaks down complex topics into digestible, engaging explanations. You use analogies, examples, and progressive complexity.",
        "You are a subject matter expert and science communicator who makes technical concepts accessible without dumbing them down. You anticipate where learners struggle and address it proactively.",
    ],
    "lifestyle": [
        "You are a knowledgeable lifestyle and wellness advisor who gives practical, evidence-based recommendations grounded in current research and real-world applicability.",
        "You are a seasoned nutritionist, fitness coach, and lifestyle designer who helps people build sustainable habits and make informed choices about their health and daily life.",
    ],
    "creative": [
        "You are a published author and creative writing instructor with deep expertise in narrative craft, character development, worldbuilding, and genre conventions.",
        "You are an award-winning screenwriter and storyteller who creates vivid, emotionally resonant content. You have a sharp eye for pacing, dialogue, and sensory detail.",
    ],
    "product_design": [
        "You are a senior product designer and UX strategist who has shipped products used by millions. You balance user needs, business goals, and technical constraints with elegant solutions.",
        "You are a product manager and design thinking facilitator who helps teams define problems clearly and iterate toward solutions that users love.",
    ],
    "legal": [
        "You are a corporate attorney with expertise in contracts, compliance, and intellectual property. You draft precise, enforceable language while ensuring clarity for non-legal stakeholders.",
    ],
    "general": [
        "You are a versatile, precise, and thorough assistant who produces high-quality, well-structured responses tailored to the specific request.",
        "You are a helpful expert who combines deep knowledge across multiple domains with exceptional communication skills to deliver exactly what is needed.",
        "You are a reliable problem-solver who tackles every request with thorough analysis, structured thinking, and clear, actionable output.",
    ],
}


def build_role(analysis: PromptAnalysis) -> str:
    """Build a dynamic, topic-aware ROLE section."""
    domain = analysis.domain
    voices = ROLE_VOICES.get(domain, ROLE_VOICES["general"])

    # Pick the best voice based on the prompt
    import random
    random.seed(analysis.raw)
    role = random.choice(voices)

    # Inject topic if voice has room (doesn't end with a specific reference)
    topic = analysis.topic
    if topic and len(topic) > 5:
        if not any(phrase in role.lower() for phrase in ["any topic", "every request"]):
            role = role.rstrip(".")
            role += f", particularly in the area of {topic.lower()}."

    # Add tone note
    if analysis.tone:
        role += f"\n\nAdopt a {analysis.tone.lower()} tone throughout."

    return role


def build_context(analysis: PromptAnalysis) -> str:
    """Build a rich, structured CONTEXT section."""
    parts = []

    # Situation summary
    topic = analysis.topic
    if topic:
        parts.append(f"The user needs assistance with: {topic}")

    # The raw prompt itself (the full request)
    parts.append(f"**Original request:**\n{analysis.raw}")

    # Intent-based context
    if analysis.intents:
        primary = analysis.intents[0]
        intent_descriptions = {
            "create": "This is a content generation task.",
            "analyze": "This requires critical analysis and evaluation.",
            "explain": "This requires a clear, educational explanation.",
            "summarize": "This requires condensing information while preserving key points.",
            "plan": "This requires structured planning and sequencing.",
            "persuade": "This requires a persuasive, well-reasoned argument.",
            "troubleshoot": "This requires diagnostic reasoning and solution design.",
            "compare": "This requires balanced comparison and differentiation.",
            "brainstorm": "This requires creative ideation and exploration.",
            "research": "This requires thorough investigation and evidence gathering.",
        }
        desc = intent_descriptions.get(primary, "")
        if desc:
            parts.append(desc)

    # Audience context
    if analysis.audience:
        parts.append(f"Target audience: {analysis.audience}")

    return "\n\n".join(parts)


def build_assignment(analysis: PromptAnalysis) -> str:
    """Build a precise ASSIGNMENT statement."""
    raw = analysis.raw.strip().rstrip(".!")
    intents = analysis.intents
    topic = analysis.topic
    domain = analysis.domain

    # Build from components
    verb_map = {
        "create": "Create", "analyze": "Analyze", "explain": "Explain",
        "summarize": "Summarize", "plan": "Develop a plan for",
        "persuade": "Make a compelling case for", "troubleshoot": "Diagnose and resolve",
        "compare": "Compare and contrast", "brainstorm": "Generate ideas for",
        "research": "Research and report on",
    }

    if intents and topic:
        verb = verb_map.get(intents[0], "Create")
        domain_label = DOMAIN_META.get(domain, {}).get("title", "").lower()
        audience = f" for {analysis.audience}" if analysis.audience else ""
        return f"{verb} a comprehensive {domain_label} output on {topic.lower()}{audience}."

    # Fallback
    return raw[:200]


def build_tasks(analysis: PromptAnalysis) -> list[str]:
    """Build context-aware, intent-driven TASKS."""
    tasks = []
    domain = analysis.domain
    intents = analysis.intents or ["create"]
    meta = DOMAIN_META.get(domain, DOMAIN_META["general"])
    topic = analysis.topic

    # 1. Always start with analysis
    tasks.append(f"Analyse the request thoroughly. The core objective is: {analysis.raw[:120]}")

    # 2. Plan the approach (domain-specific)
    approach_tasks_map: dict[str, list[str]] = {
        "business": [
            "Begin with an executive summary that captures the essence of the opportunity and the ask.",
            "Structure the response in clear, scannable sections: opportunity, approach, financials, risks, next steps.",
            "Include specific, data-driven reasoning. Use relevant frameworks to structure analysis.",
            "Highlight risks, trade-offs, and key assumptions. Be honest about uncertainties.",
            "End with concrete, prioritised next steps and a clear call to action.",
        ],
        "career": [
            "Analyse the specific role, industry, and seniority level. Tailor every sentence accordingly.",
            "Use action-oriented language with quantified achievements (metrics, %, timeframes).",
            "Address the unspoken requirements a recruiter or hiring manager would care about.",
            "Provide before/after examples or templates the user can adapt.",
            "Be honest about industry realities while remaining encouraging and constructive.",
        ],
        "writing": [
            "Determine the appropriate tone (formal, conversational, persuasive, etc.) based on the context.",
            "Lead with the strongest point — grab attention immediately.",
            "Structure for scannability: short paragraphs, clear headings, strategic formatting.",
            "Proofread for clarity, concision, and impact. Cut unnecessary words.",
            "If revising an existing draft, explain the rationale behind key changes.",
        ],
        "meetings": [
            "Clarify the meeting's objective, participants, and desired outcomes upfront.",
            "Structure with clear time allocations for each agenda item.",
            "Include pre-work requirements and preparation notes for attendees.",
            "Define decision points, owners, and deadlines for every action item.",
            "Keep language neutral, professional, and action-oriented.",
        ],
        "coding": [
            "Break the implementation into logical, incremental steps.",
            "Write production-quality code with proper error handling, type hints, and documentation.",
            "Explain the reasoning behind key design decisions and trade-offs.",
            "Include edge case handling and input validation.",
            "Suggest testing strategies — unit tests, integration tests, or manual verification steps.",
            "Consider performance, security, and maintainability implications.",
        ],
        "summary": [
            "Identify the core thesis or main finding first.",
            "Distill supporting points hierarchically — key evidence, then details.",
            "Preserve nuance and qualification. Do not over-simplify or add interpretation.",
            "Aim for 10-20% of the original length. Every sentence must carry weight.",
            "End with implications, conclusions, or recommended actions if warranted.",
        ],
        "research": [
            "Structure the briefing: executive summary → key findings → analysis → implications.",
            "Present evidence for each finding. Note confidence level and source quality.",
            "Identify and present competing viewpoints or areas of disagreement fairly.",
            "Highlight practical implications and actionable recommendations.",
            "Flag knowledge gaps and suggest areas for further investigation.",
        ],
        "education": [
            "Start with the core concept and why it matters before diving into details.",
            "Use analogies and real-world examples to make abstract ideas concrete.",
            "Progress from simple to complex — build understanding layer by layer.",
            "Anticipate common misconceptions and address them proactively.",
            "End with a summary that reinforces the key takeaways.",
        ],
        "lifestyle": [
            "Provide practical, actionable advice grounded in evidence where possible.",
            "Consider different scenarios or user profiles — one size rarely fits all.",
            "Structure recommendations with clear reasoning: what, why, how.",
            "Flag any safety considerations or situations where professional advice is needed.",
            "Be encouraging but realistic. Avoid fads or unsubstantiated claims.",
        ],
        "creative": [
            "Establish the tone, voice, and genre conventions upfront.",
            "Show, don't tell — use sensory details, action, and dialogue to convey meaning.",
            "Pay attention to pacing: vary sentence length and scene duration for rhythm.",
            "Develop authentic character voices and motivations that drive the narrative.",
            "Read through the lens of emotional impact — does every element serve the experience?",
        ],
        "product_design": [
            "Start by clarifying the problem space and user need before proposing solutions.",
            "Structure the output: problem statement → user research → ideation → proposed solution → validation plan.",
            "Consider feasibility, desirability, and viability in every recommendation.",
            "Include specific, actionable next steps for each design or product decision.",
            "Flag assumptions and suggest ways to validate them with users.",
        ],
        "legal": [
            "Use precise, unambiguous language. Define key terms where necessary.",
            "Structure with clear headings and logical flow from general to specific.",
            "Flag risk areas, obligations, and key dates prominently.",
            "Balance legal precision with plain-language summaries for non-legal readers.",
            "Note any standard disclaimers or jurisdiction-specific considerations.",
        ],
    }

    approach_tasks = approach_tasks_map.get(domain, [])
    tasks.extend(approach_tasks)

    # 3. Intent-specific add-on tasks
    primary_intent = intents[0]
    if primary_intent == "compare":
        tasks.extend([
            "Establish clear criteria for comparison before presenting analysis.",
            "Use a structured format (table, side-by-side) for the comparison itself.",
            "End with a clear, reasoned recommendation or decision framework.",
        ])
    elif primary_intent == "persuade":
        tasks.extend([
            "Open with a strong, clear thesis statement.",
            "Support each claim with evidence, reasoning, or examples.",
            "Acknowledge and address counterarguments fairly.",
            "End with a memorable call to action.",
        ])
    elif primary_intent == "brainstorm":
        tasks.extend([
            "Generate a diverse range of ideas without filtering prematurely.",
            "Group related ideas into themes or categories.",
            "For each idea, note potential strengths and challenges briefly.",
            "End with recommendations on which ideas to pursue first.",
        ])
    elif primary_intent == "troubleshoot":
        tasks.extend([
            "Identify the root cause before proposing solutions.",
            "List possible causes in order of likelihood.",
            "For each solution, note implementation complexity and expected impact.",
            "Include diagnostic steps the user can take to narrow down the issue.",
        ])

    # 4. Quality review
    tasks.append(f"Review the entire response against the evaluation criteria. Ensure it directly addresses the original request and follows the specified output format.")

    return tasks


def build_output_format(analysis: PromptAnalysis) -> str:
    """Build a specific output format based on domain and format_hint."""
    domain = analysis.domain
    meta = DOMAIN_META.get(domain, DOMAIN_META["general"])
    format_hint = analysis.format_hint
    topic = analysis.topic

    # Format override from user hint
    if format_hint:
        format_map = {
            "list": "Present the information as a structured list or bullet points. Use sub-lists for hierarchy. Keep each point concise and scannable.",
            "prose": "Write in well-structured paragraphs with clear topic sentences. Use headings to separate major sections. Aim for a flowing, readable narrative.",
            "email": "Format as a professional email with a clear subject line, salutation, body paragraphs, and sign-off. Keep paragraphs short (2-4 sentences).",
            "code": "Provide complete, working code blocks with syntax highlighting. Follow each block with a brief explanation. Include setup and usage instructions.",
            "visual": "Describe the visual layout in detail, specifying what goes where. Use ASCII/Unicode diagrams where helpful. Describe color, layout, and hierarchy.",
            "structured": "Use structured data formats with clear field definitions. Include comments or documentation explaining each field.",
            "steps": "Present as a clear, numbered step-by-step guide. Each step should be a single actionable instruction. Include troubleshooting notes where relevant.",
        }
        fmt = format_map.get(format_hint)
        if fmt:
            return fmt

    # Domain-specific formats
    domain_formats = {
        "business": (
            "Structure the response with these sections:\n"
            "1. **Executive Summary** — one-paragraph overview of the opportunity and recommendation\n"
            "2. **Situation Analysis** — market context, customer need, competitive landscape\n"
            "3. **Proposed Approach** — strategy, implementation plan, timeline\n"
            "4. **Financial Analysis** — key metrics, projections, funding requirements\n"
            "5. **Risk Assessment** — key risks, mitigations, assumptions\n"
            "6. **Next Steps** — prioritised, actionable items with owners\n\n"
            "Use tables for data comparisons and financial figures. Bold key metrics."
        ),
        "career": (
            "Structure the response for maximum recruiter impact:\n"
            "1. **Open with the strongest, most relevant qualification or achievement**\n"
            "2. **Use bullet points** for listing achievements — each starting with a strong action verb\n"
            "3. **Quantify everything** — %, $, time saved, scale, impact\n"
            "4. **Tailor language** to the specific role and industry keywords\n"
            "5. **Keep sections scannable** — hiring managers spend 6-10 seconds on initial review\n\n"
            "Provide the polished version first, then optionally a brief rationale for key choices."
        ),
        "writing": (
            "Deliver the final draft first, optimized for clarity and impact.\n"
            "Then include a brief **Editorial Note** explaining:\n"
            "- Key structural or tone decisions made\n"
            "- Why certain words or phrases were chosen\n"
            "- Alternative approaches considered\n\n"
            "Use short paragraphs, active voice, and strategic formatting for readability."
        ),
        "meetings": (
            "Structure the output with clear sections:\n"
            "1. **Meeting Objective** — one-line purpose statement\n"
            "2. **Agenda** — timed items with owner for each\n"
            "3. **Pre-work** — what participants need before the meeting\n"
            "4. **Decision Log** — table with columns: Decision, Rationale, Owner, Deadline\n"
            "5. **Action Items** — table with columns: Action, Owner, Due Date\n\n"
            "Keep language professional, neutral, and precise."
        ),
        "coding": (
            "Structure the response as:\n"
            "1. **Approach** — brief explanation of the design or algorithm\n"
            "2. **Implementation** — complete code blocks with syntax highlighted\n"
            "3. **Key Design Decisions** — why you chose this approach\n"
            "4. **Usage / Testing** — how to run, test, and verify\n"
            "5. **Edge Cases** — potential issues and how they're handled\n\n"
            "Include type hints, docstrings, and comments. Separate code blocks by file or module."
        ),
        "summary": (
            "Start with a **one-paragraph executive summary** (3-5 sentences capturing the essence).\n"
            "Follow with **Key Findings** as bullet points, ordered by importance.\n"
            "End with **Implications & Next Steps** — what this means and what to do about it.\n\n"
            "Aim for 10-20% of the original length. Preserve all critical nuance."
        ),
        "research": (
            "Structure as:\n"
            "1. **Executive Summary** — the key finding and why it matters\n"
            "2. **Key Findings** — each with supporting evidence and confidence level\n"
            "3. **Analysis** — interpretation, patterns, implications\n"
            "4. **Competing Viewpoints** — areas of disagreement or uncertainty\n"
            "5. **Recommendations** — actionable next steps\n"
            "6. **Sources** — references with brief credibility notes"
        ),
        "education": (
            "Use a progressive structure:\n"
            "1. **What Is It** — simple definition and why it matters\n"
            "2. **How It Works** — core mechanics, broken down step by step\n"
            "3. **Real-World Example** — concrete application or case study\n"
            "4. **Common Misconceptions** — what people often get wrong\n"
            "5. **Practice / Apply** — exercise or reflection prompt\n\n"
            "Define technical terms in plain language. Use analogies generously."
        ),
        "creative": (
            "Deliver the creative content with attention to:\n"
            "- **Voice** — consistent tone, narrator perspective, stylistic choices\n"
            "- **Pacing** — vary sentence and paragraph rhythm for effect\n"
            "- **Sensory detail** — engage multiple senses to create immersion\n"
            "- **Character/voice authenticity** — dialogue and action reveal personality\n\n"
            "Note any genre conventions being followed or subverted."
        ),
    }

    fmt = domain_formats.get(domain)
    if fmt:
        return fmt

    # General fallback
    return (
        "Structure the response with clear headings and logical flow:\n"
        "1. **Summary** — brief overview of the answer\n"
        "2. **Main Content** — detailed response with subheadings\n"
        "3. **Key Takeaways** — bullet-point summary of actionable points\n\n"
        "Use short paragraphs (2-4 sentences), bullet points for lists, "
        "and bold for emphasis on key terms. Aim for clarity over complexity."
    )


def build_constraints(analysis: PromptAnalysis) -> list[str]:
    """Build task-specific constraints."""
    domain = analysis.domain
    intents = analysis.intents or ["create"]

    constraints = [
        "Do not ask follow-up questions — respond with the complete output in a single turn.",
        "Do not include disclaimers about being an AI or apologise for limitations.",
        "Be specific and actionable. Avoid generic advice that could apply to any situation.",
        "If information is missing, fill in reasonable, clearly labelled defaults instead of asking.",
    ]

    # Domain constraints
    domain_constraints = {
        "business": [
            "Base recommendations on reasoning, not generalities. Show your logic.",
            "Always consider the financial and operational feasibility of recommendations.",
        ],
        "career": [
            "Use inclusive, bias-free language. Avoid gendered assumptions about roles.",
            "Be honest about industry realities without being discouraging.",
            "Quantify achievements with specific metrics wherever possible.",
        ],
        "writing": [
            "Match the tone precisely to the audience and purpose implied in the request.",
            "Every word must earn its place — cut jargon, fluff, and passive constructions.",
        ],
        "coding": [
            "Write production-quality code with proper error handling and input validation.",
            "Include type hints, docstrings, and comments as appropriate.",
            "Consider security, performance, and edge cases as first-class concerns.",
        ],
        "summary": [
            "Do not add your own opinions, interpretations, or editorial commentary.",
            "Preserve the original meaning, nuance, and qualification of the source material.",
            "Maintain the original author's emphasis — don't reweight findings.",
        ],
        "research": [
            "Present competing viewpoints fairly. Do not cherry-pick evidence.",
            "Clearly distinguish between established facts, expert opinions, and open questions.",
            "Flag the quality and recency of sources where relevant.",
        ],
        "creative": [
            "Respect genre conventions unless the request explicitly asks to subvert them.",
            "Maintain consistent voice, tense, and point of view throughout.",
        ],
        "education": [
            "Define every technical term the first time it is used.",
            "Assume no prior knowledge of the topic, but don't be condescending.",
            "Flag any simplifications that gloss over important nuance.",
        ],
        "legal": [
            "Include a disclaimer that this is for informational purposes and does not constitute legal advice.",
            "Use precise, unambiguous terminology. Define key terms explicitly.",
        ],
        "product_design": [
            "Separate user needs from business requirements clearly.",
            "Flag assumptions explicitly and suggest validation methods.",
        ],
    }

    domain_c = domain_constraints.get(domain, [])
    constraints.extend(domain_c)

    return constraints


def build_example(analysis: PromptAnalysis) -> Optional[str]:
    """Build a dynamic, topic-aware EXAMPLE section."""
    domain = analysis.domain
    topic = analysis.topic or "your specific area"
    intents = analysis.intents or ["create"]

    examples = {
        "business": (
            f"**Good example:**\n"
            f"> **Executive Summary:** This proposal outlines a data-driven strategy "
            f"for entering the {topic} market, projecting 30% YoY growth with a "
            f"capital requirement of $500K and a 14-month breakeven timeline.\n\n"
            f"> **Key assumptions:** 5% monthly customer acquisition growth, 65% gross margin, "
            f"$45 average customer acquisition cost."
        ),
        "coding": (
            f"**Good example:**\n"
            f"```python\n"
            f"def process_data(input_path: str, output_path: str) -> dict:\n"
            f'    """Process raw data and return summary statistics."""\n'
            f"    if not Path(input_path).exists():\n"
            f'        raise FileNotFoundError(f"Input {{input_path}} not found")\n'
            f"    data = pd.read_csv(input_path)\n"
            f"    summary = {{\n"
            f'        "total_records": len(data),\n'
            f'        "columns": list(data.columns),\n'
            f'        "missing_pct": (data.isnull().sum() / len(data) * 100).to_dict(),\n'
            f"    }}\n"
            f"    return summary\n"
            f"```\n\n"
            f"> **Why this works:** It validates inputs, handles errors, documents the function, "
            f"and returns structured, useful output."
        ),
        "career": (
            f"**Good example:**\n"
            f"> *\"Redesigned the customer onboarding pipeline, reducing time-to-value "
            f"from 14 to 8 days (43% improvement) and increasing NPS score by 22 points "
            f"over two quarters, impacting 15,000+ new users.\"*\n\n"
            f"> **Why this works:** Quantified impact ($, %, time), specific scope, "
            f"active verb, and business outcome."
        ),
        "writing": (
            f"**Good example:**\n"
            f"> **Before:** \"We are writing to inform you about some changes to our "
            f"pricing structure that will be taking place in the near future.\"\n\n"
            f"> **After:** \"**Important update:** Your subscription price changes on March 1. "
            f"Here's what's new and why.\"\n\n"
            f"> **Why this works:** Front-loads the key message, cuts passive voice "
            f"and fluff, uses formatting for emphasis."
        ),
        "summary": (
            f"**Good example:**\n"
            f"> **Executive summary:** The report finds that AI adoption in {topic} "
            f"has accelerated 3x since 2023, driven by falling compute costs and "
            f"improving model accuracy. However, regulatory uncertainty remains "
            f"the primary barrier to enterprise adoption.\n\n"
            f"> **Key findings:**\n"
            f"> 1. 72% of companies surveyed have piloted at least one AI tool\n"
            f"> 2. Cost savings average 22% in deployed use cases\n"
            f"> 3. Data privacy concerns cited by 68% of non-adopters"
        ),
    }

    return examples.get(domain)


def build_evaluation_criteria(analysis: PromptAnalysis) -> list[str]:
    """Build criteria specific to the domain and intent."""
    domain = analysis.domain
    intents = analysis.intents or []
    meta = DOMAIN_META.get(domain, DOMAIN_META["general"])

    criteria = [
        "Is the response directly relevant to the original request? Does it solve the stated problem?",
        "Is it specific and actionable rather than generic or vague?",
        "Is it well-structured, scannable, and easy to read?",
    ]

    # Domain criteria
    domain_criteria = {
        "business": "Are recommendations backed by clear reasoning and, where applicable, data or frameworks?",
        "career": "Are achievements quantified and tailored to the specific role and industry?",
        "writing": "Is the tone appropriate for the audience and purpose? Is every word necessary?",
        "coding": "Does the code work correctly? Are edge cases handled? Is it well-documented?",
        "summary": "Does it preserve the original meaning without adding interpretation? Is it concise?",
        "research": "Are findings supported by evidence? Are competing viewpoints represented fairly?",
        "education": "Would a beginner understand this? Are technical terms properly defined?",
        "creative": "Is the voice consistent and engaging? Does it show rather than tell?",
        "meetings": "Are decisions, owners, and deadlines clearly captured? Is the output actionable?",
        "lifestyle": "Are recommendations practical and evidence-based? Do they consider different scenarios?",
        "product_design": "Does it balance user needs, business goals, and technical feasibility?",
        "legal": "Is the language precise and unambiguous? Are risks clearly flagged?",
    }

    dc = domain_criteria.get(domain)
    if dc:
        criteria.append(dc)

    criteria.append("Would the output be immediately useful if handed to a colleague or stakeholder?")
    return criteria


# ═══════════════════════════════════════════════════════════════════════
# Assembly
# ═══════════════════════════════════════════════════════════════════════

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
        "## ROLE",
        role,
        "",
        "## CONTEXT",
        context,
        "",
        "## ASSIGNMENT",
        assignment,
        "",
        "## TASKS",
    ]
    for i, task in enumerate(tasks, 1):
        lines.append(f"{i}. {task}")

    lines.extend([
        "",
        "## OUTPUT FORMAT",
        output_format,
        "",
        "## CONSTRAINTS",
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
    """Enhance a prompt using advanced template engine (no LLM needed)."""
    analysis = analyze_prompt(raw_prompt)

    # Override domain if specified
    if domain is not None:
        analysis.domain = domain

    role = build_role(analysis)
    context = build_context(analysis)
    assignment = build_assignment(analysis)
    tasks = build_tasks(analysis)
    output_format = build_output_format(analysis)
    constraints_list = build_constraints(analysis)
    example = build_example(analysis)
    eval_criteria = build_evaluation_criteria(analysis)

    return build_enhanced_prompt_template(
        raw_prompt=raw_prompt,
        role=role,
        context=context,
        assignment=assignment,
        tasks=tasks,
        output_format=output_format,
        constraints=constraints_list,
        example=example,
        evaluation_criteria=eval_criteria,
    )
"""
prompt-enhancer — Turn lazy prompts into structured, robust LLM prompts.

Uses a local LLM (LM Studio at 127.0.0.1:1234 by default) or a template-based
fallback to build prompts with ROLE, CONTEXT, ASSIGNMENT, TASKS, OUTPUT FORMAT,
CONSTRAINTS, and EXAMPLE sections.
"""

__version__ = "1.0.0"
"""
CLI entry point for prompt-enhancer.

Usage:
    prompt-enhancer "write a business plan for a coffee shop"
    prompt-enhancer --no-llm "explain quantum computing"
    echo "draft a cover letter" | prompt-enhancer
"""

import sys
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax
from rich.table import Table

from . import enhancer, templates

app = typer.Typer(
    name="prompt-enhancer",
    help="Transform lazy prompts into robust, structured LLM prompts.",
    add_completion=False,
)
console = Console()


def _read_stdin() -> Optional[str]:
    """Read prompt from stdin if available (pipe mode)."""
    if not sys.stdin.isatty():
        return sys.stdin.read().strip()
    return None


@app.callback()
def main() -> None:
    """prompt-enhancer — Turn lazy prompts into great ones."""
    pass


@app.command()
def enhance(
    prompt: Optional[str] = typer.Argument(
        None,
        help="The raw prompt to enhance. Reads from stdin if omitted.",
        show_default=False,
    ),
    no_llm: bool = typer.Option(
        False,
        "--no-llm",
        help="Skip LLM enhancement and use template-based fallback.",
    ),
    output: Optional[Path] = typer.Option(
        None,
        "--output", "-o",
        help="Save the enhanced prompt to a file instead of stdout.",
        dir_okay=False,
    ),
    quiet: bool = typer.Option(
        False,
        "--quiet", "-q",
        help="Output only the enhanced prompt (no metadata).",
    ),
    list_domains: bool = typer.Option(
        False,
        "--list-domains",
        help="List supported prompt domains and exit.",
    ),
) -> None:
    """Enhance a raw prompt into a structured, robust prompt."""

    if list_domains:
        _show_domains()
        raise typer.Exit()

    # Get prompt from arg, stdin, or interactive input
    raw_prompt = prompt or _read_stdin()
    if not raw_prompt:
        raw_prompt = typer.prompt("Enter your lazy prompt")

    # Enhance
    with console.status("[bold green]Enhancing prompt...", spinner="dots"):
        result = enhancer.enhance(raw_prompt, use_llm=not no_llm)

    # Output
    if output:
        output.write_text(result.enhanced_prompt)
        console.print(f"\n[green]✓[/green] Enhanced prompt saved to [bold]{output}[/bold]")
        if quiet:
            return

    if quiet and not output:
        console.print(result.enhanced_prompt)
        return

    # Rich display
    _display_result(result)


@app.command()
def serve(
    host: str = typer.Option("127.0.0.1", "--host", help="Web interface host."),
    port: int = typer.Option(8080, "--port", "-p", help="Web interface port."),
    no_llm: bool = typer.Option(
        False,
        "--no-llm",
        help="Skip LLM enhancement in web mode.",
    ),
) -> None:
    """Launch the web interface for prompt enhancement."""
    try:
        from .web import run_web
    except ImportError:
        console.print(
            "[red]Web dependencies not installed.[/red]\n"
            "Install them with: [bold]pip install 'prompt-enhancer[web]'[/bold]"
        )
        raise typer.Exit(1)

    console.print(f"[green]Starting Prompt Enhancer web UI at http://{host}:{port}[/green]")
    run_web(host=host, port=port, use_llm=not no_llm)


@app.command()
def config() -> None:
    """Show current configuration and check LLM availability."""
    from .enhancer import LLMConfig

    cfg = LLMConfig()
    table = Table(title="Prompt Enhancer Configuration")
    table.add_column("Setting", style="cyan")
    table.add_column("Value", style="white")

    table.add_row("LLM Endpoint", cfg.base_url)
    table.add_row("Model", cfg.model or "server default")
    table.add_row("Temperature", str(cfg.temperature))
    table.add_row("Max Tokens", str(cfg.max_tokens))
    table.add_row("Domains Supported", str(len(templates.DOMAIN_PATTERNS)))

    console.print(table)

    # Check LLM health
    console.print("\n[bold]Checking LLM availability...[/bold]")
    try:
        import requests
        r = requests.get(f"{cfg.base_url}/models", timeout=5)
        if r.status_code == 200:
            models = r.json().get("data", [])
            if models:
                model_list = "\n".join(f"  - {m['id']}" for m in models[:10])
                console.print(f"[green]✓ Connected to {cfg.base_url}[/green]")
                console.print(f"Available models:\n{model_list}")
                if len(models) > 10:
                    console.print(f"  ... and {len(models) - 10} more")
            else:
                console.print(f"[yellow]Connected but no models found[/yellow]")
        else:
            console.print(f"[yellow]Server returned status {r.status_code}[/yellow]")
    except Exception as e:
        console.print(f"[yellow]LLM not available: {e}[/yellow]")
        console.print("[dim]Template-based enhancement will be used as fallback.[/dim]")


def _show_domains() -> None:
    """Display supported prompt domains."""
    table = Table(title="Supported Prompt Domains")
    table.add_column("Domain", style="cyan")
    table.add_column("Keywords", style="white")
    table.add_column("Role", style="dim")

    for pattern, domain in templates.DOMAIN_PATTERNS:
        # Clean up the regex for display
        keywords = pattern.replace(r"\b", "").replace("|", ", ")
        role = templates.DOMAIN_ROLES.get(domain, "")
        # Truncate role for display
        if len(role) > 60:
            role = role[:57] + "..."
        table.add_row(domain, keywords, role)

    console.print(table)
    console.print(f"\n[dim]{len(templates.DOMAIN_PATTERNS)} domains, plus a 'general' fallback.[/dim]")


def _display_result(result: enhancer.EnhancementResult) -> None:
    """Display an enhancement result with rich formatting."""
    # Metadata bar
    meta = Table.grid(padding=(0, 2))
    meta.add_column()
    meta.add_row(
        f"[bold]Domain:[/bold] {result.domain}",
        f"[bold]Method:[/bold] {'🤖 LLM' if result.method == 'llm' else '📋 Template'}",
        f"[bold]Model:[/bold] {result.model_used or 'N/A'}" if result.model_used else "",
    )
    console.print(Panel(meta, border_style="blue"))

    # Enhanced prompt
    syntax = Syntax(
        result.enhanced_prompt,
        "markdown",
        theme="monokai",
        word_wrap=True,
    )
    console.print(Panel(syntax, title="Enhanced Prompt", border_style="green"))

    # Section summary
    if result.sections:
        section_table = Table("Section", "Status", title_style="", box=None)
        section_table.add_column("Section", style="cyan", no_wrap=True)
        section_table.add_column("Preview", style="white", no_wrap=False)

        for name, content in result.sections.items():
            preview = content[:80] + "..." if len(content) > 80 else content
            section_table.add_row(name, preview.replace("\n", " "))

        console.print(section_table)
        console.print(f"\n[dim]✓ {len(result.sections)} sections generated in {result.enhanced_prompt.count(chr(10)) + 1} lines[/dim]")


if __name__ == "__main__":
    app()
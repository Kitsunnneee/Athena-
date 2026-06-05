"""
Athena CLI - Main entry point
"""

import typer
import asyncio
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import print as rprint
from typing import Optional

app = typer.Typer(
    name="athena",
    help="🦉 Athena - Your AI Research Companion (Local, Private, Powerful)",
    add_completion=False
)

console = Console()


@app.command()
def validate(
    idea: str = typer.Argument(..., help="Research idea to validate"),
    domain: Optional[str] = typer.Option(None, "--domain", "-d", help="Research domain"),
    level: str = typer.Option("standard", "--level", "-l", help="Validation level (quick/standard/deep)"),
    provider: str = typer.Option("ollama", "--provider", "-p", help="LLM provider (ollama/lmstudio)"),
):
    """
    Validate a research idea before investing time.

    Performs comprehensive checks:
    - Sanity checks
    - Novelty assessment
    - Feasibility analysis
    - Resource estimation
    - Risk identification
    - Ethical review

    Example:
        athena validate "Use transformers to improve drug discovery"
        athena validate "Quantum ML for protein folding" --domain "computational biology" --level deep
    """
    asyncio.run(_validate_idea(idea, domain, level, provider))


async def _validate_idea(idea: str, domain: Optional[str], level: str, provider: str):
    """Internal async function to validate idea"""
    from ..core.llm_interface import LLMRouter, LLMProvider, ModelConfig
    from ..core.ollama_provider import OllamaProvider
    from ..core.lmstudio_provider import LMStudioProvider
    from ..agents.validator import IdeaValidator, ValidationLevel

    console.print("\n[bold cyan]🦉 Athena Idea Validator[/bold cyan]\n")
    console.print(f"[yellow]Idea:[/yellow] {idea}\n")

    if domain:
        console.print(f"[yellow]Domain:[/yellow] {domain}\n")

    # Initialize LLM router
    with console.status("[bold green]Initializing LLM providers..."):
        router = LLMRouter()

        # Register providers
        if provider == "ollama" or provider == "both":
            ollama = OllamaProvider()
            router.register_provider(LLMProvider.OLLAMA, ollama)

            # Check health
            if not await ollama.health_check():
                console.print("[bold red]❌ Ollama not running![/bold red]")
                console.print("Start Ollama with: ollama serve")
                raise typer.Exit(1)

        if provider == "lmstudio" or provider == "both":
            lmstudio = LMStudioProvider()
            router.register_provider(LLMProvider.LMSTUDIO, lmstudio)

            if not await lmstudio.health_check():
                console.print("[bold red]❌ LMStudio not running![/bold red]")
                raise typer.Exit(1)

        # Register models
        router.register_model("llama-3.2-3b", ModelConfig(
            provider=LLMProvider.OLLAMA if provider == "ollama" else LLMProvider.LMSTUDIO,
            model_name="llama3.2:3b" if provider == "ollama" else "llama-3.2-3b",
            temperature=0.7
        ))

        router.register_model("qwen-2.5-32b", ModelConfig(
            provider=LLMProvider.OLLAMA if provider == "ollama" else LLMProvider.LMSTUDIO,
            model_name="qwen2.5:32b" if provider == "ollama" else "qwen-2.5-32b",
            temperature=0.7
        ))

        router.register_model("deepseek-r1-70b", ModelConfig(
            provider=LLMProvider.OLLAMA if provider == "ollama" else LLMProvider.LMSTUDIO,
            model_name="deepseek-r1:70b" if provider == "ollama" else "deepseek-r1-70b",
            temperature=0.7
        ))

    # Create validator
    validator = IdeaValidator(router)

    # Determine validation level
    validation_level = ValidationLevel(level)

    # Validate
    with console.status(f"[bold green]Validating idea ({level} mode)..."):
        result = await validator.validate_idea(
            idea=idea,
            domain=domain,
            level=validation_level
        )

    # Display results
    _display_validation_result(result)


def _display_validation_result(result):
    """Display validation result in a nice format"""

    # Overall assessment
    viable_status = "[bold green]✅ VIABLE" if result.is_viable else "[bold red]❌ NOT VIABLE"
    console.print(Panel(
        f"{viable_status}[/bold] (Confidence: {result.confidence:.0%})\n\n"
        f"[yellow]Novelty:[/yellow] {result.novelty_score:.0%} | "
        f"[yellow]Feasibility:[/yellow] {'✓' if result.is_feasible else '✗'} | "
        f"[yellow]Risk:[/yellow] {result.overall_risk.value.upper()}\n\n"
        f"[dim]{result.reasoning}[/dim]",
        title="📊 Overall Assessment",
        border_style="cyan"
    ))

    # Resources
    console.print("\n[bold]📦 Resource Requirements:[/bold]")
    table = Table(show_header=False, box=None)
    table.add_column("Field", style="cyan")
    table.add_column("Value")
    table.add_row("⏱ Time", result.estimated_time)
    table.add_row("💻 Compute", result.compute_requirements)
    table.add_row("📊 Data", result.data_requirements)
    console.print(table)

    if result.skill_requirements:
        console.print(f"\n[cyan]🎓 Skills needed:[/cyan] {', '.join(result.skill_requirements)}")

    # Risks
    if result.risks:
        console.print("\n[bold]⚠️  Risks:[/bold]")
        for risk in result.risks:
            console.print(f"  • [yellow]{risk['risk']}[/yellow]")
            console.print(f"    [dim]→ Mitigation: {risk['mitigation']}[/dim]")

    # Sanity checks
    if not result.sanity_checks_passed:
        console.print("\n[bold red]🚨 Sanity Check Warnings:[/bold red]")
        for warning in result.sanity_warnings:
            console.print(f"  • {warning}")

    # Ethical concerns
    if result.ethical_concerns:
        console.print("\n[bold]🔒 Ethical Considerations:[/bold]")
        for concern in result.ethical_concerns:
            console.print(f"  • {concern}")

    # Recommendations
    if result.recommendations:
        console.print("\n[bold green]💡 Recommendations:[/bold green]")
        for rec in result.recommendations:
            console.print(f"  • {rec}")

    # Alternatives
    if result.alternatives:
        console.print("\n[bold]🔄 Alternative Approaches:[/bold]")
        for alt in result.alternatives:
            console.print(f"  • {alt}")

    # Similar work
    if result.similar_work:
        console.print("\n[bold]📚 Similar Work:[/bold]")
        for work in result.similar_work:
            console.print(f"  • {work}")


@app.command()
def status():
    """Check status of LLM providers"""
    asyncio.run(_check_status())


async def _check_status():
    """Check provider status"""
    from ..core.ollama_provider import OllamaProvider
    from ..core.lmstudio_provider import LMStudioProvider

    console.print("\n[bold cyan]🦉 Athena System Status[/bold cyan]\n")

    # Check Ollama
    console.print("[bold]Ollama:[/bold]", end=" ")
    ollama = OllamaProvider()
    if await ollama.health_check():
        console.print("[green]✓ Running[/green]")
        models = await ollama.list_models()
        console.print(f"  Models: {', '.join(models[:5])}")
        if len(models) > 5:
            console.print(f"  ... and {len(models) - 5} more")
    else:
        console.print("[red]✗ Not running[/red]")

    # Check LMStudio
    console.print("\n[bold]LMStudio:[/bold]", end=" ")
    lmstudio = LMStudioProvider()
    if await lmstudio.health_check():
        console.print("[green]✓ Running[/green]")
        models = await lmstudio.list_models()
        if models:
            console.print(f"  Loaded: {', '.join(models)}")
    else:
        console.print("[red]✗ Not running[/red]")


@app.command()
def init():
    """Initialize Athena (create config, download models)"""
    console.print("\n[bold cyan]🦉 Initializing Athena...[/bold cyan]\n")
    console.print("This feature is coming soon!")
    console.print("\nFor now, make sure you have:")
    console.print("  1. Ollama or LMStudio running")
    console.print("  2. Required models downloaded")
    console.print("\n[dim]Run 'athena status' to check your setup[/dim]")


@app.command()
def version():
    """Show Athena version"""
    from .. import __version__
    console.print(f"\n[bold cyan]🦉 Athena[/bold cyan] version [green]{__version__}[/green]\n")


if __name__ == "__main__":
    app()

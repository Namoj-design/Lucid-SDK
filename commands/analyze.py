"""
lucid analyze command
Run intelligence engine and generate insights
"""

import click
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
import os

import config as cfg
from analysis.engine import AnalysisEngine
from ingestion.storage import DataStore

console = Console()

@click.command(name="analyze")
@click.option("--use-ai", is_flag=True, help="Use OpenAI for enhanced recommendations")
@click.option("--rules", default="all", help="Comma-separated list of rules to run (error,performance,ux,code)")
def analyze_command(use_ai, rules):
    """
    Run analysis engine and generate insights.
    
    Applies rule-based intelligence to detect errors, performance issues, and friction points.
    """
    project_root = os.getcwd()
    
    # Load configuration
    lucid_config = cfg.LucidConfig.load(project_root)
    if not lucid_config:
        console.print("[red]✗[/red] Lucid SDK not initialized. Run [cyan]lucid init[/cyan] first.")
        return
    
    # Initialize components
    data_store = DataStore(lucid_config)
    
    # Check if we have data
    event_count = data_store.get_event_count()
    if event_count == 0:
        console.print("[yellow]⚠[/yellow] No data to analyze. Run [cyan]lucid ingest[/cyan] first.")
        return
    
    console.print(f"[cyan]→[/cyan] Analyzing {event_count} events...")
    
    # Parse rules
    if rules == "all":
        rule_list = ["error", "performance", "ux"]  # "code" not yet implemented
    else:
        rule_list = [r.strip() for r in rules.split(",")]
    
    # Run analysis
    engine = AnalysisEngine(lucid_config, data_store, use_ai=use_ai)
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        task = progress.add_task("Running analysis rules...", total=len(rule_list))
        
        for rule in rule_list:
            progress.update(task, description=f"Running {rule} analysis...")
            engine.run_rule(rule)
            progress.advance(task)
    
    # Get results
    findings = engine.get_findings()
    
    console.print(f"\n[bold green]✓ Analysis complete[/bold green]")
    console.print(f"   Found {len(findings)} insights")
    
    if findings:
        # Show summary
        critical = sum(1 for f in findings if f.get('severity') == 'critical')
        high = sum(1 for f in findings if f.get('severity') == 'high')
        medium = sum(1 for f in findings if f.get('severity') == 'medium')
        low = sum(1 for f in findings if f.get('severity') == 'low')
        
        console.print(f"\n   Severity breakdown:")
        if critical:
            console.print(f"      [red]Critical:[/red] {critical}")
        if high:
            console.print(f"      [yellow]High:[/yellow] {high}")
        if medium:
            console.print(f"      [blue]Medium:[/blue] {medium}")
        if low:
            console.print(f"      [dim]Low:[/dim] {low}")
    
    console.print(f"\nNext: Run [cyan]lucid report[/cyan] to see detailed feedback")

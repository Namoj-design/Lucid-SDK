"""
lucid report command
Generate human-readable feedback reports
"""

import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
import os
from pathlib import Path

import config as cfg
from analysis.engine import AnalysisEngine
from feedback.generator import FeedbackGenerator
from feedback.reports import generate_report
from ingestion.storage import DataStore

console = Console()

@click.command(name="report")
@click.option("--format", type=click.Choice(['console', 'markdown', 'json', 'html']), default='console', help="Report format")
@click.option("--output", type=click.Path(), help="Output file path")
@click.option("--severity", type=click.Choice(['all', 'critical', 'high', 'medium', 'low']), default='all', help="Filter by severity")
def report_command(format, output, severity):
    """
    Generate human-readable feedback report.
    
    Shows insights with explanations and recommendations.
    """
    project_root = os.getcwd()
    
    # Load configuration
    lucid_config = cfg.LucidConfig.load(project_root)
    if not lucid_config:
        console.print("[red]✗[/red] Lucid SDK not initialized. Run [cyan]lucid init[/cyan] first.")
        return
    
    # Initialize components
    data_store = DataStore(lucid_config)
    engine = AnalysisEngine(lucid_config, data_store)
    
    # Get findings
    findings = engine.get_findings()
    
    if not findings:
        console.print("[yellow]⚠[/yellow] No analysis results found. Run [cyan]lucid analyze[/cyan] first.")
        return
    
    # Filter by severity
    if severity != 'all':
        findings = [f for f in findings if f.get('severity') == severity]
    
    if not findings:
        console.print(f"[yellow]⚠[/yellow] No {severity} severity findings")
        return
    
    # Generate feedback
    feedback_gen = FeedbackGenerator(lucid_config)
    feedback_items = feedback_gen.generate_feedback(findings)
    
    # Generate report
    report_content = generate_report(feedback_items, format=format, config=lucid_config)
    
    # Output
    if output:
        output_path = Path(output)
        output_path.write_text(report_content)
        console.print(f"[green]✓[/green] Report saved to {output_path}")
    else:
        if format == 'console':
            console.print(report_content)
        else:
            console.print(report_content)

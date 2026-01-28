#!/usr/bin/env python3
"""
Lucid SDK - Software Intelligence & Developer Feedback Engine
Main CLI entry point
"""

import click
from rich.console import Console
from rich.panel import Panel
from commands import init, ingest, analyze, report
from web.server import app as web_app

console = Console()

@click.group()
@click.version_option(version="0.1.0", prog_name="Lucid SDK")
def cli():
    """
    Lucid SDK - A portable software intelligence and developer feedback engine.
    
    Analyze logs, runtime data, and code structure to detect errors, inefficiencies,
    and UX friction, then convert findings into actionable developer feedback.
    """
    pass

# Register commands
cli.add_command(init.init_command)
cli.add_command(ingest.ingest_command)
cli.add_command(analyze.analyze_command)
cli.add_command(report.report_command)
cli.add_command(web_app.web_command)

if __name__ == "__main__":
    cli()

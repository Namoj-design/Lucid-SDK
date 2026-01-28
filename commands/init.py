"""
lucid init command
Initialize Lucid SDK in a project
"""

import click
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm
from pathlib import Path
import os

import config as cfg

console = Console()

@click.command(name="init")
@click.option("--config-file", default=".lucid.json", help="Configuration file name")
@click.option("--force", is_flag=True, help="Overwrite existing configuration")
def init_command(config_file, force):
    """
    Initialize Lucid SDK in the current project.
    
    Auto-detects project type and creates configuration file.
    """
    project_root = os.getcwd()
    config_path = Path(project_root) / config_file
    
    # Check if already initialized
    if config_path.exists() and not force:
        console.print("[yellow]⚠[/yellow] Lucid SDK is already initialized in this project.")
        console.print(f"   Config file: {config_path}")
        console.print("\n   Use --force to reinitialize")
        return
    
    console.print(Panel.fit(
        "[bold blue]Lucid SDK Initialization[/bold blue]\n"
        "Setting up software intelligence and feedback engine...",
        border_style="blue"
    ))
    
    # Detect project
    console.print("\n[cyan]→[/cyan] Detecting project type...")
    detector = cfg.ProjectDetector()
    
    project_name = detector.get_project_name(project_root)
    project_type = detector.detect_project_type(project_root)
    framework = detector.detect_framework(project_root)
    
    console.print(f"   [green]✓[/green] Project: {project_name}")
    console.print(f"   [green]✓[/green] Type: {project_type}")
    if framework:
        console.print(f"   [green]✓[/green] Framework: {framework}")
    
    # Create configuration
    console.print("\n[cyan]→[/cyan] Creating configuration...")
    lucid_config = cfg.create_default_config(project_root)
    
    # Set up data directory
    console.print(f"\n[cyan]→[/cyan] Setting up data directory: {lucid_config.data_directory}")
    data_dir = cfg.ensure_data_directory(lucid_config)
    console.print(f"   [green]✓[/green] Created {data_dir}")
    console.print(f"   [green]✓[/green] Created {data_dir / 'raw'}")
    console.print(f"   [green]✓[/green] Created {data_dir / 'processed'}")
    console.print(f"   [green]✓[/green] Created {data_dir / 'reports'}")
    
    # Save configuration
    lucid_config.save(config_file)
    
    # Success message
    console.print("\n" + "="*60)
    console.print("[bold green]✓ Lucid SDK initialized successfully![/bold green]")
    console.print("="*60)
    console.print("\n[bold]Next steps:[/bold]")
    console.print("  1. Ingest logs:    [cyan]lucid ingest --log-file ./path/to/logs[/cyan]")
    console.print("  2. Run analysis:   [cyan]lucid analyze[/cyan]")
    console.print("  3. View report:    [cyan]lucid report[/cyan]")
    console.print("  4. Launch web UI:  [cyan]lucid web[/cyan]")
    console.print()

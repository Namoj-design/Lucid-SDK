"""
lucid ingest command
Collect and normalize logs, errors, and runtime data
"""

import click
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from pathlib import Path
import os

import config as cfg
from ingestion.storage import DataStore
from ingestion.parsers.json_parser import JSONParser
from ingestion.parsers.plaintext_parser import PlaintextParser

console = Console()

@click.command(name="ingest")
@click.option("--log-file", type=click.Path(exists=True), help="Path to log file")
@click.option("--directory", type=click.Path(exists=True), help="Directory containing log files")
@click.option("--watch", is_flag=True, help="Watch for new log entries (not yet implemented)")
@click.option("--format", type=click.Choice(['auto', 'json', 'plaintext']), default='auto', help="Log format")
def ingest_command(log_file, directory, watch, format):
    """
    Ingest logs and runtime data into Lucid SDK.
    
    Collects, parses, and normalizes data from various sources.
    """
    project_root = os.getcwd()
    
    # Load configuration
    lucid_config = cfg.LucidConfig.load(project_root)
    if not lucid_config:
        console.print("[red]✗[/red] Lucid SDK not initialized. Run [cyan]lucid init[/cyan] first.")
        return
    
    if not log_file and not directory:
        console.print("[red]✗[/red] Please specify --log-file or --directory")
        return
    
    if watch:
        console.print("[yellow]⚠[/yellow] Watch mode not yet implemented")
        return
    
    # Initialize data store
    data_store = DataStore(lucid_config)
    
    # Collect files to ingest
    files_to_ingest = []
    if log_file:
        files_to_ingest.append(Path(log_file))
    elif directory:
        dir_path = Path(directory)
        files_to_ingest.extend(dir_path.glob("*.log"))
        files_to_ingest.extend(dir_path.glob("*.jsonl"))
        files_to_ingest.extend(dir_path.glob("**/*.log"))
    
    if not files_to_ingest:
        console.print("[yellow]⚠[/yellow] No log files found")
        return
    
    console.print(f"[cyan]→[/cyan] Found {len(files_to_ingest)} file(s) to ingest")
    
    # Ingest files
    total_events = 0
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        for file_path in files_to_ingest:
            task = progress.add_task(f"Ingesting {file_path.name}...", total=None)
            
            # Auto-detect format
            parser_format = format
            if format == 'auto':
                if file_path.suffix in ['.json', '.jsonl']:
                    parser_format = 'json'
                else:
                    parser_format = 'plaintext'
            
            # Parse file
            if parser_format == 'json':
                parser = JSONParser()
            else:
                parser = PlaintextParser()
            
            events = parser.parse_file(str(file_path))
            
            # Store events
            for event in events:
                data_store.store_event(event)
            
            total_events += len(events)
            progress.update(task, completed=True)
            console.print(f"   [green]✓[/green] {file_path.name}: {len(events)} events")
    
    console.print(f"\n[bold green]✓ Ingested {total_events} events[/bold green]")
    console.print(f"\nNext: Run [cyan]lucid analyze[/cyan] to process the data")

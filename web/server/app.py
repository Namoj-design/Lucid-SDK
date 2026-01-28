"""
Flask API server for Lucid SDK web interface
"""

import click
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
from pathlib import Path
import os

import config as cfg
from ingestion.storage import DataStore
from analysis.engine import AnalysisEngine
from feedback.generator import FeedbackGenerator
from feedback.reports import generate_report

# Create Flask app
flask_app = Flask(__name__)
CORS(flask_app)

# Global state (loaded when server starts)
lucid_config = None
data_store = None

@flask_app.route('/api/health')
def health():
    """Health check endpoint"""
    return jsonify({'status': 'ok', 'service': 'Lucid SDK API'})

@flask_app.route('/api/config')
def get_config():
    """Get project configuration"""
    if not lucid_config:
        return jsonify({'error': 'Not initialized'}), 400
    
    return jsonify({
        'project_name': lucid_config.project_name,
        'project_type': lucid_config.project_type,
        'project_root': lucid_config.project_root
    })

@flask_app.route('/api/insights')
def get_insights():
    """Get all insights/findings"""
    if not data_store:
        return jsonify({'error': 'Not initialized'}), 400
    
    findings = data_store.get_findings()
    return jsonify({'findings': findings, 'total': len(findings)})

@flask_app.route('/api/insights/<finding_id>')
def get_insight(finding_id):
    """Get specific insight details"""
    if not data_store:
        return jsonify({'error': 'Not initialized'}), 400
    
    findings = data_store.get_findings()
    for finding in findings:
        if finding['id'] == finding_id:
            return jsonify(finding)
    
    return jsonify({'error': 'Not found'}), 404

@flask_app.route('/api/stats')
def get_stats():
    """Get summary statistics"""
    if not data_store:
        return jsonify({'error': 'Not initialized'}), 400
    
    findings = data_store.get_findings()
    events = data_store.get_events(limit=10000)
    
    # Calculate statistics
    by_severity = {}
    by_category = {}
    
    for finding in findings:
        sev = finding['severity']
        cat = finding['category']
        by_severity[sev] = by_severity.get(sev, 0) + 1
        by_category[cat] = by_category.get(cat, 0) + 1
    
    return jsonify({
        'total_findings': len(findings),
        'total_events': len(events),
        'by_severity': by_severity,
        'by_category': by_category
    })

@flask_app.route('/api/feedback')
def get_feedback():
    """Get formatted feedback"""
    if not data_store or not lucid_config:
        return jsonify({'error': 'Not initialized'}), 400
    
    findings = data_store.get_findings()
    
    feedback_gen = FeedbackGenerator(lucid_config)
    feedback_items = feedback_gen.generate_feedback(findings)
    
    # Convert to dicts
    feedback_dicts = [
        {
            'id': item.id,
            'title': item.title,
            'what': item.what,
            'where': item.where,
            'why': item.why,
            'how': item.how,
            'severity': item.severity,
            'confidence': item.confidence,
            'category': item.category,
            'occurrence_count': item.occurrence_count,
            'evidence': item.evidence
        }
        for item in feedback_items
    ]
    
    return jsonify({'feedback': feedback_dicts, 'total': len(feedback_dicts)})

# CLI command for starting the web server
@click.command(name="web")
@click.option("--port", default=5000, help="Port to run server on")
@click.option("--host", default="127.0.0.1", help="Host to bind to")
def web_command(port, host):
    """
    Start the web dashboard server.
    
    Launches a Flask API server and serves the web interface.
    """
    from rich.console import Console
    console = Console()
    
    project_root = os.getcwd()
    
    # Load configuration
    global lucid_config, data_store
    lucid_config = cfg.LucidConfig.load(project_root)
    
    if not lucid_config:
        console.print("[red]✗[/red] Lucid SDK not initialized. Run [cyan]lucid init[/cyan] first.")
        return
    
    # Initialize data store
    data_store = DataStore(lucid_config)
    
    console.print(f"[green]✓[/green] Starting Lucid SDK web server...")
    console.print(f"   Project: {lucid_config.project_name}")
    console.print(f"   URL: http://{host}:{port}")
    console.print(f"\n[dim]Press Ctrl+C to stop[/dim]\n")
    
    # Start server
    flask_app.run(host=host, port=port, debug=False)

"""
Report generators for different output formats
"""

from typing import List, Dict, Any
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.markdown import Markdown
import json

from feedback.generator import FeedbackItem

def generate_report(
    feedback_items: List[FeedbackItem],
    format: str = 'console',
    config: Any = None
) -> str:
    """
    Generate report in specified format
    
    Args:
        feedback_items: List of feedback items
        format: Output format ('console', 'markdown', 'json', 'html')
        config: Lucid configuration
        
    Returns:
        Formatted report string
    """
    if format == 'console':
        return _generate_console_report(feedback_items, config)
    elif format == 'markdown':
        return _generate_markdown_report(feedback_items, config)
    elif format == 'json':
        return _generate_json_report(feedback_items)
    elif format == 'html':
        return _generate_html_report(feedback_items, config)
    else:
        raise ValueError(f"Unknown format: {format}")


def _generate_console_report(feedback_items: List[FeedbackItem], config: Any) -> str:
    """Generate rich console report"""
    console = Console()
    
    # Use console capture to return string
    with console.capture() as capture:
        # Header
        console.print(Panel.fit(
            f"[bold blue]Lucid SDK Analysis Report[/bold blue]\n"
            f"Project: {config.project_name if config else 'Unknown'}\n"
            f"Findings: {len(feedback_items)}",
            border_style="blue"
        ))
        
        # Group by severity
        by_severity = {}
        for item in feedback_items:
            sev = item.severity
            if sev not in by_severity:
                by_severity[sev] = []
            by_severity[sev].append(item)
        
        # Display in order of severity
        severity_order = ['critical', 'high', 'medium', 'low']
        
        for severity in severity_order:
            if severity not in by_severity:
                continue
            
            items = by_severity[severity]
            
            # Severity header
            severity_colors = {
                'critical': 'red',
                'high': 'yellow',
                'medium': 'blue',
                'low': 'dim'
            }
            color = severity_colors.get(severity, 'white')
            
            console.print(f"\n[bold {color}]{severity.upper()} SEVERITY ({len(items)} findings)[/bold {color}]")
            console.print("=" * 80)
            
            for item in items:
                console.print(f"\n[bold]{item.title}[/bold]")
                console.print(f"Category: {item.category} | Confidence: {item.confidence:.0%}")
                console.print(f"\n[cyan]What:[/cyan] {item.what}")
                console.print(f"[cyan]Where:[/cyan] {item.where}")
                console.print(f"[cyan]Why it matters:[/cyan] {item.why}")
                console.print(f"[cyan]How to improve:[/cyan] {item.how}")
                
                if item.evidence:
                    console.print(f"\n[dim]Evidence (first 3):[/dim]")
                    for i, evidence in enumerate(item.evidence[:3], 1):
                        console.print(f"  {i}. {evidence[:100]}")
                
                console.print("-" * 80)
    
    return capture.get()


def _generate_markdown_report(feedback_items: List[FeedbackItem], config: Any) -> str:
    """Generate Markdown report"""
    lines = []
    
    # Header
    lines.append("# Lucid SDK Analysis Report\n")
    if config:
        lines.append(f"**Project:** {config.project_name}\n")
        lines.append(f"**Project Type:** {config.project_type}\n")
    lines.append(f"**Total Findings:** {len(feedback_items)}\n")
    
    # Summary
    lines.append("## Summary\n")
    by_severity = {}
    by_category = {}
    
    for item in feedback_items:
        by_severity[item.severity] = by_severity.get(item.severity, 0) + 1
        by_category[item.category] = by_category.get(item.category, 0) + 1
    
    lines.append("### By Severity\n")
    for sev in ['critical', 'high', 'medium', 'low']:
        if sev in by_severity:
            lines.append(f"- **{sev.title()}:** {by_severity[sev]}\n")
    
    lines.append("\n### By Category\n")
    for cat, count in by_category.items():
        lines.append(f"- **{cat.title()}:** {count}\n")
    
    # Detailed findings
    lines.append("\n## Detailed Findings\n")
    
    # Group by severity
    severity_order = ['critical', 'high', 'medium', 'low']
    grouped = {sev: [] for sev in severity_order}
    
    for item in feedback_items:
        if item.severity in grouped:
            grouped[item.severity].append(item)
    
    for severity in severity_order:
        items = grouped.get(severity, [])
        if not items:
            continue
        
        lines.append(f"\n### {severity.upper()} Severity\n")
        
        for i, item in enumerate(items, 1):
            lines.append(f"\n#### {i}. {item.title}\n")
            lines.append(f"**Category:** {item.category} | **Confidence:** {item.confidence:.0%} | **Occurrences:** {item.occurrence_count}\n")
            lines.append(f"\n**What is happening:**\n{item.what}\n")
            lines.append(f"\n**Where:**\n{item.where}\n")
            lines.append(f"\n**Why it matters:**\n{item.why}\n")
            lines.append(f"\n**How to improve:**\n{item.how}\n")
            
            if item.evidence:
                lines.append(f"\n**Evidence:**\n")
                for j, evidence in enumerate(item.evidence[:3], 1):
                    lines.append(f"{j}. `{evidence[:100]}`\n")
            
            lines.append("\n---\n")
    
    return ''.join(lines)


def _generate_json_report(feedback_items: List[FeedbackItem]) -> str:
    """Generate JSON report"""
    data = {
        'findings': [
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
                'evidence': item.evidence,
                'metadata': item.metadata
            }
            for item in feedback_items
        ],
        'summary': {
            'total': len(feedback_items),
            'by_severity': {},
            'by_category': {}
        }
    }
    
    # Calculate summary
    for item in feedback_items:
        sev = item.severity
        cat = item.category
        data['summary']['by_severity'][sev] = data['summary']['by_severity'].get(sev, 0) + 1
        data['summary']['by_category'][cat] = data['summary']['by_category'].get(cat, 0) + 1
    
    return json.dumps(data, indent=2)


def _generate_html_report(feedback_items: List[FeedbackItem], config: Any) -> str:
    """Generate HTML report"""
    # Basic HTML template
    html = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Lucid SDK Analysis Report</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background: #f5f5f5;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
        }}
        .finding {{
            background: white;
            padding: 20px;
            margin-bottom: 20px;
            border-radius: 8px;
            border-left: 4px solid #ccc;
        }}
        .finding.critical {{ border-left-color: #e53e3e; }}
        .finding.high {{ border-left-color: #dd6b20; }}
        .finding.medium {{ border-left-color: #3182ce; }}
        .finding.low {{ border-left-color: #718096; }}
        .finding-title {{ font-size: 1.2em; font-weight: bold; margin-bottom: 10px; }}
        .finding-meta {{ color: #666; font-size: 0.9em; margin-bottom: 15px; }}
        .section {{ margin: 15px 0; }}
        .section-title {{ font-weight: bold; color: #3182ce; }}
        .evidence {{ background: #f7fafc; padding: 10px; border-radius: 4px; font-family: monospace; font-size: 0.85em; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>Lucid SDK Analysis Report</h1>
        <p>Project: {project_name}</p>
        <p>Total Findings: {total_findings}</p>
    </div>
    
    {findings_html}
</body>
</html>
"""
    
    findings_html = ""
    for item in feedback_items:
        findings_html += f"""
    <div class="finding {item.severity}">
        <div class="finding-title">{item.title}</div>
        <div class="finding-meta">
            Category: {item.category} | Confidence: {item.confidence:.0%} | Occurrences: {item.occurrence_count}
        </div>
        <div class="section">
            <div class="section-title">What:</div>
            <p>{item.what}</p>
        </div>
        <div class="section">
            <div class="section-title">Where:</div>
            <p>{item.where}</p>
        </div>
        <div class="section">
            <div class="section-title">Why it matters:</div>
            <p>{item.why}</p>
        </div>
        <div class="section">
            <div class="section-title">How to improve:</div>
            <p>{item.how}</p>
        </div>
    </div>
"""
    
    return html.format(
        project_name=config.project_name if config else 'Unknown',
        total_findings=len(feedback_items),
        findings_html=findings_html
    )

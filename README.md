# Lucid SDK

> A portable, CLI-based software intelligence and developer feedback engine

Lucid SDK analyzes any software project's logs, runtime data, and code structure to detect errors, inefficiencies, and UX friction, then converts findings into actionable developer feedback.

## 🎯 Key Features

- **Portable & Non-Invasive**: Works as a standalone tool without modifying your application code
- **Framework-Agnostic**: Analyzes web apps, backend services, or full-stack systems
- **Rule-Based Intelligence**: Deterministic analysis with explainable reasoning
- **Developer-Centric Feedback**: Converts raw data into human-readable recommendations
- **Optional AI Enhancement**: Leverages OpenAI for advanced recommendations (optional)
- **Web Dashboard**: Visualize insights in a clean, developer-focused interface

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/Namoj-design/Lucid-SDK.git
cd Lucid-SDK

# Install dependencies
pip install -e .

# Verify installation
lucid --version
```

### Basic Usage

```bash
# Initialize Lucid in your project
cd /path/to/your/project
lucid init

# Ingest logs and runtime data
lucid ingest --log-file ./logs/app.log

# Run analysis
lucid analyze

# Generate feedback report
lucid report --format markdown --output ./lucid-report.md
```

### Web UI

```bash
# Start the web server
lucid web --port 8080

# Open http://localhost:8080 in your browser
```

## 📋 Commands

### `lucid init`
Initialize Lucid SDK in a project. Auto-detects project type and creates configuration.

```bash
lucid init [--config-file .lucid.json]
```

### `lucid ingest`
Collect and normalize logs, errors, and runtime data.

```bash
lucid ingest --log-file <path>           # Ingest from log file
lucid ingest --directory <path>          # Ingest all logs in directory
lucid ingest --watch                     # Watch for new log entries
```

### `lucid analyze`
Run intelligence engine and generate insights.

```bash
lucid analyze                            # Run all analyzers
lucid analyze --use-ai                   # Include AI recommendations
lucid analyze --rules error,performance  # Run specific analyzers
```

### `lucid report`
Generate human-readable feedback reports.

```bash
lucid report --format markdown           # Markdown report
lucid report --format json               # Machine-readable JSON
lucid report --format html               # Standalone HTML report
lucid report --output ./report.md        # Save to file
```

### `lucid web`
Start the web dashboard.

```bash
lucid web --port 8080                    # Custom port (default: 5000)
lucid web --host 0.0.0.0                 # Bind to all interfaces
```

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        Lucid SDK                            │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────────┐      ┌──────────────┐      ┌──────────┐ │
│  │   CLI Tool   │──────│  Ingestion   │──────│ Storage  │ │
│  │              │      │   Parsers    │      │ (SQLite) │ │
│  └──────────────┘      └──────────────┘      └──────────┘ │
│         │                                                   │
│         │              ┌──────────────────────────────┐    │
│         ├──────────────│  Analysis Engine (Rules)     │    │
│         │              │  • Error Clustering          │    │
│         │              │  • Performance Analysis      │    │
│         │              │  • UX Friction Detection     │    │
│         │              │  • Code Analysis             │    │
│         │              └──────────────────────────────┘    │
│         │                         │                         │
│         │              ┌──────────┴───────────┐            │
│         │              │                      │            │
│         │         ┌────▼─────┐         ┌─────▼─────┐      │
│         ├─────────│ Feedback │         │  OpenAI   │      │
│         │         │Generator │         │  (Optional)│      │
│         │         └──────────┘         └───────────┘      │
│         │                                                   │
│         │              ┌──────────────┐                    │
│         └──────────────│   Web UI     │                    │
│                        │  Dashboard   │                    │
│                        └──────────────┘                    │
└─────────────────────────────────────────────────────────────┘
```

## 🧠 Intelligence Engine

Lucid SDK uses **deterministic, rule-based analysis** to ensure all findings are:
- **Explainable**: Every insight has a clear reasoning chain
- **Reproducible**: Same data always produces same results
- **Confidence-scored**: Each finding includes a confidence level
- **Actionable**: Feedback includes specific improvement suggestions

### Analysis Rules

1. **Error Clustering**: Groups similar errors, identifies patterns
2. **Performance Analysis**: Detects bottlenecks and slow operations
3. **UX Friction**: Identifies abandonment patterns and inefficient flows
4. **Code Analysis**: Static analysis of complexity and error density

## 🔐 Privacy & Security

- **PII Removal**: Automatically redacts emails, IPs, API keys, and sensitive data
- **Local Processing**: All analysis runs locally; no data leaves your machine
- **Optional AI**: OpenAI integration is opt-in and requires explicit API key

## 🎨 Web Dashboard

The web interface provides a clean, developer-focused view of insights:
- Ranked list of issues and opportunities
- Detailed explanations with context
- Affected files and routes
- Severity and confidence indicators
- Export functionality

No unnecessary charts or vanity metrics—just actionable feedback.

## 🤝 Contributing

Contributions are welcome! This is an open-source project aimed at helping developers build better software.

## 📄 License

MIT License - see LICENSE file for details

## 🔮 Roadmap

- [ ] Additional log format parsers
- [ ] Integration with CI/CD pipelines
- [ ] Plugin system for custom analyzers
- [ ] Real-time monitoring mode
- [ ] Team collaboration features
- [ ] IDE extensions

## 📞 Support

For issues, questions, or feature requests, please open an issue on GitHub.

---

**Built with ❤️ for developers who care about software quality**

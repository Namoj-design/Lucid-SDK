"""
Configuration management for Lucid SDK
Handles project detection, settings persistence, and default configurations
"""

import json
import os
from pathlib import Path
from typing import Dict, Optional, Any
from dataclasses import dataclass, asdict
from rich.console import Console

console = Console()

@dataclass
class LucidConfig:
    """Lucid SDK configuration"""
    project_name: str
    project_type: str  # 'frontend', 'backend', 'fullstack', 'unknown'
    project_root: str
    data_directory: str = ".lucid"
    log_patterns: list = None
    exclude_patterns: list = None
    ai_enabled: bool = False
    openai_api_key: Optional[str] = None
    
    def __post_init__(self):
        if self.log_patterns is None:
            self.log_patterns = ["*.log", "logs/**/*.log", "*.jsonl"]
        if self.exclude_patterns is None:
            self.exclude_patterns = ["node_modules/**", "venv/**", ".git/**"]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert config to dictionary"""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'LucidConfig':
        """Create config from dictionary"""
        return cls(**data)
    
    def save(self, config_path: str = ".lucid.json"):
        """Save configuration to file"""
        config_file = Path(self.project_root) / config_path
        with open(config_file, 'w') as f:
            json.dump(self.to_dict(), f, indent=2)
        console.print(f"[green]✓[/green] Configuration saved to {config_file}")
    
    @classmethod
    def load(cls, project_root: str = ".", config_path: str = ".lucid.json") -> Optional['LucidConfig']:
        """Load configuration from file"""
        config_file = Path(project_root) / config_path
        if not config_file.exists():
            return None
        
        with open(config_file, 'r') as f:
            data = json.load(f)
        return cls.from_dict(data)


class ProjectDetector:
    """Detect project type and characteristics"""
    
    @staticmethod
    def detect_project_type(project_root: str) -> str:
        """
        Auto-detect project type based on file patterns
        Returns: 'frontend', 'backend', 'fullstack', or 'unknown'
        """
        root = Path(project_root)
        
        # Check for common frontend indicators
        frontend_indicators = [
            "package.json",
            "src/App.jsx",
            "src/App.tsx",
            "src/App.vue",
            "public/index.html",
            "vite.config.js",
            "webpack.config.js"
        ]
        
        # Check for common backend indicators
        backend_indicators = [
            "requirements.txt",
            "Pipfile",
            "go.mod",
            "pom.xml",
            "build.gradle",
            "Cargo.toml",
            "package.json"  # Can be backend (Node.js)
        ]
        
        has_frontend = any((root / indicator).exists() for indicator in frontend_indicators)
        has_backend = any((root / indicator).exists() for indicator in backend_indicators)
        
        if has_frontend and has_backend:
            return "fullstack"
        elif has_frontend:
            return "frontend"
        elif has_backend:
            return "backend"
        else:
            return "unknown"
    
    @staticmethod
    def get_project_name(project_root: str) -> str:
        """Extract project name from directory or package files"""
        root = Path(project_root)
        
        # Try package.json
        package_json = root / "package.json"
        if package_json.exists():
            with open(package_json) as f:
                data = json.load(f)
                return data.get("name", root.name)
        
        # Try pyproject.toml or setup.py
        # ... additional checks can be added
        
        # Default to directory name
        return root.name
    
    @staticmethod
    def detect_framework(project_root: str) -> Optional[str]:
        """Detect framework or runtime (React, Vue, Django, Flask, etc.)"""
        root = Path(project_root)
        
        # Check package.json dependencies
        package_json = root / "package.json"
        if package_json.exists():
            with open(package_json) as f:
                data = json.load(f)
                deps = {**data.get("dependencies", {}), **data.get("devDependencies", {})}
                
                if "react" in deps:
                    return "React"
                elif "vue" in deps:
                    return "Vue"
                elif "angular" in deps:
                    return "Angular"
                elif "next" in deps:
                    return "Next.js"
                elif "express" in deps:
                    return "Express"
        
        # Check Python requirements
        requirements = root / "requirements.txt"
        if requirements.exists():
            content = requirements.read_text().lower()
            if "django" in content:
                return "Django"
            elif "flask" in content:
                return "Flask"
            elif "fastapi" in content:
                return "FastAPI"
        
        return None


def create_default_config(project_root: str = ".") -> LucidConfig:
    """Create a default configuration for a project"""
    detector = ProjectDetector()
    
    project_name = detector.get_project_name(project_root)
    project_type = detector.detect_project_type(project_root)
    
    config = LucidConfig(
        project_name=project_name,
        project_type=project_type,
        project_root=str(Path(project_root).resolve())
    )
    
    return config


def ensure_data_directory(config: LucidConfig):
    """Ensure data directory exists"""
    data_dir = Path(config.project_root) / config.data_directory
    data_dir.mkdir(exist_ok=True, parents=True)
    
    # Create subdirectories
    (data_dir / "raw").mkdir(exist_ok=True)
    (data_dir / "processed").mkdir(exist_ok=True)
    (data_dir / "reports").mkdir(exist_ok=True)
    
    return data_dir

"""Configuration for the Probabilistic TDD Multi-Agent System."""

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


def load_env_file(env_path: Optional[str] = None) -> None:
    """Lightweight .env file loader (no external dependencies required)."""
    p = Path(env_path) if env_path else Path(__file__).resolve().parent.parent / ".env"
    if p.exists():
        try:
            with open(p, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line:
                        k, v = line.split("=", 1)
                        k, v = k.strip(), v.strip().strip('"').strip("'")
                        if k not in os.environ:
                            os.environ[k] = v
        except Exception:
            pass


# Automatically load .env if present
load_env_file()


@dataclass
class SystemConfig:
    """Global configuration settings for agents, pipeline, and providers."""

    # LLM Provider settings ("offline", "ollama", "groq", "gemini", "openrouter", "huggingface")
    provider: str = field(
        default_factory=lambda: os.getenv("TDD_PROVIDER", "offline")
    )

    # Local / Free LLM endpoints & keys
    ollama_base_url: str = field(
        default_factory=lambda: os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    )
    ollama_model: str = field(
        default_factory=lambda: os.getenv("OLLAMA_MODEL", "llama3")
    )

    groq_api_key: Optional[str] = field(
        default_factory=lambda: os.getenv("GROQ_API_KEY")
    )
    groq_model: str = field(
        default_factory=lambda: os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    )

    gemini_api_key: Optional[str] = field(
        default_factory=lambda: os.getenv("GEMINI_API_KEY")
    )
    gemini_model: str = field(
        default_factory=lambda: os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
    )

    openrouter_api_key: Optional[str] = field(
        default_factory=lambda: os.getenv("OPENROUTER_API_KEY")
    )
    openrouter_model: str = field(
        default_factory=lambda: os.getenv("OPENROUTER_MODEL", "deepseek/deepseek-chat:free")
    )

    huggingface_api_key: Optional[str] = field(
        default_factory=lambda: os.getenv("HUGGINGFACE_API_KEY")
    )
    huggingface_model: str = field(
        default_factory=lambda: os.getenv("HUGGINGFACE_MODEL", "mistralai/Mistral-7B-Instruct-v0.3")
    )

    # Probabilistic hyperparameters
    temperature: float = 0.7
    top_p: float = 0.95
    n_candidates: int = 2
    random_seed: Optional[int] = 42

    # Pipeline & Batching
    batch_size: int = 2
    max_queue_size: int = 10
    max_retries: int = 3
    review_pass_threshold: float = 0.75
    execution_timeout_seconds: float = 15.0

    # Project output directory
    output_dir: str = "./generated_project"
    verbose: bool = True

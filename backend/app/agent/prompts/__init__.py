from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

PROMPTS_DIR = Path(__file__).resolve().parent


@lru_cache(maxsize=32)
def load_prompt(prompt_name: str, version: str = "v1") -> dict[str, Any]:
    """Load a versioned YAML prompt definition from app/agent/prompts/<prompt_name>/<version>.yaml."""
    prompt_path = PROMPTS_DIR / prompt_name / f"{version}.yaml"
    if not prompt_path.exists():
        raise FileNotFoundError(f"Prompt file not found: {prompt_path}")

    with prompt_path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    if not isinstance(data, dict) or "system_prompt" not in data:
        raise ValueError(f"Invalid prompt file format: {prompt_path}")

    return data

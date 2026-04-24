from pathlib import Path
from typing import Any, Dict

import yaml


def load_settings(path: Path) -> Dict[str, Any]:
    """加载 YAML 配置。

    这里使用简单的 dict，而不是过度复杂的配置系统，方便面试讲解。
    """
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {path}")
    with path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    return data


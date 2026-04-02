import yaml
from pathlib import Path

_config = None


def load_config(path: str = "config.yaml") -> dict:
    global _config
    if _config is None:
        config_path = Path(path)
        if not config_path.exists():
            raise FileNotFoundError(f"Config file not found: {config_path.resolve()}")
        with open(config_path) as f:
            _config = yaml.safe_load(f)
    return _config


def get(section: str, key: str = None, default=None):
    cfg = load_config()
    if key is None:
        return cfg.get(section, default)
    return cfg.get(section, {}).get(key, default)

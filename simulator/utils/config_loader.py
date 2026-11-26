from pathlib import Path
import yaml

CONFIG_DIR = (
    Path(__file__).resolve().parent.parent
    / "config"
)

def load_config(filename: str):
    """
    Load a YAML configuration file from simulator/config.
    """
    path = CONFIG_DIR / filename

    with open(path, "r", encoding="utf-8") as file:
        return yaml.safe_load(file)
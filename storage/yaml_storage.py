import yaml
from models.config import StandConfig


def load_from_file(path: str) -> StandConfig:
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if data is None:
        return StandConfig()
    return StandConfig.from_dict(data)


def save_to_file(config: StandConfig, path: str) -> None:
    data = config.to_dict()
    with open(path, "w", encoding="utf-8") as f:
        yaml.dump(data, f, default_flow_style=False, allow_unicode=True, sort_keys=False)


def load_from_string(yaml_str: str) -> StandConfig:
    data = yaml.safe_load(yaml_str)
    if data is None:
        return StandConfig()
    return StandConfig.from_dict(data)


def save_to_string(config: StandConfig) -> str:
    data = config.to_dict()
    return yaml.dump(data, default_flow_style=False, allow_unicode=True, sort_keys=False)

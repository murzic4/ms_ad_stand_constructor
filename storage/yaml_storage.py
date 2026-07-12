import yaml
from models.config import StandConfig


class StorageError(Exception):
    def __init__(self, message: str, original: Exception | None = None):
        super().__init__(message)
        self.original = original


def load_from_file(path: str) -> StandConfig:
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
    except FileNotFoundError:
        raise StorageError(f"Файл не найден: {path}")
    except PermissionError:
        raise StorageError(f"Нет прав на чтение файла: {path}")
    except yaml.YAMLError as e:
        raise StorageError(f"Ошибка синтаксиса YAML в файле {path}", e)
    except OSError as e:
        raise StorageError(f"Ошибка чтения файла {path}: {e}", e)

    if data is None:
        return StandConfig()

    try:
        return StandConfig.from_dict(data)
    except Exception as e:
        raise StorageError(f"Ошибка структуры данных в файле {path}: {e}", e)


def save_to_file(config: StandConfig, path: str) -> None:
    data = config.to_dict()
    try:
        with open(path, "w", encoding="utf-8") as f:
            yaml.dump(data, f, default_flow_style=False, allow_unicode=True, sort_keys=False)
    except PermissionError:
        raise StorageError(f"Нет прав на запись в файл: {path}")
    except OSError as e:
        raise StorageError(f"Ошибка записи в файл {path}: {e}", e)


def load_from_string(yaml_str: str) -> StandConfig:
    try:
        data = yaml.safe_load(yaml_str)
    except yaml.YAMLError as e:
        raise StorageError("Ошибка синтаксиса YAML в строке", e)

    if data is None:
        return StandConfig()

    try:
        return StandConfig.from_dict(data)
    except Exception as e:
        raise StorageError(f"Ошибка структуры данных: {e}", e)


def save_to_string(config: StandConfig) -> str:
    data = config.to_dict()
    return yaml.dump(data, default_flow_style=False, allow_unicode=True, sort_keys=False)

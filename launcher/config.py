"""
Preferências do usuário persistidas em JSON.
Guarda o nickname, a versão favorita e o modloader padrão.
"""

import json
import os

MINECRAFT_DIR = os.path.expanduser("~/.minecraft")
CONFIG_PATH = os.path.join(MINECRAFT_DIR, "meulauncher.json")

DEFAULT_NICKNAME = "tioash"
DEFAULT_LOADER = "vanilla"
LOADERS = ("vanilla", "fabric", "forge")
LOADER_LABELS = {
    "vanilla": "Vanilla",
    "fabric": "Fabric",
    "forge": "Forge",
}


def _default_config() -> dict:
    return {
        "nickname": DEFAULT_NICKNAME,
        "favorite_version": None,
        "favorite_loader": DEFAULT_LOADER,
    }


def load_config() -> dict:
    """Carrega as preferências; usa os padrões se o arquivo não existir ou falhar."""
    config = _default_config()
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as file:
            saved = json.load(file)
    except (OSError, ValueError):
        return config

    if not isinstance(saved, dict):
        return config

    nickname = saved.get("nickname")
    if isinstance(nickname, str) and nickname.strip():
        config["nickname"] = nickname.strip()

    favorite_version = saved.get("favorite_version")
    if isinstance(favorite_version, str) and favorite_version.strip():
        config["favorite_version"] = favorite_version.strip()

    favorite_loader = saved.get("favorite_loader")
    if favorite_loader in LOADERS:
        config["favorite_loader"] = favorite_loader

    return config


def save_config(config: dict) -> None:
    """Grava as preferências de forma atômica."""
    os.makedirs(MINECRAFT_DIR, exist_ok=True)
    temp_path = CONFIG_PATH + ".tmp"
    with open(temp_path, "w", encoding="utf-8") as file:
        json.dump(config, file, indent=2, ensure_ascii=False)
    os.replace(temp_path, CONFIG_PATH)


def get_nickname() -> str:
    return load_config()["nickname"]


def save_nickname(nickname: str) -> dict:
    config = load_config()
    nickname = (nickname or "").strip() or DEFAULT_NICKNAME
    config["nickname"] = nickname
    save_config(config)
    return config


def get_favorite() -> tuple[str | None, str]:
    config = load_config()
    return config["favorite_version"], config["favorite_loader"]


def save_favorite(version: str, loader: str) -> dict:
    config = load_config()
    config["favorite_version"] = version
    config["favorite_loader"] = loader if loader in LOADERS else DEFAULT_LOADER
    save_config(config)
    return config

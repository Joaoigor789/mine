"""
Gerenciamento de versões do Minecraft:
- Listar versões disponíveis
- Listar versões instaladas
- Instalar uma versão
- Verificar se uma versão já está instalada
"""

import os
import minecraft_launcher_lib

MINECRAFT_DIR = os.path.expanduser("~/.minecraft")


def get_available_versions(only_release: bool = True):
    """
    Retorna lista de versões disponíveis para download.
    only_release=True filtra apenas releases (sem snapshots).
    """
    versions = minecraft_launcher_lib.utils.get_available_versions(MINECRAFT_DIR)
    if only_release:
        versions = [v for v in versions if v.get("type") == "release"]
    return versions


def get_installed_versions():
    """Retorna lista de IDs das versões já instaladas."""
    installed = minecraft_launcher_lib.utils.get_installed_versions(MINECRAFT_DIR)
    return [version["id"] for version in installed]


def is_installed(version_id: str) -> bool:
    """Verifica se uma versão específica já está instalada."""
    return version_id in get_installed_versions()


def get_installed_fabric_version(minecraft_version: str) -> str | None:
    """Retorna o perfil Fabric instalado mais recente para uma versão do Minecraft."""
    installed = minecraft_launcher_lib.utils.get_installed_versions(MINECRAFT_DIR)
    profiles = [
        version for version in installed
        if version["id"].startswith("fabric-loader-")
        and version["id"].endswith(f"-{minecraft_version}")
    ]
    if not profiles:
        return None
    latest = max(profiles, key=lambda version: version["releaseTime"])
    return latest["id"]


def get_installed_forge_version(minecraft_version: str) -> str | None:
    """Retorna o perfil Forge instalado mais recente para uma versão do Minecraft."""
    installed = minecraft_launcher_lib.utils.get_installed_versions(MINECRAFT_DIR)
    prefix = f"{minecraft_version}-forge-"
    profiles = [
        version for version in installed
        if version["id"].startswith(prefix)
    ]
    if not profiles:
        return None
    latest = max(profiles, key=lambda version: version["releaseTime"])
    return latest["id"]


def _ensure_java(version_id: str, callback: dict | None = None) -> str:
    """Garante o Java necessário para a versão (baixa o runtime se precisar)."""
    from .launcher_core import ensure_java_for_version

    return ensure_java_for_version(version_id, callback=callback)


def install_version(version_id: str, callback: dict | None = None):
    """
    Instala uma versão do Minecraft.
    callback: dict com chaves 'setStatus', 'setProgress', 'setMax'.
    """
    if callback is None:
        callback = {
            "setStatus": lambda x: print(f"[status] {x}"),
            "setProgress": lambda x: None,
            "setMax": lambda x: None,
        }
    minecraft_launcher_lib.install.install_minecraft_version(
        version_id, MINECRAFT_DIR, callback=callback
    )
    _ensure_java(version_id, callback)


def install_fabric(version_id: str, callback: dict | None = None) -> str:
    """Instala Fabric para uma versão do Minecraft e retorna o ID do perfil."""
    try:
        from minecraft_launcher_lib import mod_loader
    except ModuleNotFoundError as error:
        if error.name != "minecraft_launcher_lib.mod_loader":
            raise
        from minecraft_launcher_lib import fabric

        fabric.install_fabric(
            version_id, MINECRAFT_DIR, callback=callback
        )
        installed_version = get_installed_fabric_version(version_id)
        if installed_version is None:
            raise RuntimeError(f"Fabric não foi instalado para {version_id}.")
        _ensure_java(version_id, callback)
        return installed_version

    installed_version = mod_loader.get_mod_loader("fabric").install(
        version_id, MINECRAFT_DIR, callback=callback
    )
    _ensure_java(version_id, callback)
    return installed_version


def install_forge(version_id: str, callback: dict | None = None) -> str:
    """Instala Forge para uma versão do Minecraft e retorna o ID do perfil."""
    try:
        from minecraft_launcher_lib import mod_loader
    except ModuleNotFoundError as error:
        if error.name != "minecraft_launcher_lib.mod_loader":
            raise
        from minecraft_launcher_lib import forge

        if callback is None:
            callback = {}
        forge.install_forge(
            version_id, MINECRAFT_DIR, callback=callback
        )
        installed_version = get_installed_forge_version(version_id)
        if installed_version is None:
            raise RuntimeError(f"Forge não foi instalado para {version_id}.")
        _ensure_java(version_id, callback)
        return installed_version

    java = _ensure_java(version_id, callback)

    return mod_loader.get_mod_loader("forge").install(
        version_id, MINECRAFT_DIR, callback=callback, java=java
    )


def get_latest_release() -> str | None:
    """Retorna o ID da versão release mais recente."""
    try:
        return minecraft_launcher_lib.utils.get_latest_version()["release"]
    except Exception:
        return None
"""
Gerenciamento da pasta de mods do Minecraft:
- Listar os arquivos presentes em ~/.minecraft/mods
- Copiar novos mods para a pasta
- Garantir que a pasta exista antes de abrir/adicionar
"""

import os
import shutil

MINECRAFT_DIR = os.path.expanduser("~/.minecraft")
MODS_DIR = os.path.join(MINECRAFT_DIR, "mods")


def get_mods_dir() -> str:
    """Retorna o caminho da pasta de mods."""
    return MODS_DIR


def ensure_mods_dir() -> str:
    """Cria a pasta de mods (se necessário) e retorna o caminho."""
    os.makedirs(MODS_DIR, exist_ok=True)
    return MODS_DIR


def list_mods() -> list[dict]:
    """Lista os arquivos da pasta de mods ordenados por nome."""
    if not os.path.isdir(MODS_DIR):
        return []

    entries: list[dict] = []
    with os.scandir(MODS_DIR) as scanner:
        for entry in sorted(scanner, key=lambda item: item.name.lower()):
            try:
                if not entry.is_file():
                    continue
                size = entry.stat().st_size
            except OSError:
                continue
            entries.append(
                {
                    "name": entry.name,
                    "path": entry.path,
                    "size": size,
                }
            )
    return entries


def find_conflicts(paths: list[str]) -> list[str]:
    """Retorna os nomes de arquivos que já existem na pasta de mods."""
    conflicts: list[str] = []
    for path in paths:
        name = os.path.basename(path)
        if name and os.path.exists(os.path.join(MODS_DIR, name)):
            conflicts.append(name)
    return conflicts


def add_mods(paths: list[str], overwrite: bool = False) -> list[str]:
    """
    Copia os arquivos informados para a pasta de mods.
    Retorna os nomes dos arquivos copiados. Se um arquivo já existir e
    overwrite for False, levanta FileExistsError com o nome do arquivo.
    """
    ensure_mods_dir()
    copied: list[str] = []
    for source in paths:
        if not os.path.isfile(source):
            continue
        name = os.path.basename(source)
        destination = os.path.join(MODS_DIR, name)
        if os.path.abspath(source) == os.path.abspath(destination):
            continue
        if os.path.exists(destination) and not overwrite:
            raise FileExistsError(f"{name} já existe na pasta de mods.")
        shutil.copy2(source, destination)
        copied.append(name)
    return copied

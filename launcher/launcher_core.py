import re
import shutil
import os
import platform
import subprocess
import minecraft_launcher_lib
from minecraft_launcher_lib import java_utils, runtime

from . import auth

MINECRAFT_DIR = os.path.expanduser("~/.minecraft")
IS_WINDOWS = platform.system() == "Windows"
JAVA_EXE = "java.exe" if IS_WINDOWS else "java"
_JAVA_MAJOR_CACHE: dict[str, int | None] = {}


def _java_in_dir(directory: str) -> str | None:
    candidate = os.path.join(directory, "bin", JAVA_EXE)
    return candidate if os.path.isfile(candidate) else None


def _additional_java_dirs() -> list[str]:
    if not IS_WINDOWS:
        return []
    return [
        r"C:\Program Files\Eclipse Adoptium",
        r"C:\Program Files\AdoptOpenJDK",
        r"C:\Program Files\Microsoft",
        r"C:\Program Files\Amazon Corretto",
        r"C:\Program Files\BellSoft",
        r"C:\Program Files\Zulu",
        r"C:\Program Files\Semeru",
        r"C:\Program Files\OpenJDK",
        r"C:\Program Files (x86)\Eclipse Adoptium",
        os.path.expandvars(r"%LOCALAPPDATA%\Programs\Eclipse Adoptium"),
        os.path.expandvars(r"%LOCALAPPDATA%\Programs\AdoptOpenJDK"),
    ]


def _find_java_install_dirs() -> list[str]:
    try:
        return java_utils.find_system_java_versions(_additional_java_dirs())
    except Exception:
        return []


def _find_java_in_common_dirs() -> str | None:
    """Procura Java nas pastas usuais de instalação do sistema."""
    for install_dir in _find_java_install_dirs():
        java_path = _java_in_dir(install_dir)
        if java_path:
            return java_path
    return None


def _find_bundled_java() -> str | None:
    """Procura um runtime Java baixado pelo launcher oficial do Minecraft."""
    try:
        jvm_runtimes = runtime.get_installed_jvm_runtimes(MINECRAFT_DIR)
    except Exception:
        return None
    for jvm in jvm_runtimes:
        java_path = runtime.get_executable_path(jvm, MINECRAFT_DIR)
        if java_path and os.path.isfile(java_path):
            return java_path
    return None


def find_java() -> str | None:
    """Retorna o caminho do executável do Java, ou None se não encontrado."""
    java_path = shutil.which("java")
    if java_path:
        return java_path

    java_home = os.environ.get("JAVA_HOME")
    if java_home:
        java_path = _java_in_dir(java_home)
        if java_path:
            return java_path

    return _find_java_in_common_dirs() or _find_bundled_java()


def check_java() -> bool:
    """Verifica se uma instalação de Java foi encontrada."""
    return find_java() is not None


def _java_not_found_message() -> str:
    if IS_WINDOWS:
        return (
            "Java não encontrado. Instale o Java 17 ou 21 "
            "(recomendado: Adoptium Temurin - https://adoptium.net) "
            "marcando a opção de adicionar ao PATH, ou defina a variável JAVA_HOME."
        )
    return (
        "Java não encontrado no PATH. Instala com:\n"
        "  sudo apt install openjdk-17-jre -y"
    )


def _get_java_major_version(java_path: str) -> int | None:
    """Retorna a versão principal do Java (ex: 8, 17, 21) ou None."""
    if java_path in _JAVA_MAJOR_CACHE:
        return _JAVA_MAJOR_CACHE[java_path]

    major: int | None = None
    try:
        result = subprocess.run(
            [java_path, "-version"],
            capture_output=True,
            text=True,
            timeout=15,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        output = (result.stderr or "") + (result.stdout or "")
        match = re.search(r'version "([^"]+)"', output)
        if match:
            parts = match.group(1).split(".")
            if parts[0] == "1" and len(parts) > 1:
                number = re.match(r"\d+", parts[1])
                if number:
                    major = int(number.group())
            else:
                number = re.match(r"\d+", parts[0])
                if number:
                    major = int(number.group())
    except Exception:
        major = None

    _JAVA_MAJOR_CACHE[java_path] = major
    return major


def _java_candidates() -> list[str]:
    """Lista executáveis de Java encontrados no sistema e nos runtimes da Mojang."""
    candidates: list[str] = []

    def add(java_path: str | None):
        if java_path and os.path.isfile(java_path) and java_path not in candidates:
            candidates.append(java_path)

    add(shutil.which("java"))
    java_home = os.environ.get("JAVA_HOME")
    if java_home:
        add(_java_in_dir(java_home))
    for install_dir in _find_java_install_dirs():
        add(_java_in_dir(install_dir))
    try:
        for jvm in runtime.get_installed_jvm_runtimes(MINECRAFT_DIR):
            add(runtime.get_executable_path(jvm, MINECRAFT_DIR))
    except Exception:
        pass
    return candidates


def _set_callback_status(callback: dict | None, message: str):
    if callback:
        setter = callback.get("setStatus")
        if setter is not None:
            setter(message)


def ensure_java_for_version(version_id: str, callback: dict | None = None) -> str:
    """
    Garante um Java compatível com a versão do Minecraft informada.
    Se não houver nenhum instalado, baixa e instala o runtime oficial da Mojang.
    Retorna o caminho do executável do Java.
    """
    info = None
    try:
        info = runtime.get_version_runtime_information(version_id, MINECRAFT_DIR)
    except Exception:
        info = None

    if info is None:
        java_path = find_java()
        if java_path:
            return java_path
        raise RuntimeError(_java_not_found_message())

    component = info["name"]
    required_major = info["javaMajorVersion"]

    bundled = runtime.get_executable_path(component, MINECRAFT_DIR)
    if bundled and os.path.isfile(bundled):
        return bundled

    for java_path in _java_candidates():
        if _get_java_major_version(java_path) == required_major:
            return java_path

    _set_callback_status(
        callback,
        f"Java {required_major} não encontrado. Baixando runtime {component}...",
    )
    try:
        runtime.install_jvm_runtime(component, MINECRAFT_DIR, callback=callback)
    except Exception as error:
        raise RuntimeError(
            f"Não foi possível baixar o Java {required_major} ({component}): {error}\n"
            + _java_not_found_message()
        ) from error

    java_path = runtime.get_executable_path(component, MINECRAFT_DIR)
    if java_path is None or not os.path.isfile(java_path):
        raise RuntimeError(
            f"O Java {required_major} foi baixado, mas não foi encontrado em {component}."
        )
    return java_path


def build_command(
    version_id: str,
    username: str,
    callback: dict | None = None,
) -> list[str]:
    java_path = ensure_java_for_version(version_id, callback=callback)

    account = auth.login_offline(username)
    options = {
        "username": account.username,
        "uuid": account.uuid,
        "token": account.token,
        "executablePath": java_path,
        "defaultExecutablePath": java_path,
        "launcherName": "Launcher Nexohosting",
        "launcherVersion": "0.3.0",
        "gameDirectory": MINECRAFT_DIR,
    }
    return minecraft_launcher_lib.command.get_minecraft_command(
        version_id, MINECRAFT_DIR, options
    )
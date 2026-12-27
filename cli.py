"""
Executor via linha de comando.
Uso:
    python cli.py --list
    python cli.py --install 1.20.1
    python cli.py --play 1.20.1 --user Joao
    python cli.py --play 1.20.1 --fabric --save-default
    python cli.py --play            # usa a versão padrão salva
"""

import argparse
import sys

from launcher import versions, launcher_core, config
from launcher.executor import MinecraftExecutor


def cmd_list():
    print("Versões instaladas:")
    for v in versions.get_installed_versions():
        print(f"  - {v}")
    print("\nÚltima release disponível:", versions.get_latest_release())
    favorite_version, favorite_loader = config.get_favorite()
    if favorite_version:
        loader_name = config.LOADER_LABELS.get(favorite_loader, favorite_loader)
        print(f"Versão padrão: {favorite_version} ({loader_name})")
    else:
        print("Versão padrão: nenhuma salva")


def cmd_install(version_id: str, loader: str = "vanilla"):
    loader_name = {"vanilla": "Vanilla", "fabric": "Fabric", "forge": "Forge"}[loader]
    print(f"Instalando {loader_name} {version_id}...")
    cb = {
        "setStatus": lambda s: print(f"\r{s:<80}", end=""),
        "setProgress": lambda p: None,
        "setMax": lambda m: None,
    }
    if loader == "fabric":
        installed_id = versions.install_fabric(version_id, cb)
    elif loader == "forge":
        installed_id = versions.install_forge(version_id, cb)
    else:
        versions.install_version(version_id, cb)
        installed_id = version_id
    print("\nConcluído!")
    return installed_id


def cmd_play(version_id: str, username: str, loader: str = "vanilla"):
    if loader == "fabric":
        installed_id = versions.get_installed_fabric_version(version_id)
    elif loader == "forge":
        installed_id = versions.get_installed_forge_version(version_id)
    else:
        installed_id = version_id if versions.is_installed(version_id) else None

    if installed_id is None:
        print(f"Versão {version_id} não instalada. Instalando...")
        installed_id = cmd_install(version_id, loader)

    print(f"\nIniciando Minecraft {installed_id} como {username}...\n")
    cb = {
        "setStatus": lambda s: print(f"\r{s:<80}", end=""),
        "setProgress": lambda p: None,
        "setMax": lambda m: None,
    }
    command = launcher_core.build_command(installed_id, username, callback=cb)

    executor = MinecraftExecutor(
        on_log=lambda line: print(line),
        on_exit=lambda code: print(f"\n[processo encerrado com código {code}]"),
    )
    executor.start(command)

    try:
        while executor.is_running():
            pass
    except KeyboardInterrupt:
        print("\nEncerrando...")
        executor.stop()


def main():
    parser = argparse.ArgumentParser(description="Executor do Launcher Nexohosting")
    parser.add_argument("--list", action="store_true", help="listar versões")
    parser.add_argument("--install", metavar="VERSAO", help="instalar versão")
    parser.add_argument(
        "--play",
        nargs="?",
        const="",
        metavar="VERSAO",
        help="jogar versão (sem VERSAO usa a versão padrão salva)",
    )
    parser.add_argument(
        "--user",
        default=None,
        help=f"nickname (fica salvo; padrão: {config.DEFAULT_NICKNAME})",
    )
    parser.add_argument(
        "--save-default",
        action="store_true",
        help="salvar a versão e o modloader como padrão",
    )
    loader_group = parser.add_mutually_exclusive_group()
    loader_group.add_argument("--fabric", action="store_true", help="usar o modloader Fabric")
    loader_group.add_argument("--forge", action="store_true", help="usar o modloader Forge")

    args = parser.parse_args()

    if args.user is not None:
        config.save_nickname(args.user)
    username = args.user or config.get_nickname()
    loader_from_flag = "forge" if args.forge else "fabric" if args.fabric else None

    if args.list:
        cmd_list()
    elif args.install:
        cmd_install(args.install, loader_from_flag or "vanilla")
    elif args.play is not None:
        if args.play:
            version_id = args.play
            loader = loader_from_flag or "vanilla"
        else:
            version_id, saved_loader = config.get_favorite()
            if not version_id:
                print(
                    "Nenhuma versão padrão salva. "
                    "Use: python cli.py --play 1.20.1 --fabric --save-default"
                )
                sys.exit(1)
            loader = loader_from_flag or saved_loader
        if args.save_default:
            config.save_favorite(version_id, loader)
            loader_name = config.LOADER_LABELS.get(loader, loader)
            print(f"Versão padrão salva: {version_id} ({loader_name})")
        cmd_play(version_id, username, loader)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
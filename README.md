<div align="center">

# ⛏️ Launcher Nexohosting

**Um launcher de Minecraft de código aberto, escrito em Python, feito para Linux.**

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![PyQt6](https://img.shields.io/badge/PyQt6-6.x-41CD52?style=flat-square&logo=qt&logoColor=white)](https://www.riverbankcomputing.com/software/pyqt/)
[![License](https://img.shields.io/badge/license-MIT-blue?style=flat-square)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-Linux-FCC624?style=flat-square&logo=linux&logoColor=black)]()

</div>

---

## 📖 Sobre

Launcher de Minecraft leve e modular, construído do zero em Python com PyQt6.
Suporta instalação automática de versões, login offline, console integrado
e execução de comandos em tempo real.

> ⚠️ **Status:** projeto em desenvolvimento ativo (v0.3.0).
> Login Microsoft oficial está no roadmap.

> 🧵 **Atualização:** o launcher agora suporta instalar e iniciar versões com
> Fabric ou Forge pela interface gráfica ou pela CLI usando `--fabric` / `--forge`.

## ✨ Funcionalidades

- 🎵 **Música de fundo** com 6 faixas instrumentais originais em loop, controles
  de pausar e próxima faixa; coloque seus próprios arquivos em `~/.minecraft/music`
  para substituir a playlist padrão
- 🎮 **Interface gráfica** com PyQt6 — leve e nativa no Linux
- 📥 **Instalação automática** de qualquer versão release do Minecraft
- 🧵 **Suporte ao Fabric e Forge** para instalar e executar perfis com mods
- 🧩 **Gerenciador de mods** na interface — lista os arquivos de `~/.minecraft/mods`,
  adiciona mods pelo botão ou arrastando arquivos `.jar` e abre a pasta no sistema
- ☕ **Java automático** — verifica a versão exigida pela versão do Minecraft e
  baixa/instala o runtime oficial da Mojang se necessário
- 👤 **Login offline** com geração de UUID no padrão Mojang
- 💾 **Preferências salvas** em `~/.minecraft/meulauncher.json` — nickname, versão
  favorita e modloader padrão são restaurados ao abrir o launcher
- ⭐ **Versão padrão** — salve a versão/modloader que você mais joga e escolha
  jogar nela ou em outra versão na mesma tela
- 🖥️ **Console integrado** com logs em tempo real
- ⌨️ **Envio de comandos** direto pro jogo (`/gamemode`, `/tp`, etc.)
- 🛑 **Botão de parada** que encerra o processo sem travar a UI
- 📝 **Log persistente** em `~/.minecraft/logs/`
- 🧩 **CLI** para automação e debug (`python cli.py --play 1.20.1`)
- 🔧 **Arquitetura modular** — fácil de estender

## 🏗️ Arquitetura



## 🚀 Instalação

### Requisitos

- Python 3.11+
- Java 17 ou 21 (`sudo apt install openjdk-17-jre openjdk-21-jre`) — o launcher
  também baixa automaticamente o runtime oficial da Mojang quando necessário
- Linux (testado em Ubuntu 22.04+)

### Passo a passo

```bash
# 1. Clone o repositório
git clone https://github.com/SEU-USUARIO/meu-launcher.git
cd meu-launcher

# 2. Crie um ambiente virtual
python3 -m venv venv
source venv/bin/activate

# 3. Instale as dependências
pip install -r requirements.txt

# 4. Rode
python main.py
```

---

### Executável Linux sem Python

O arquivo `dist/LauncherNexohosting` já contém o Python e as dependências da interface.
Ele pode ser copiado para outro computador Linux sem instalar Python.

```bash
# Dar permissão de execução
chmod +x dist/LauncherNexohosting

# Iniciar o launcher
./dist/LauncherNexohosting
```

O computador de destino ainda precisa ter Java 17 ou 21 instalado. O executável
é específico para Linux e para a arquitetura em que foi gerado (por exemplo,
x86_64). Para usar em outra distribuição Linux, gere o executável nessa
distribuição ou em uma versão compatível com o sistema de destino.

### Gerar o executável

No computador onde o projeto será empacotado:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install -r requirements-build.txt
bash build_linux.sh
```

O resultado será criado em `dist/LauncherNexohosting`.

### Executável Windows sem Python

O executável Windows é criado por um runner Windows no GitHub Actions.
Depois que o workflow terminar, baixe o artefato `LauncherNexohosting-Windows-x64`,
extraia o arquivo `LauncherNexohosting.exe` e execute-o. O computador de destino não
precisa ter Python instalado, mas ainda precisa ter Java 17 ou 21.

Para iniciar o build no GitHub:

1. Faça o push do repositório para o GitHub.
2. Abra **Actions > Build Windows executable**.
3. Clique em **Run workflow**.
4. Ao terminar, baixe `LauncherNexohosting-Windows-x64` em **Artifacts**.

Para gerar no próprio Windows, usando PowerShell:

```powershell
py -3.11 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip install -r requirements-build.txt
powershell -ExecutionPolicy Bypass -File build_windows.ps1
```

O resultado será criado em `dist\LauncherNexohosting.exe`.

### Linha de comando

```bash
# Listar versões instaladas
python cli.py --list

# Instalar uma versão específica
python cli.py --install 1.20.1

# Instalar Fabric para uma versão
python cli.py --install 1.20.1 --fabric

# Instalar Forge para uma versão
python cli.py --install 1.20.1 --forge

# Jogar direto pelo terminal
python cli.py --play 1.20.1 --user tioash

# Salvar a versão e o modloader como padrão (o nickname --user também fica salvo)
python cli.py --play 1.20.1 --fabric --save-default

# Jogar a versão padrão salva (sem precisar informar versão nem modloader)
python cli.py --play

# Jogar usando Fabric (instala o perfil automaticamente se necessário)
python cli.py --play 1.20.1 --user tioash --fabric

# Jogar usando Forge (instala o perfil automaticamente se necessário)
python cli.py --play 1.20.1 --user tioash --forge
```

Na interface gráfica, selecione a versão e o **Modloader** e clique em
**Salvar como padrão** para guardar a versão que você mais joga. Depois disso,
use **Jogar padrão** para abrir direto a versão salva ou **Jogar selecionada**
para jogar em outra versão/modloader escolhido na hora. O nickname padrão é
`tioash` e fica salvo automaticamente. Os controles no topo permitem minimizar,
alternar tela cheia e fechar.

O cartão **Mods** mostra os arquivos de `~/.minecraft/mods`. Use **Adicionar
mods** (ou arraste os arquivos `.jar` direto para a lista) para copiá-los para a
pasta, **Abrir pasta** para abrir o gerenciador de arquivos e **Atualizar** para
recarregar a lista.

🗺️ Roadmap
☑ v0.1.0 — Estrutura inicial e GUI
☑ v0.2.0 — Modularização e instalação de versões
☑ v0.3.0 — Executor, console e CLI
□ v0.4.0 — Login Microsoft oficial
☑ Suporte a Fabric
☑ Suporte a Forge
□ Suporte a Quilt e NeoForge
□ v0.6.0 — Detecção de crash
□ v1.0.0 — Empacotamento AppImage / .deb

📄 Licença
Distribuído sob a licença MIT. Veja LICENSE para mais informações.

⚖️ Aviso legal
Este projeto não é afiliado, associado ou endossado pela Mojang Studios ou Microsoft.
"Minecraft" é uma marca registrada da Mojang Synergies AB.


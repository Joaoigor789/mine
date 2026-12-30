# Changelog

Todas as mudanças notáveis deste projeto são documentadas neste arquivo.

O formato segue [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/)
e este projeto adere ao [Versionamento Semântico](https://semver.org/lang/pt-BR/).

## [Não lançado]

### Planejado
- Login oficial via Microsoft Account (OAuth2)
- Suporte a Quilt e NeoForge
- Seleção manual de versão do Java
- Detecção automática de crash com sugestão de correção
- Empacotamento como AppImage e `.deb`
- Temas claro/escuro na interface

### Adicionado
- Música de fundo no launcher com 6 faixas instrumentais originais de temática
  ninja embutidas em `assets/music` (WAV), tocadas em loop ao abrir; a interface
  mostra o nome da faixa e oferece os botões **Pausar/Tocar** e **Próxima**.
  Colocando arquivos de áudio em `~/.minecraft/music` (mp3/ogg/wav/flac/m4a/opus)
  a playlist do usuário substitui a padrão
- Plano de fundo personalizado na interface com a arte do servidor
  (`assets/background.jpg`), embutida no executável, e cartões semitransparentes
  para manter a leitura confortável
- Gerenciador de **Mods** na interface: lista os arquivos de `~/.minecraft/mods`,
  permite adicionar mods pelo seletor de arquivos ou arrastando e soltando, abrir
  a pasta no gerenciador de arquivos e atualizar a lista; se já existir um arquivo
  com o mesmo nome, o launcher confirma antes de substituí-lo
- Preferências persistentes em `~/.minecraft/meulauncher.json` (nickname, versão
  favorita e modloader padrão), restauradas ao abrir o launcher
- Botão **Salvar como padrão** na interface para guardar versão e modloader;
  botões **Jogar padrão** e **Jogar selecionada** permitem jogar a versão salva
  ou outra escolhida na hora
- Nickname padrão `tioash` salvo automaticamente ao editar, jogar ou fechar
- CLI: `--play` sem versão usa a versão padrão salva, `--save-default` grava a
  versão/modloader padrão e `--user` passa a salvar o nickname
- Instalação e execução de perfis Fabric pela interface e pela CLI
- Instalação e execução de perfis Forge pela interface e pela CLI (`--forge`)
- Verificação da versão de Java exigida por cada versão do Minecraft ao instalar
  a versão; se faltar, o runtime oficial da Mojang é baixado e instalado sozinho
- Execução do jogo em thread separada na interface, evitando congelar a janela
  enquanto o Java é preparado
- Controles de minimizar, tela cheia e fechar na interface
- Novo visual do launcher (tema escuro com cartões, logo e ícone próprios) e
  renomeação para **Launcher Nexohosting**, com executáveis `LauncherNexohosting`
  (Linux) e `LauncherNexohosting.exe` (Windows)

### Corrigido
- Executável do Windows fechando sozinho ao iniciar o Minecraft: os logs e o
  encerramento do processo agora são enviados à interface por sinais Qt, em vez
  de atualizar widgets a partir da thread do executor; a leitura da saída do
  jogo também tolera caracteres inválidos de encoding
- Detecção de Java no Windows agora procura também em `JAVA_HOME`, pastas comuns
de instaladores (Adoptium, Corretto, Microsoft etc.) e no runtime embutido do
Minecraft, com mensagem de instalação adequada ao sistema operacional

---

## [0.3.0] - 2026-10-04

### Adicionado
- **Executor de processos** (`launcher/executor.py`) com captura de `stdout` e `stderr` em tempo real
- **Console integrado** na GUI com auto-scroll e cores
- **Envio de comandos** ao Minecraft pelo console (ex: `/gamemode creative`)
- **Botão "Parar"** para encerrar o processo do jogo sem travar a interface
- **Executor via CLI** (`cli.py`) com subcomandos `--list`, `--install` e `--play`
- **Log persistente** em `~/.minecraft/logs/launcher-YYYYMMDD-HHMMSS.log`
- **Detecção de saída prematura**: avisa quando o processo morre em menos de 5 linhas
- **Verificação de Java** no PATH antes de montar o comando
- Geração de **UUID offline** (algoritmo MD5 `OfflinePlayer:<nick>`)

### Modificado
- `launcher_core.py` agora **apenas monta o comando** (responsabilidade única)
- Login refatorado no módulo `auth.py` com dataclass `Account`
- Listagem de versões refatorada no módulo `versions.py`
- Interface reorganizada com layout vertical + barra de ações horizontal

### Corrigido
- Erro `module 'minecraft_launcher_lib.utils' has no attribute 'generate_uuid'`
  (função removida na lib 6.x — substituída por implementação própria)
- Processo morrendo silenciosamente sem mostrar logs
- Console fechando inesperadamente por falta de captura de `stderr`

### Removido
- Dependência implícita de funções obsoletas da `minecraft-launcher-lib`

---

## [0.2.0] - 2026-10-04

### Adicionado
- Módulo `auth.py` com suporte a login offline
- Módulo `versions.py` para listar, instalar e verificar versões
- Filtro de versões por tipo (`release` / `snapshot`)
- Thread separada para instalação, evitando travamento da UI
- Barra de progresso durante download/instalação

### Modificado
- Separação do código monolítico em módulos independentes
- Uso de sinais Qt (`pyqtSignal`) para comunicação entre threads e UI

### Corrigido
- Congelamento da interface durante instalação de versões

---

## [0.1.0] - 2026-10-04

### Adicionado
- Estrutura inicial do projeto
- Interface gráfica básica com PyQt6
- Campo de nickname
- Seleção de versão do Minecraft
- Botões de instalar e jogar
- Integração com `minecraft-launcher-lib` 6.x

---

## Tipos de mudança

- `Adicionado` para novas funcionalidades
- `Modificado` para mudanças em funcionalidades existentes
- `Obsoleto` para funcionalidades que serão removidas
- `Removido` para funcionalidades removidas
- `Corrigido` para correções de bugs
- `Segurança` para vulnerabilidades
#!/usr/bin/env bash

set -euo pipefail

python3 -m PyInstaller --clean --noconfirm LauncherNexohosting.spec

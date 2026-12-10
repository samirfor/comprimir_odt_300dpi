#!/usr/bin/env bash
set -euo pipefail

APP_NAME="comprimir-odt-300dpi"
SCRIPT_SOURCE_DEFAULT="comprimir_odt_300dpi.py"
CONFIG_FILENAME="comprimir_odt_300dpi.json"

GLOBAL_INSTALL=0
UNINSTALL=0
SCRIPT_SRC=""

for arg in "$@"; do
  case "$arg" in
    --global|-g)
      GLOBAL_INSTALL=1
      ;;
    --uninstall|-u)
      UNINSTALL=1
      ;;
    --help|-h)
      cat <<'EOF'
Uso: ./install_ubuntu.sh [--global] [--uninstall] [caminho/para/comprimir_odt_300dpi.py]

Opções:
  --global, -g      Instala em /opt e /usr/local/bin (requer sudo)
  --uninstall, -u   Remove a instalação, o venv e os atalhos de menu de contexto
  --help, -h        Mostra esta ajuda
EOF
      exit 0
      ;;
    *)
      if [[ -z "$SCRIPT_SRC" ]]; then
        SCRIPT_SRC="$arg"
      else
        echo "[ERRO] Argumento inesperado: $arg" >&2
        exit 1
      fi
      ;;
  esac
done

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [[ -z "$SCRIPT_SRC" ]]; then
  if [[ -f "$SCRIPT_DIR/$SCRIPT_SOURCE_DEFAULT" ]]; then
    SCRIPT_SRC="$SCRIPT_DIR/$SCRIPT_SOURCE_DEFAULT"
  elif [[ -f "$SCRIPT_DIR/comprimir_odt_300dpi.pack.py" ]]; then
    SCRIPT_SRC="$SCRIPT_DIR/comprimir_odt_300dpi.pack.py"
  else
    echo "[ERRO] Não foi encontrado $SCRIPT_SOURCE_DEFAULT em $SCRIPT_DIR" >&2
    exit 1
  fi
fi

if [[ "$GLOBAL_INSTALL" -eq 1 ]]; then
  INSTALL_DIR="/opt/$APP_NAME"
  BIN_LINK="/usr/local/bin/$APP_NAME"
  SUDO="sudo"
  NAUTILUS_SCRIPT_DIR="/usr/share/nautilus/scripts"
  DOLPHIN_SERVICE_DIR="/usr/share/kio/servicemenus"
else
  INSTALL_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/$APP_NAME"
  BIN_DIR="${XDG_BIN_HOME:-$HOME/.local/bin}"
  BIN_LINK="$BIN_DIR/$APP_NAME"
  SUDO=""
  NAUTILUS_SCRIPT_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/nautilus/scripts"
  DOLPHIN_SERVICE_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/kio/servicemenus"
fi

NAUTILUS_ACTION="$NAUTILUS_SCRIPT_DIR/Comprimir ODT (valores padrão)"
NAUTILUS_ACTION_CUSTOM="$NAUTILUS_SCRIPT_DIR/Comprimir ODT (DPI/qualidade personalizados)"
NAUTILUS_ACTION_LEGACY="$NAUTILUS_SCRIPT_DIR/Comprimir ODT (300 DPI)"
DOLPHIN_DESKTOP="$DOLPHIN_SERVICE_DIR/comprimir_odt_300dpi.desktop"
USER_CONFIG_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/comprimir-odt-300dpi"
USER_CONFIG_FILE="$USER_CONFIG_DIR/$CONFIG_FILENAME"

if [[ "$UNINSTALL" -eq 1 ]]; then
  echo "[INFO] Removendo $APP_NAME..."
  $SUDO rm -rf "$INSTALL_DIR"
  $SUDO rm -f "$BIN_LINK" "$NAUTILUS_ACTION" "$NAUTILUS_ACTION_CUSTOM" "$NAUTILUS_ACTION_LEGACY" "$DOLPHIN_DESKTOP"
  echo "[OK] Remoção concluída (preferências em $USER_CONFIG_FILE foram preservadas)."
  exit 0
fi

echo "[1/4] Verificando Python 3 e suporte a venv..."
if ! command -v python3 >/dev/null 2>&1; then
  echo "[ERRO] python3 não encontrado. Instale com: sudo apt update && sudo apt install -y python3 python3-venv python3-pip" >&2
  exit 1
fi

if ! python3 -m venv --help >/dev/null 2>&1; then
  echo "[ERRO] Módulo python3-venv indisponível. Instale com: sudo apt update && sudo apt install -y python3-venv" >&2
  exit 1
fi

echo "[2/4] Criando diretório e ambiente virtual em $INSTALL_DIR..."
$SUDO mkdir -p "$INSTALL_DIR"
$SUDO cp "$SCRIPT_SRC" "$INSTALL_DIR/comprimir_odt_300dpi.py"

if [[ "$GLOBAL_INSTALL" -eq 1 ]]; then
  sudo python3 -m venv "$INSTALL_DIR/venv"
  sudo "$INSTALL_DIR/venv/bin/pip" install --upgrade pip
  sudo "$INSTALL_DIR/venv/bin/pip" install Pillow
  sudo mkdir -p "$(dirname "$BIN_LINK")"
  sudo tee "$BIN_LINK" >/dev/null <<EOF
#!/usr/bin/env bash
set -euo pipefail
exec "$INSTALL_DIR/venv/bin/python" "$INSTALL_DIR/comprimir_odt_300dpi.py" "\$@"
EOF
  sudo chmod +x "$BIN_LINK"
else
  python3 -m venv "$INSTALL_DIR/venv"
  "$INSTALL_DIR/venv/bin/pip" install --upgrade pip
  "$INSTALL_DIR/venv/bin/pip" install Pillow
  mkdir -p "$(dirname "$BIN_LINK")"
  cat > "$BIN_LINK" <<EOF
#!/usr/bin/env bash
set -euo pipefail
exec "$INSTALL_DIR/venv/bin/python" "$INSTALL_DIR/comprimir_odt_300dpi.py" "\$@"
EOF
  chmod +x "$BIN_LINK"
fi

mkdir -p "$USER_CONFIG_DIR"
if [[ ! -f "$USER_CONFIG_FILE" ]]; then
  cat > "$USER_CONFIG_FILE" <<EOF
{
  "dpi": 300,
  "quality": 80
}
EOF
  echo "[INFO] Configuração padrão criada em $USER_CONFIG_FILE"
fi

echo "[3/4] Configurando atalhos de menu de contexto (Nautilus / Dolphin)..."
$SUDO mkdir -p "$NAUTILUS_SCRIPT_DIR"
# Remove rótulo legado da instalação anterior, se existir
$SUDO rm -f "$NAUTILUS_ACTION_LEGACY"

write_nautilus_script() {
  local dest="$1"
  local extra_flags="${2:-}"
  $SUDO tee "$dest" >/dev/null <<EOF
#!/usr/bin/env bash
set -euo pipefail

# Nautilus passa os caminhos selecionados em NAUTILUS_SCRIPT_SELECTED_FILE_PATHS (separados por nova linha)
if [[ -n "\${NAUTILUS_SCRIPT_SELECTED_FILE_PATHS:-}" ]]; then
  while IFS= read -r file; do
    [[ -z "\$file" ]] && continue
    case "\${file,,}" in
      *.odt)
        "$BIN_LINK" "\$file" --open --skip-first-body-image $extra_flags
        ;;
    esac
  done <<< "\$NAUTILUS_SCRIPT_SELECTED_FILE_PATHS"
else
  for file in "\$@"; do
    case "\${file,,}" in
      *.odt)
        "$BIN_LINK" "\$file" --open --skip-first-body-image $extra_flags
        ;;
    esac
  done
fi
EOF
  $SUDO chmod +x "$dest"
}

write_nautilus_script "$NAUTILUS_ACTION" ""
write_nautilus_script "$NAUTILUS_ACTION_CUSTOM" "--prompt-settings"

$SUDO mkdir -p "$DOLPHIN_SERVICE_DIR"
$SUDO tee "$DOLPHIN_DESKTOP" >/dev/null <<EOF
[Desktop Entry]
Type=Service
ServiceTypes=KonqPopupMenu/Plugin
MimeType=application/vnd.oasis.opendocument.text;
Actions=comprimirOdtPadrao;comprimirOdtPersonalizado;
X-KDE-Submenu=Comprimir ODT

[Desktop Action comprimirOdtPadrao]
Name=Comprimir imagens (valores padrão)
Icon=application-vnd.oasis.opendocument.text
Exec=$BIN_LINK %F --open --skip-first-body-image

[Desktop Action comprimirOdtPersonalizado]
Name=Comprimir com DPI/qualidade personalizados…
Icon=application-vnd.oasis.opendocument.text
Exec=$BIN_LINK %F --open --skip-first-body-image --prompt-settings
EOF

echo "[4/4] Concluído!"
echo "- Executável: $BIN_LINK"
echo "- Diretório da aplicação: $INSTALL_DIR"
echo "- Configuração: $USER_CONFIG_FILE"
echo "- Dica: garanta que $BIN_LINK está no PATH (no Ubuntu, ~/.local/bin costuma entrar após novo login)."

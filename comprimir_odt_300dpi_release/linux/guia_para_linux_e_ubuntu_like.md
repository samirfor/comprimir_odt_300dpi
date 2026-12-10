# Comprimir ODT (300 DPI / JPEG 80%) — Guia Linux (Ubuntu-like)

Este guia explica como utilizar e instalar o **Comprimir ODT (300 DPI)** em distribuições **Ubuntu, Linux Mint, Pop!\_OS, Debian** e derivados, incluindo ambiente virtual isolado (`venv`) e integração com gerenciadores de arquivos (**GNOME Files / Nautilus** e **KDE Dolphin**).

> Para visão geral, funcionamento interno, caveats e licença MIT, consulte o [`README.md`](../README.md).

---

## 📋 Pré-requisitos

Certifique-se de ter o Python 3 e o suporte a ambientes virtuais (`venv`) instalados:

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip
```

*(Para abertura automática com `--open`, tenha o LibreOffice Writer instalado: `sudo apt install -y libreoffice-writer`.)*

---

## 🚀 Como usar SEM instalar (Modo Portátil / Ambiente Local)

Você pode executar o script diretamente a partir da pasta do projeto sem instalar atalhos no sistema:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install Pillow

python comprimir_odt_300dpi.py "/caminho/para/documento.odt" --open --skip-first-body-image
```

---

## 💿 Como instalar no Ubuntu / Linux (`install_ubuntu.sh`)

O script `install_ubuntu.sh` cria um ambiente virtual isolado (compatível com a política PEP 668 do Ubuntu 22.04/24.04+), instala a dependência `Pillow`, cria o comando `comprimir-odt-300dpi` e configura os atalhos de menu de contexto.

### 1. Dar permissão de execução ao instalador

```bash
chmod +x install_ubuntu.sh
```

### 2. Escolher o modo de instalação

* **Instalação apenas para o usuário atual (recomendado, não usa `sudo`):**
  ```bash
  ./install_ubuntu.sh
  ```
  *Instala em `~/.local/share/comprimir-odt-300dpi` e cria o comando em `~/.local/bin/comprimir-odt-300dpi`.*

* **Instalação global para todos os usuários do sistema:**
  ```bash
  ./install_ubuntu.sh --global
  ```
  *Instala em `/opt/comprimir-odt-300dpi` e cria o comando em `/usr/local/bin/comprimir-odt-300dpi`.*

### 3. Como desinstalar

Para remover completamente a aplicação, o `venv` e os atalhos de menu de contexto:

```bash
# Se instalou para o usuário:
./install_ubuntu.sh --uninstall

# Se instalou globalmente:
./install_ubuntu.sh --global --uninstall
```

---

## 🖱️ Como usar após instalado

### Via Gerenciador de Arquivos (Menu de Contexto)

* **GNOME Files (Nautilus — padrão no Ubuntu):**
  1. Selecione um ou mais arquivos `.odt`.
  2. Clique com o **botão direito** > **Scripts** e escolha:
     * **Comprimir ODT (valores padrão)**
     * **Comprimir ODT (DPI/qualidade personalizados)**
* **KDE Dolphin (Kubuntu / KDE Neon):**
  1. Selecione um ou mais arquivos `.odt`.
  2. Clique com o **botão direito** > **Comprimir ODT** e escolha:
     * **Comprimir imagens (valores padrão)**
     * **Comprimir com DPI/qualidade personalizados…**

A entrada **valores padrão** usa o JSON em `~/.config/comprimir-odt-300dpi/comprimir_odt_300dpi.json`. A entrada personalizada abre o diálogo de DPI/qualidade (com opção **Salvar como padrão**).

O arquivo `<nome>_<dpi>dpi_q<quality>.odt` será gerado na **mesma pasta** do original e aberto automaticamente no LibreOffice Writer.

### Via Terminal (CLI)

```bash
comprimir-odt-300dpi documento.odt --open --skip-first-body-image
comprimir-odt-300dpi documento.odt --prompt-settings --open --skip-first-body-image
```

### Configuração padrão (JSON)

Criado na instalação (se ainda não existir) e na primeira execução:

`~/.config/comprimir-odt-300dpi/comprimir_odt_300dpi.json`

```json
{
  "dpi": 300,
  "quality": 80
}
```

A desinstalação **não remove** este arquivo (preferências do usuário).

---

## ⚠️ Notas Específicas do Linux

* **`~/.local/bin` fora do `PATH`:** em instalações recém-criadas do Ubuntu, caso o comando `comprimir-odt-300dpi` não seja reconhecido imediatamente após a instalação local, encerre a sessão e faça login novamente (ou adicione `export PATH="$HOME/.local/bin:$PATH"` ao seu `~/.bashrc`).
* **Abertura automática (`--open`):** no Linux, se o `soffice` / `libreoffice` não estiver nos caminhos padrão do Windows, o script utiliza o manipulador padrão do sistema (`xdg-open` / associação de arquivos `.odt`) caso não encontre o binário diretamente.
* **Outros ambientes gráficos (XFCE / Thunar, MATE / Caja):** você pode adicionar uma ação personalizada apontando para `comprimir-odt-300dpi %F --open --skip-first-body-image` para arquivos com padrão `*.odt`.
# Changelog

Todas as alterações notáveis deste projeto serão documentadas neste arquivo.

O formato é baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/), e este projeto adere ao [Versionamento Semântico](https://semver.org/lang/pt-BR/).

---

## [1.1.0] - 2026-12-10

### Adicionado
- Arquivo de configuração JSON `comprimir_odt_300dpi.json` com `dpi` e `quality` (criado automaticamente na primeira execução).
  - Windows: `%LOCALAPPDATA%\ComprimirODT300DPI\comprimir_odt_300dpi.json`
  - Linux: `~/.config/comprimir-odt-300dpi/comprimir_odt_300dpi.json`
- Flag CLI `--prompt-settings`: abre diálogo (tkinter) para escolher DPI e qualidade JPEG, com checkbox **Salvar como padrão**.
- Segunda entrada no menu de contexto: **Comprimir com DPI/qualidade personalizados…** (Windows Explorer, Nautilus e Dolphin).

### Alterado
- Entrada rápida do menu passou a usar os valores do JSON (rótulo **Comprimir imagens (valores padrão)**).
- Nome do arquivo de saída usa o DPI real: `<nome>_<dpi>dpi_q<quality>.odt`.
- Precedência dos valores: flags CLI → diálogo (`--prompt-settings`) → JSON → fallback 300/80.

### Corrigido
- Sufixo de saída que fixava `300dpi` mesmo quando `--dpi` era diferente.

---

## [1.0.0] - 2026-12-10

### Adicionado
- **Núcleo de processamento em Python (`comprimir_odt_300dpi.py`):**
  - Extração e reempacotamento seguro de arquivos `.odt` preservando a estrutura ODF (`mimetype` armazenado sem compressão e atualização do `META-INF/manifest.xml` para `image/jpeg`).
  - Redimensionamento de imagens do corpo do texto para **300 DPI** com base nas dimensões reais de exibição (`svg:width` e `svg:height` no `content.xml`), mantendo rigorosamente a proporção original (*aspect ratio*) sem distorção ou ampliação (*upscaling*).
  - Conversão e compressão para **JPEG 80% (`optimize=True`)** utilizando filtro de reamostragem **Lanczos**, com preenchimento de fundo branco para imagens com canal alfa/transparência.
  - Exclusão automática de imagens pertencentes a cabeçalhos, rodapés e páginas mestras (`style:header`, `style:footer`, `office:master-styles`).
  - Exclusão de imagens da capa/primeira página (antes de `text:soft-page-break` e suporte opcional via flag `--skip-first-body-image`).
  - Parâmetro `--open` para abertura automática do arquivo otimizado (`<nome>_300dpi_q80.odt`) no LibreOffice Writer ao final da execução.
- **Empacotamento e Instalador para Windows:**
  - Configuração de build standalone via **PyInstaller** (`--onefile`) embutindo Python e `Pillow` no executável `ComprimirODT300DPI.exe`.
  - Script de instalação e desinstalação via **Inno Setup** (`instalar_comprimir_odt.iss`) gerando `Setup_ComprimirODT300DPI.exe`.
  - Integração nativa com o menu de contexto do **Windows Explorer** para arquivos `.odt` (`Comprimir imagens (300 DPI / JPEG 80%)`) com fechamento automático do console (`cmd.exe /c`) após concluir.
- **Instalador para Linux / Ubuntu-like:**
  - Script `install_ubuntu.sh` com suporte a instalação local (`~/.local`) ou global (`/opt` + `/usr/local/bin`) e modo de desinstalação (`--uninstall`).
  - Criação automática de ambiente virtual isolado (`venv`) com `Pillow` para compatibilidade com a PEP 668 do Ubuntu 22.04/24.04+.
  - Ações de menu de contexto para gerenciadores de arquivos **GNOME Files (Nautilus)** e **KDE Dolphin**.
- **Documentação:**
  - Criação do `README.md` global (visão geral, CLI, caveats, guia de contribuição e Licença MIT) e do `CHANGELOG.md` na raiz do projeto.
  - Criação dos guias específicos `win/guia_para_windows.md` e `linux/guia_para_linux_e_ubuntu_like.md`.

### Alterado
- **Arquitetura de execução:** migração da tentativa inicial via macros do LibreOffice Basic para processamento externo nativo em Python, eliminando limitações de ambiente UNO, bloqueios de `Shell()` e ausência de funções nativas de manipulação de strings/imagens no Basic.

### Corrigido
- Tratamento de caminhos com espaços e caracteres especiais nas chamadas de linha de comando e chaves do Registro do Windows.
- Resolução de erros de permissões e validação de diretórios no instalador Inno Setup ajustando `PrivilegesRequired=lowest` e `DefaultDirName={localappdata}\ComprimirODT300DPI`.
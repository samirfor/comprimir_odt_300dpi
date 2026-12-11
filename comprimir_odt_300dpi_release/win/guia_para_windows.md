# Comprimir ODT (300 DPI / JPEG 80%) — Guia Windows

Este guia explica como utilizar, instalar e empacotar o **Comprimir ODT (300 DPI)** no **Windows 10/11**, incluindo uso portátil (sem Python instalado) e integração com o menu de contexto do **Windows Explorer**.

> Para visão geral, funcionamento interno, caveats e licença MIT, consulte o [`README.md`](../README.md).

---

## 🚀 Como usar SEM instalar (Modo Portátil)

Você pode executar a ferramenta sem gravar nada no Registro do Windows.

### Opção A: Executável independente (`ComprimirODT300DPI.exe`)

Não exige Python, `Pillow` ou qualquer dependência instalada na máquina.

1. **Arrastar e soltar:** arraste um arquivo `.odt` diretamente sobre o ícone do `ComprimirODT300DPI.exe` no Windows Explorer.
2. **Via Prompt de Comando (`cmd`) ou PowerShell:**
   ```powershell
   .\ComprimirODT300DPI.exe "C:\caminho\para\documento.odt" --open
   ```

### Opção B: Diretamente pelo Python (ambiente de desenvolvimento)

Requer **Python 3.10+** e a biblioteca **Pillow** (`pip install pillow`):

```powershell
python comprimir_odt_300dpi.py "C:\caminho\para\documento.odt" --open
```

---

## 💿 Como instalar no Windows (Menu de Contexto do Explorer)

O instalador **`Setup_ComprimirODT300DPI.exe`** copia o executável independente para a máquina e adiciona a ação diretamente no clique direito de arquivos `.odt`.

1. Execute **`Setup_ComprimirODT300DPI.exe`**.
2. Avance pelo assistente de instalação (por padrão, instala no perfil do usuário atual sem exigir privilégios de administrador).
3. **Para desinstalar:** abra **Configurações > Aplicativos > Aplicativos instalados** (ou Painel de Controle > Programas e Recursos), localize **ComprimirODT300DPI** e clique em **Desinstalar**. O executável e as chaves do Registro são removidos automaticamente.

---

## 🖱️ Como usar após instalado

1. Abra o **Windows Explorer** e selecione um ou mais arquivos `.odt`.
2. Clique com o **botão direito** sobre a seleção.
3. Escolha uma das ações:
   * **Comprimir imagens (valores padrão)** — usa DPI/qualidade do arquivo `%LOCALAPPDATA%\ComprimirODT300DPI\comprimir_odt_300dpi.json` (fallback 300/80).
   * **Comprimir com DPI/qualidade personalizados…** — abre uma janela para informar DPI e qualidade; marque **Salvar como padrão** para gravar no JSON.
4. Uma janela do Prompt de Comando será exibida brevemente processando as imagens e **fechará automaticamente** ao concluir.
5. O arquivo otimizado (`<nome>_<dpi>dpi_q<quality>.odt`, ex.: `documento_300dpi_q80.odt`) será salvo na **mesma pasta** do original e aberto automaticamente no LibreOffice Writer.

### Configuração padrão (JSON)

Edite ou deixe o programa criar automaticamente:

`%LOCALAPPDATA%\ComprimirODT300DPI\comprimir_odt_300dpi.json`

```json
{
  "dpi": 300,
  "quality": 80
}
```

Via CLI, use `--prompt-settings` para o mesmo diálogo do menu personalizado.

---

## 🛠️ Como gerar o `.exe` e o Instalador a partir do código-fonte

Para desenvolvedores que desejam recompilar o executável e o instalador para distribuir em outros computadores Windows sem Python:

### 1. Gerar o executável standalone com PyInstaller

```powershell
python -m pip install pillow pyinstaller
python -m PyInstaller --noconfirm ComprimirODT300DPI.spec
```

O executável será criado em `dist\ComprimirODT300DPI.exe`.

> Evite gerar o `.exe` diretamente em pastas sincronizadas (Google Drive / Dropbox): o PyInstaller pode gravar um binário corrompido (`Could not load PyInstaller's embedded PKG archive`). Prefira compilar em pasta local e depois copiar o resultado.

### 2. Compilar o instalador com Inno Setup

Com o **Inno Setup 6** instalado, compile o script `instalar_comprimir_odt.iss`:

```powershell
& "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" "instalar_comprimir_odt.iss"
```

O instalador final será gerado em `installer_out\Setup_ComprimirODT300DPI.exe`.

---

## ⚠️ Notas Específicas do Windows

* **Falso positivo de antivírus:** executáveis empacotados com PyInstaller (`--onefile`) podem acionar alertas heurísticos do Windows Defender ou antivírus corporativos na primeira execução em máquinas novas.
* **Bloqueio de pasta no instalador:** caso políticas de segurança locais restrinjam gravação em `AppData\Local\Programs`, selecione uma pasta alternativa (como `C:\ComprimirODT300DPI`) durante a instalação.
* **Caminhos de rede / Google Drive / Dropbox:** se o arquivo `.odt` estiver em uma pasta sincronizada em nuvem, aguarde a sincronização concluir antes de executar a compressão.
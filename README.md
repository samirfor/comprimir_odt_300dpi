# Comprimir ODT (300 DPI / JPEG 80%)

Ferramenta utilitária para Windows desenvolvida para otimizar o tamanho de arquivos **OpenDocument Text (`.odt`)** do LibreOffice Writer, recomprimindo imagens internas de forma seletiva e segura sem comprometer a qualidade visual para leitura, impressão ou envio em sistemas de processo eletrônico.

---

## 🎯 O que este programa faz

* **Redimensionamento inteligente (300 DPI):** lê as dimensões físicas de exibição (`svg:width` e `svg:height`) definidas no quadro (`draw:frame`) de cada imagem no `content.xml` e recalcula os pixels exatos para **300 DPI**.
* **Preservação de proporção:** calcula a escala mantendo rigorosamente o *aspect ratio* original da imagem, evitando qualquer achatamento ou distorção. Nunca amplia imagens que já estejam abaixo de 300 DPI.
* **Compressão equilibrada:** converte e regrava as imagens elegíveis em **JPEG com qualidade 80% (`optimize=True`)** utilizando reamostragem **Lanczos** (`Image.Resampling.LANCZOS`), oferecendo alta nitidez com drástica redução de tamanho em megabytes.
* **Atualização estrutural do pacote ODF:** remonta o arquivo `.odt` mantendo a integridade da estrutura ZIP (incluindo `mimetype` sem compressão, conforme especificação ODF) e atualiza os `media-type` no `META-INF/manifest.xml` para `image/jpeg`.
* **Preservação do arquivo original:** nunca sobrescreve o documento original. Gera um novo arquivo ao lado do original com o sufixo `_300dpi_q80.odt` (ex.: `documento_300dpi_q80.odt`).
* **Abertura automática:** quando acionado com a flag `--open` (padrão no menu de contexto), abre automaticamente o documento otimizado no LibreOffice Writer ao concluir.

---

## 🚫 O que este programa NÃO faz

* **Não altera cabeçalhos e rodapés:** ignora automaticamente imagens vinculadas a `style:header`, `style:footer` e `office:master-styles` (como brasões, logotipos institucionais e marcas d'água).
* **Não comprime a capa (1ª página):** ignora imagens localizadas antes da primeira quebra de página explícita (`text:soft-page-break`) e, opcionalmente, a primeira imagem do corpo (`--skip-first-body-image`), preservando a qualidade máxima de capas e folhas de rosto.
* **Não edita texto, tabelas ou formatação:** o conteúdo textual, estilos, fontes e paginação permanecem intactos.
* **Não substitui o arquivo original:** a exclusão ou substituição do arquivo original fica sempre a critério do usuário após conferência.

---

## 🚀 Como usar SEM instalar

Você pode utilizar a ferramenta de forma portátil (sem gravar nada no Registro do Windows), tanto pelo executável compilado quanto diretamente pelo código-fonte em Python.

### Opção A: Usando o executável portátil (`ComprimirODT300DPI.exe`)
Não requer Python nem bibliotecas instaladas na máquina.

1. Abra o Prompt de Comando (`cmd`) ou PowerShell.
2. Execute o `.exe` passando o caminho do arquivo `.odt`:
   ```powershell
   ComprimirODT300DPI.exe "C:\caminho\para\seu_arquivo.odt" --open --skip-first-body-image
   ```
   *(Dica: você também pode simplesmente arrastar e soltar um arquivo `.odt` diretamente em cima do ícone do `ComprimirODT300DPI.exe` no Windows Explorer).*

### Opção B: Rodando direto via Python (para desenvolvedores)
Requer **Python 3.10+** e a biblioteca **Pillow** (`pip install pillow`).

```powershell
python comprimir_odt_300dpi.py "C:\caminho\para\seu_arquivo.odt" --open --skip-first-body-image
```

#### Parâmetros disponíveis via linha de comando:
* `entrada`: Caminho do arquivo `.odt` de origem (obrigatório).
* `-o`, `--saida`: Caminho customizado para o arquivo de saída.
* `--dpi`: Resolução alvo em DPI (padrão: `300`).
* `--quality`: Qualidade JPEG de `1` a `100` (padrão: `80`).
* `--skip-first-body-image`: Ignora a primeira imagem encontrada no corpo do texto (útil quando a capa não possui quebra de página explícita no XML).
* `--open`: Abre o arquivo resultante no LibreOffice Writer ao finalizar.

---

## 💿 Como instalar no Windows (Integração com Explorer)

Para integrar a ferramenta ao menu de contexto do **Windows Explorer** (botão direito do mouse):

1. Execute o instalador **`Setup_ComprimirODT300DPI.exe`**.
2. Siga as instruções na tela (não exige privilégios de administrador, instalando por padrão no perfil do usuário atual).
3. Para desinstalar no futuro, basta utilizar o menu **Adicionar ou remover programas** do Windows — o executável e as chaves do Registro serão removidos automaticamente.

---

## 🖱️ Como usar após instalado

1. No **Windows Explorer**, localize um ou mais arquivos `.odt`.
2. Clique com o **botão direito** sobre o(s) arquivo(s).
3. Selecione a opção **"Comprimir imagens (300 DPI / JPEG 80%)"**.
4. Uma janela de terminal aparecerá brevemente processando as imagens e fechará sozinha ao concluir.
5. O novo arquivo (`<nome>_300dpi_q80.odt`) será salvo na **mesma pasta** do original e aberto automaticamente no LibreOffice Writer para sua revisão.

---

## ⚠️ Caveats, Limitações e Boas Práticas

* **Salve o documento antes de comprimir:** o utilitário lê o arquivo `.odt` gravado no disco. Se o arquivo estiver aberto no LibreOffice Writer com alterações pendentes, pressione **Ctrl+S** antes de executar a compressão.
* **Detecção da capa sem quebra de página:** o LibreOffice só grava a tag `<text:soft-page-break/>` no `content.xml` após o documento ter sido paginado e salvo. Se a sua capa não tiver uma quebra manual de página, utilize a flag `--skip-first-body-image` (já ativada por padrão no menu de contexto) e confira visualmente a primeira página do arquivo gerado.
* **Imagens com transparência (PNG/RGBA):** o formato JPEG não suporta canal alfa (transparência). Imagens transparentes no corpo do texto terão o fundo convertido para **branco sólido (`#FFFFFF`)** antes da compressão.
* **Imagens já muito compactadas:** imagens pequenas ou que já estavam fortemente comprimidas podem eventualmente apresentar variação mínima de tamanho (alguns KiB a mais) ao serem recodificadas para JPEG 80%.
* **Falso positivo de antivírus:** por ser empacotado com PyInstaller (`--onefile`), o Windows Defender ou antivírus corporativos podem solicitar verificação inicial na primeira execução em máquinas novas.
* **Backup:** embora o script nunca sobrescreva o arquivo original, mantenha sempre cópias de segurança de documentos críticos.

---

## 📄 Licença e Contribuições

Este projeto é distribuído como **Software Livre / Open Source** sob a **Licença MIT**.

Você tem total liberdade para usar, copiar, modificar, mesclar, publicar, distribuir, sublicenciar e/ou vender cópias deste software, bem como enviar melhorias e novas contribuições, **desde que o aviso de direitos autorais e os créditos originais sejam mantidos** em todas as cópias ou partes substanciais do projeto.

### Texto da Licença (MIT)

```text
Copyright (c) 2026 - Autor Original do Projeto Comprimir ODT 300 DPI

É concedida permissão, gratuitamente, a qualquer pessoa que obtenha uma cópia
deste software e dos arquivos de documentação associados (o "Software"), para
lidar com o Software sem restrições, incluindo, sem limitação, os direitos
de usar, copiar, modificar, mesclar, publicar, distribuir, sublicenciar e/ou
vender cópias do Software, e permitir que as pessoas a quem o Software é
fornecido o façam, sujeito às seguintes condições:

O aviso de direitos autorais acima e este aviso de permissão deverão ser
incluídos em todas as cópias ou partes substanciais do Software.

O SOFTWARE É FORNECIDO "COMO ESTÁ", SEM GARANTIA DE QUALQUER TIPO, EXPRESSA OU
IMPLÍCITA, INCLUINDO, MAS NÃO SE LIMITANDO ÀS GARANTIAS DE COMERCIALIZAÇÃO,
ADEQUAÇÃO A UM DETERMINADO FIM E NÃO VIOLAÇÃO. EM NENHUMA CIRCUNSTÂNCIA OS
AUTORES OU TITULARES DOS DIREITOS AUTORAIS SERÃO RESPONSÁVEIS POR QUALQUER
RECLAMAÇÃO, DANOS OU OUTRA RESPONSABILIDADE, SEJA EM AÇÃO DE CONTRATO,
DELITO OU OUTRA FORMA, DECORRENTE DE, OU EM CONEXÃO COM O SOFTWARE OU O USO
OU OUTRAS NEGOCIAÇÕES NO SOFTWARE.
```

---

### 🤝 Como Contribuir

Contribuições são muito bem-vindas! Se quiser melhorar o projeto (por exemplo, adicionando suporte a `.docx`, interface gráfica ou preservação de imagens quando o arquivo final ficar maior que o original):

1. Faça um *Fork* do repositório.
2. Crie uma *Branch* para sua funcionalidade (`git checkout -b feature/minha-melhoria`).
3. Faça o *Commit* das suas alterações (`git commit -m 'Adiciona nova funcionalidade'`).
4. Envie para a *Branch* (`git push origin feature/minha-melhoria`) e abra um **Pull Request**.
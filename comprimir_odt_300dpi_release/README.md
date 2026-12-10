# Comprimir ODT (300 DPI / JPEG 80%)

Ferramenta multiplataforma (Windows e Linux) desenvolvida para otimizar o tamanho de arquivos **OpenDocument Text (`.odt`)** do LibreOffice Writer, recomprimindo imagens internas de forma seletiva e segura, sem comprometer a qualidade visual para leitura, impressão ou envio em sistemas de processo eletrônico.

---

## 📚 Documentação por Plataforma

Escolha o guia específico para o seu sistema operacional com instruções detalhadas de uso portátil (sem instalação), instalação com menu de contexto e empacotamento:

* 🪟 **[Guia para Windows (`guia_para_windows.md`)](./comprimir_odt_300dpi_release/win/guia_para_windows.md)** — Uso portátil (`.exe` ou Python), instalador via Inno Setup (`Setup_ComprimirODT300DPI.exe`) e integração com o menu de contexto do Windows Explorer.
* 🐧 **[Guia para Linux / Ubuntu-like (`guia_para_linux_e_ubuntu_like.md`)](./comprimir_odt_300dpi_release/linux/guia_para_linux_e_ubuntu_like.md)** — Uso via linha de comando, instalador automático com ambiente isolado (`install_ubuntu.sh`) e integração com GNOME Files (Nautilus) e KDE Dolphin.
* 📋 **[Changelog (`CHANGELOG.md`)](./CHANGELOG.md)** — Histórico de versões e alterações notáveis do projeto.

---

## 🎯 O que este programa faz

* **Redimensionamento inteligente (300 DPI):** lê as dimensões físicas de exibição (`svg:width` e `svg:height`) definidas no quadro (`draw:frame`) de cada imagem no `content.xml` e recalcula os pixels exatos para **300 DPI**.
* **Preservação de proporção:** calcula a escala mantendo rigorosamente o *aspect ratio* original da imagem, evitando qualquer achatamento ou distorção. Nunca amplia imagens que já estejam abaixo de 300 DPI.
* **Compressão equilibrada:** converte e regrava as imagens elegíveis em **JPEG** (`optimize=True`) com qualidade configurável (padrão **80%**) utilizando reamostragem **Lanczos** (`Image.Resampling.LANCZOS`).
* **Configuração persistente:** DPI e qualidade padrão ficam em `comprimir_odt_300dpi.json` (editável à mão ou via diálogo “Salvar como padrão”).
* **Atualização estrutural do pacote ODF:** remonta o arquivo `.odt` mantendo a integridade da estrutura ZIP (incluindo `mimetype` sem compressão, conforme especificação ODF) e atualiza os `media-type` no `META-INF/manifest.xml` para `image/jpeg`.
* **Preservação do arquivo original:** nunca sobrescreve o documento original. Gera um novo arquivo ao lado do original com o sufixo `_<dpi>dpi_q<quality>.odt` (ex.: `documento_300dpi_q80.odt`).
* **Abertura automática:** quando acionado com a flag `--open` (padrão nos atalhos de menu de contexto), abre automaticamente o documento otimizado no LibreOffice Writer ao concluir.

---

## 🚫 O que este programa NÃO faz

* **Não altera cabeçalhos e rodapés:** ignora automaticamente imagens vinculadas a `style:header`, `style:footer` e `office:master-styles` (como brasões, logotipos institucionais e marcas d'água).
* **Não comprime a capa (1ª página):** ignora imagens localizadas antes da primeira quebra de página explícita (`text:soft-page-break`) e, opcionalmente, a primeira imagem do corpo (`--skip-first-body-image`), preservando a qualidade máxima de capas e folhas de rosto.
* **Não edita texto, tabelas ou formatação:** o conteúdo textual, estilos, fontes e paginação permanecem intactos.
* **Não substitui o arquivo original:** a exclusão ou substituição do arquivo original fica sempre a critério do usuário após conferência.

---

## ⚙️ Parâmetros da Linha de Comando (CLI)

O script principal (`comprimir_odt_300dpi.py`) aceita os seguintes argumentos em qualquer sistema operacional:

| Parâmetro | Descrição | Padrão |
| :--- | :--- | :--- |
| `entrada` | Caminho do arquivo `.odt` de origem (obrigatório). | — |
| `-o`, `--saida` | Caminho customizado para o arquivo `.odt` de saída. | `<nome>_<dpi>dpi_q<quality>.odt` |
| `--dpi` | Resolução alvo em DPI para o redimensionamento. | Valor do JSON (fallback `300`) |
| `--quality` | Qualidade de compressão JPEG (de `1` a `100`). | Valor do JSON (fallback `80`) |
| `--prompt-settings` | Abre diálogo para escolher DPI e qualidade (opção de salvar como padrão). | Desativado |
| `--skip-first-body-image` | Ignora também a primeira imagem do corpo do texto (útil quando a capa não tem quebra de página explícita no XML). | Desativado |
| `--open` | Abre automaticamente o arquivo gerado no LibreOffice Writer após concluir. | Desativado |

Precedência: flags CLI → diálogo (`--prompt-settings`) → arquivo JSON → fallback 300/80.

Exemplo básico:

```bash
python comprimir_odt_300dpi.py "documento.odt" --open --skip-first-body-image
```

Exemplo com diálogo:

```bash
python comprimir_odt_300dpi.py "documento.odt" --prompt-settings --open --skip-first-body-image
```

## 🧾 Arquivo de configuração (`comprimir_odt_300dpi.json`)

```json
{
  "dpi": 300,
  "quality": 80
}
```

| Sistema | Caminho |
| :--- | :--- |
| Windows | `%LOCALAPPDATA%\ComprimirODT300DPI\comprimir_odt_300dpi.json` |
| Linux | `~/.config/comprimir-odt-300dpi/comprimir_odt_300dpi.json` |

O arquivo é criado automaticamente na primeira execução. No menu de contexto há duas ações: **valores padrão** (usa o JSON) e **DPI/qualidade personalizados…** (abre o diálogo).

---

## ⚠️ Caveats, Limitações e Boas Práticas

* **Salve o documento antes de comprimir:** o utilitário lê o arquivo `.odt` gravado no disco. Se o arquivo estiver aberto no LibreOffice Writer com alterações pendentes, pressione **Ctrl+S** antes de executar a compressão.
* **Detecção da capa sem quebra de página:** o LibreOffice só grava a tag `<text:soft-page-break/>` no `content.xml` após o documento ter sido paginado e salvo. Se a sua capa não tiver uma quebra manual de página, utilize a flag `--skip-first-body-image` (já ativada por padrão nos instaladores) e confira visualmente a primeira página do arquivo gerado.
* **Imagens com transparência (PNG/RGBA):** o formato JPEG não suporta canal alfa (transparência). Imagens transparentes no corpo do texto terão o fundo convertido para **branco sólido (`#FFFFFF`)** antes da compressão.
* **Imagens já muito compactadas:** imagens pequenas ou que já estavam fortemente comprimidas podem eventualmente apresentar variação mínima de tamanho (alguns KiB a mais) ao serem recodificadas para JPEG 80%.
* **Backup:** embora o script nunca sobrescreva o arquivo original, mantenha sempre cópias de segurança de documentos críticos.

---

## 📄 Licença e Contribuições

Este projeto é distribuído como **Software Livre / Open Source** sob a **Licença MIT**.

Você tem total liberdade para usar, copiar, modificar, mesclar, publicar, distribuir, sublicenciar e/ou vender cópias deste software, bem como enviar melhorias e novas contribuições, **desde que o aviso de direitos autorais e os créditos originais sejam mantidos** em todas as cópias ou partes substanciais do projeto.

### Texto da Licença (MIT)

```text
Copyright (c) 2026 - Samir C. Costa - Autor Original do Projeto Comprimir ODT 300 DPI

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

### 🤝 Como Contribuir

Contribuições são muito bem-vindas! Se quiser melhorar o projeto:

1. Faça um *Fork* do repositório.
2. Crie uma *Branch* para sua funcionalidade (`git checkout -b feature/minha-melhoria`).
3. Faça o *Commit* das suas alterações (`git commit -m 'Adiciona nova funcionalidade'`).
4. Envie para a *Branch* (`git push origin feature/minha-melhoria`) e abra um **Pull Request**.
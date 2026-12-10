from __future__ import annotations

import argparse
import io
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple
import xml.etree.ElementTree as ET

from PIL import Image, ImageOps


NS = {
    "office": "urn:oasis:names:tc:opendocument:xmlns:office:1.0",
    "style": "urn:oasis:names:tc:opendocument:xmlns:style:1.0",
    "text": "urn:oasis:names:tc:opendocument:xmlns:text:1.0",
    "draw": "urn:oasis:names:tc:opendocument:xmlns:drawing:1.0",
    "svg": "urn:oasis:names:tc:opendocument:xmlns:svg-compatible:1.0",
    "xlink": "http://www.w3.org/1999/xlink",
    "manifest": "urn:oasis:names:tc:opendocument:xmlns:manifest:1.0",
}

DEFAULT_DPI = 300
DEFAULT_QUALITY = 80
CONFIG_FILENAME = "comprimir_odt_300dpi.json"
MIN_DPI = 72
MIN_QUALITY = 1
MAX_QUALITY = 100

for prefix, uri in NS.items():
    ET.register_namespace(prefix, uri)


def default_config_path() -> Path:
    """Resolve o caminho do JSON de configuração (Windows / Linux / script portátil)."""
    if getattr(sys, "frozen", False):
        base = Path(sys.executable).resolve().parent
        if os.name == "nt":
            local = os.environ.get("LOCALAPPDATA")
            if local:
                return Path(local) / "ComprimirODT300DPI" / CONFIG_FILENAME
        return base / CONFIG_FILENAME

    if os.name == "nt":
        local = os.environ.get("LOCALAPPDATA")
        if local:
            return Path(local) / "ComprimirODT300DPI" / CONFIG_FILENAME
    else:
        xdg = os.environ.get("XDG_CONFIG_HOME")
        config_home = Path(xdg) if xdg else Path.home() / ".config"
        return config_home / "comprimir-odt-300dpi" / CONFIG_FILENAME

    return Path(__file__).resolve().parent / CONFIG_FILENAME


def _clamp_settings(dpi: int, quality: int) -> Tuple[int, int]:
    dpi = max(MIN_DPI, int(dpi))
    quality = min(MAX_QUALITY, max(MIN_QUALITY, int(quality)))
    return dpi, quality


def save_settings(dpi: int, quality: int, path: Optional[Path] = None) -> Path:
    """Grava DPI e qualidade no JSON de configuração."""
    dpi, quality = _clamp_settings(dpi, quality)
    cfg_path = path or default_config_path()
    cfg_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {"dpi": dpi, "quality": quality}
    cfg_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return cfg_path


def load_settings(path: Optional[Path] = None) -> Tuple[int, int]:
    """
    Lê DPI e qualidade do JSON. Se ausente/inválido, usa fallback 300/80
    e cria o arquivo com esses valores.
    """
    cfg_path = path or default_config_path()
    if cfg_path.exists():
        try:
            data = json.loads(cfg_path.read_text(encoding="utf-8"))
            dpi = int(data.get("dpi", DEFAULT_DPI))
            quality = int(data.get("quality", DEFAULT_QUALITY))
            return _clamp_settings(dpi, quality)
        except (OSError, ValueError, TypeError, json.JSONDecodeError):
            pass

    save_settings(DEFAULT_DPI, DEFAULT_QUALITY, cfg_path)
    return DEFAULT_DPI, DEFAULT_QUALITY


def prompt_dpi_quality(
    default_dpi: int = DEFAULT_DPI,
    default_quality: int = DEFAULT_QUALITY,
) -> Optional[Tuple[int, int, bool]]:
    """
    Abre diálogo tkinter para DPI e qualidade JPEG.
    Retorna (dpi, quality, save_as_default) ou None se cancelado.
    """
    try:
        import tkinter as tk
        from tkinter import messagebox, ttk
    except ImportError:
        print("[ERRO] tkinter indisponível; não foi possível abrir o diálogo de configurações.")
        return None

    result: Dict[str, Optional[Tuple[int, int, bool]]] = {"value": None}

    root = tk.Tk()
    root.title("Comprimir ODT — DPI e qualidade")
    root.resizable(False, False)
    root.attributes("-topmost", True)

    frame = ttk.Frame(root, padding=12)
    frame.grid(row=0, column=0, sticky="nsew")

    ttk.Label(frame, text="DPI:").grid(row=0, column=0, sticky="w", pady=4)
    dpi_var = tk.StringVar(value=str(default_dpi))
    dpi_entry = ttk.Entry(frame, textvariable=dpi_var, width=10)
    dpi_entry.grid(row=0, column=1, sticky="ew", pady=4, padx=(8, 0))

    ttk.Label(frame, text="Qualidade JPEG (%):").grid(row=1, column=0, sticky="w", pady=4)
    quality_var = tk.StringVar(value=str(default_quality))
    quality_entry = ttk.Entry(frame, textvariable=quality_var, width=10)
    quality_entry.grid(row=1, column=1, sticky="ew", pady=4, padx=(8, 0))

    save_var = tk.BooleanVar(value=False)
    ttk.Checkbutton(
        frame,
        text="Salvar como padrão",
        variable=save_var,
    ).grid(row=2, column=0, columnspan=2, sticky="w", pady=(8, 4))

    def on_ok() -> None:
        try:
            dpi = int(dpi_var.get().strip())
            quality = int(quality_var.get().strip())
        except ValueError:
            messagebox.showerror(
                "Valores inválidos",
                "Informe números inteiros para DPI e qualidade.",
                parent=root,
            )
            return
        if dpi < MIN_DPI:
            messagebox.showerror(
                "DPI inválido",
                f"O DPI deve ser maior ou igual a {MIN_DPI}.",
                parent=root,
            )
            return
        if quality < MIN_QUALITY or quality > MAX_QUALITY:
            messagebox.showerror(
                "Qualidade inválida",
                f"A qualidade JPEG deve estar entre {MIN_QUALITY} e {MAX_QUALITY}.",
                parent=root,
            )
            return
        result["value"] = (dpi, quality, bool(save_var.get()))
        root.destroy()

    def on_cancel() -> None:
        result["value"] = None
        root.destroy()

    buttons = ttk.Frame(frame)
    buttons.grid(row=3, column=0, columnspan=2, sticky="e", pady=(12, 0))
    ttk.Button(buttons, text="Cancelar", command=on_cancel).grid(row=0, column=0, padx=(0, 8))
    ttk.Button(buttons, text="OK", command=on_ok).grid(row=0, column=1)

    root.protocol("WM_DELETE_WINDOW", on_cancel)
    dpi_entry.focus_set()
    root.update_idletasks()
    w, h = root.winfo_width(), root.winfo_height()
    x = (root.winfo_screenwidth() - w) // 2
    y = (root.winfo_screenheight() - h) // 3
    root.geometry(f"+{x}+{y}")
    root.mainloop()
    return result["value"]


def parse_length_to_inches(value: Optional[str]) -> Optional[float]:
    """Converte medidas ODF (cm, mm, in, pt, px) para polegadas."""
    if not value:
        return None
    m = re.match(r"^\s*([+-]?\d+(?:[.,]\d+)?)\s*([a-zA-Z%]*)\s*$", value)
    if not m:
        return None
    num = float(m.group(1).replace(",", "."))
    unit = (m.group(2) or "cm").lower()

    if unit == "in":
        return num
    if unit == "cm":
        return num / 2.54
    if unit == "mm":
        return num / 25.4
    if unit == "pt":
        return num / 72.0
    if unit == "px":
        return num / 96.0
    return None


def calc_target_px_no_distortion(
    orig_w: int,
    orig_h: int,
    width_in: Optional[float],
    height_in: Optional[float],
    dpi: int = 300,
) -> Tuple[int, int]:
    """
    Calcula dimensões alvo em pixels a `dpi` mantendo a proporção exata
    do bitmap original (sem distorção) e sem ampliar além do tamanho original.
    """
    if orig_w <= 0 or orig_h <= 0:
        return max(1, orig_w), max(1, orig_h)

    aspect = orig_w / orig_h

    cand_w: Optional[float] = None
    cand_h: Optional[float] = None

    if width_in and width_in > 0:
        cand_w = width_in * dpi
    if height_in and height_in > 0:
        cand_h = height_in * dpi

    if cand_w is not None and cand_h is not None:
        target_w = min(cand_w, cand_h * aspect)
        target_h = target_w / aspect
    elif cand_w is not None:
        target_w = cand_w
        target_h = target_w / aspect
    elif cand_h is not None:
        target_h = cand_h
        target_w = target_h * aspect
    else:
        target_w = float(orig_w)
        target_h = float(orig_h)

    if target_w > orig_w or target_h > orig_h:
        scale = min(orig_w / target_w, orig_h / target_h)
        target_w *= scale
        target_h *= scale

    w_px = max(1, int(math.floor(target_w + 0.5)))
    h_px = max(1, int(math.floor(w_px / aspect + 0.5)))
    return w_px, h_px


def compress_image_bytes(
    raw_bytes: bytes,
    width_in: Optional[float],
    height_in: Optional[float],
    dpi: int = 300,
    quality: int = 80,
) -> bytes:
    """Redimensiona com Lanczos (sem distorção) e salva como JPEG na qualidade/DPI informados."""
    with Image.open(io.BytesIO(raw_bytes)) as img:
        img = ImageOps.exif_transpose(img)
        orig_w, orig_h = img.size
        target_w, target_h = calc_target_px_no_distortion(
            orig_w=orig_w,
            orig_h=orig_h,
            width_in=width_in,
            height_in=height_in,
            dpi=dpi,
        )

        if (target_w, target_h) != (orig_w, orig_h):
            img = img.resize((target_w, target_h), resample=Image.Resampling.LANCZOS)

        if img.mode in ("RGBA", "LA", "P"):
            if img.mode == "P":
                img = img.convert("RGBA")
            if "A" in img.getbands():
                bg = Image.new("RGB", img.size, (255, 255, 255))
                bg.paste(img, mask=img.split()[-1])
                img = bg
            else:
                img = img.convert("RGB")
        elif img.mode != "RGB":
            img = img.convert("RGB")

        out = io.BytesIO()
        img.save(
            out,
            format="JPEG",
            quality=quality,
            optimize=True,
            dpi=(dpi, dpi),
        )
        return out.getvalue()


def collect_header_footer_hrefs(
    styles_xml_bytes: Optional[bytes],
    content_xml_bytes: Optional[bytes],
) -> Set[str]:
    """Coleta caminhos de imagens referenciadas dentro de cabeçalhos, rodapés ou estilos de página."""
    blocked: Set[str] = set()
    for xml_bytes in (styles_xml_bytes, content_xml_bytes):
        if not xml_bytes:
            continue
        root = ET.fromstring(xml_bytes)
        for parent_xpath in (
            ".//office:master-styles//draw:image",
            ".//style:header//draw:image",
            ".//style:footer//draw:image",
            ".//style:header-left//draw:image",
            ".//style:footer-left//draw:image",
            ".//style:header-first//draw:image",
            ".//style:footer-first//draw:image",
        ):
            for elem in root.findall(parent_xpath, NS):
                href = elem.attrib.get(f"{{{NS['xlink']}}}href")
                if href:
                    blocked.add(href.lstrip("./"))
    return blocked


def collect_body_frames_and_first_page(
    content_xml_bytes: bytes,
    blocked_hrefs: Set[str],
    skip_first_body_image: bool = False,
) -> Tuple[List[Tuple[str, Optional[float], Optional[float]]], Set[str]]:
    """
    Percorre o corpo do documento (<office:body><office:text>) em ordem:
    - Identifica imagens na 1ª página (antes da primeira quebra de página explícita).
    - Coleta (href, width_in, height_in) das imagens elegíveis do corpo.
    """
    root = ET.fromstring(content_xml_bytes)
    text_body = root.find(".//office:body/office:text", NS)
    if text_body is None:
        return [], set()

    first_page_hrefs: Set[str] = set()
    targets: List[Tuple[str, Optional[float], Optional[float]]] = []
    seen_hrefs: Set[str] = set()

    page_num = 1
    body_img_count = 0

    def walk(node: ET.Element) -> None:
        nonlocal page_num, body_img_count

        if node.tag == f"{{{NS['text']}}}soft-page-break":
            page_num += 1
            return

        if node.tag == f"{{{NS['draw']}}}frame":
            w_in = parse_length_to_inches(node.attrib.get(f"{{{NS['svg']}}}width"))
            h_in = parse_length_to_inches(node.attrib.get(f"{{{NS['svg']}}}height"))

            for img_elem in node.findall(".//draw:image", NS):
                href = img_elem.attrib.get(f"{{{NS['xlink']}}}href")
                if not href:
                    continue
                norm_href = href.lstrip("./")
                if norm_href in blocked_hrefs:
                    continue

                body_img_count += 1
                is_first_page = (page_num == 1) or (skip_first_body_image and body_img_count == 1)

                if is_first_page:
                    first_page_hrefs.add(norm_href)
                    continue

                if norm_href not in seen_hrefs:
                    seen_hrefs.add(norm_href)
                    targets.append((norm_href, w_in, h_in))
            return

        for child in list(node):
            walk(child)

    walk(text_body)
    return targets, first_page_hrefs


def update_manifest_for_jpeg(manifest_bytes: bytes, converted_hrefs: Set[str]) -> bytes:
    """Atualiza o media-type no META-INF/manifest.xml para image/jpeg nas imagens convertidas."""
    if not converted_hrefs:
        return manifest_bytes

    root = ET.fromstring(manifest_bytes)
    for entry in root.findall("manifest:file-entry", NS):
        full_path = (entry.attrib.get(f"{{{NS['manifest']}}}full-path") or "").lstrip("./")
        if full_path in converted_hrefs:
            entry.set(f"{{{NS['manifest']}}}media-type", "image/jpeg")

    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def open_in_libreoffice(odt_path: Path) -> None:
    """Abre o arquivo .odt gerado no LibreOffice Writer (ou app padrão associado)."""
    resolved = odt_path.resolve()
    candidates = [
        Path(r"C:\Program Files\LibreOffice\program\soffice.exe"),
        Path(r"C:\Program Files (x86)\LibreOffice\program\soffice.exe"),
    ]
    soffice = next((p for p in candidates if p.exists()), None)

    if soffice is not None:
        subprocess.Popen([str(soffice), "--writer", str(resolved)], close_fds=True)
    elif os.name == "nt":
        os.startfile(str(resolved))  # type: ignore[attr-defined]


def process_odt(
    input_odt: Path,
    output_odt: Path,
    dpi: int = 300,
    quality: int = 80,
    skip_first_body_image: bool = False,
    auto_open: bool = False,
) -> Path:
    if not input_odt.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {input_odt}")

    with zipfile.ZipFile(input_odt, "r") as zin:
        names = zin.namelist()
        content_bytes = zin.read("content.xml") if "content.xml" in names else b""
        styles_bytes = zin.read("styles.xml") if "styles.xml" in names else b""
        manifest_bytes = zin.read("META-INF/manifest.xml") if "META-INF/manifest.xml" in names else None

        blocked_hrefs = collect_header_footer_hrefs(styles_bytes, content_bytes)
        targets, first_page_hrefs = collect_body_frames_and_first_page(
            content_xml_bytes=content_bytes,
            blocked_hrefs=blocked_hrefs,
            skip_first_body_image=skip_first_body_image,
        )

        target_map: Dict[str, Tuple[Optional[float], Optional[float]]] = {
            href: (w_in, h_in) for href, w_in, h_in in targets
        }

        converted_blobs: Dict[str, bytes] = {}
        converted_hrefs: Set[str] = set()

        for href, (w_in, h_in) in target_map.items():
            zip_member = href if href in names else (f"./{href}" if f"./{href}" in names else None)
            if not zip_member:
                print(f"[AVISO] Imagem não encontrada no pacote: {href}")
                continue

            orig_data = zin.read(zip_member)
            orig_len = len(orig_data)
            try:
                new_data = compress_image_bytes(
                    raw_bytes=orig_data,
                    width_in=w_in,
                    height_in=h_in,
                    dpi=dpi,
                    quality=quality,
                )
            except Exception as exc:
                print(f"[ERRO] Falha ao processar '{href}': {exc}")
                continue

            converted_blobs[zip_member] = new_data
            converted_hrefs.add(href)
            new_len = len(new_data)
            pct = ((orig_len - new_len) / orig_len * 100.0) if orig_len > 0 else 0.0
            print(f"[OK] {href}: {orig_len // 1024} KiB -> {new_len // 1024} KiB ({pct:+.1f}%)")

        output_odt.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(delete=False, suffix=".odt", dir=str(output_odt.parent)) as tmp:
            tmp_path = Path(tmp.name)

        try:
            with zipfile.ZipFile(tmp_path, "w", compression=zipfile.ZIP_DEFLATED) as zout:
                for item in zin.infolist():
                    if item.filename in converted_blobs:
                        data = converted_blobs[item.filename]
                    elif item.filename == "META-INF/manifest.xml" and manifest_bytes is not None:
                        data = update_manifest_for_jpeg(manifest_bytes, converted_hrefs)
                    else:
                        data = zin.read(item.filename)

                    new_info = zipfile.ZipInfo(filename=item.filename, date_time=item.date_time)
                    new_info.compress_type = (
                        zipfile.ZIP_STORED if item.filename == "mimetype" else zipfile.ZIP_DEFLATED
                    )
                    zout.writestr(new_info, data)

            shutil.move(str(tmp_path), str(output_odt))
        finally:
            if tmp_path.exists():
                tmp_path.unlink(missing_ok=True)

    resolved_out = output_odt.resolve()
    print("\nResumo:")
    print(f"- Arquivo salvo em: {resolved_out}")
    print(f"- Pasta de destino: {resolved_out.parent}")
    print(f"- Imagens comprimidas (corpo, {dpi} DPI, JPEG {quality}%, Lanczos): {len(converted_hrefs)}")
    print(f"- Ignoradas na 1ª página/capa: {len(first_page_hrefs)}")
    print(f"- Ignoradas em cabeçalho/rodapé/estilos: {len(blocked_hrefs)}")

    if auto_open:
        print(f"- Abrindo arquivo gerado: {resolved_out}")
        open_in_libreoffice(resolved_out)

    return resolved_out


def main() -> None:
    cfg_dpi, cfg_quality = load_settings()

    parser = argparse.ArgumentParser(
        description=(
            "Comprime imagens do corpo de um .odt (Lanczos, JPEG) sem distorcer. "
            f"Padrões vêm de {CONFIG_FILENAME} (fallback {DEFAULT_DPI} DPI / JPEG {DEFAULT_QUALITY}%)."
        )
    )
    parser.add_argument("entrada", type=Path, help="Caminho do arquivo .odt de entrada")
    parser.add_argument(
        "-o",
        "--saida",
        type=Path,
        default=None,
        help="Caminho do .odt de saída (padrão: <nome>_<dpi>dpi_q<quality>.odt)",
    )
    parser.add_argument(
        "--dpi",
        type=int,
        default=None,
        help=f"Resolução alvo em DPI (padrão do config: {cfg_dpi})",
    )
    parser.add_argument(
        "--quality",
        type=int,
        default=None,
        help=f"Qualidade JPEG 1-100 (padrão do config: {cfg_quality})",
    )
    parser.add_argument(
        "--prompt-settings",
        action="store_true",
        help="Abre diálogo para escolher DPI e qualidade JPEG antes de comprimir",
    )
    parser.add_argument(
        "--skip-first-body-image",
        action="store_true",
        help="Ignora também a primeira imagem do corpo caso a capa não tenha quebra explícita no XML",
    )
    parser.add_argument(
        "--open",
        dest="auto_open",
        action="store_true",
        help="Abre automaticamente o arquivo .odt comprimido após concluir",
    )
    args = parser.parse_args()

    dpi = cfg_dpi if args.dpi is None else args.dpi
    quality = cfg_quality if args.quality is None else args.quality

    if args.prompt_settings:
        prompted = prompt_dpi_quality(default_dpi=dpi, default_quality=quality)
        if prompted is None:
            print("Operação cancelada pelo usuário.")
            sys.exit(0)
        dpi, quality, save_as_default = prompted
        if save_as_default:
            saved = save_settings(dpi, quality)
            print(f"Padrões salvos em: {saved}")

    dpi, quality = _clamp_settings(dpi, quality)
    saida = args.saida or args.entrada.with_name(f"{args.entrada.stem}_{dpi}dpi_q{quality}.odt")
    process_odt(
        input_odt=args.entrada,
        output_odt=saida,
        dpi=dpi,
        quality=quality,
        skip_first_body_image=args.skip_first_body_image,
        auto_open=args.auto_open,
    )


if __name__ == "__main__":
    main()
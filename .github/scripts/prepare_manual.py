from pathlib import Path
import hashlib
import io
import shutil
import tempfile
import urllib.request
import zipfile

ROOT = Path.cwd()
URL = "https://github.com/sbarria1209-droid/H2S_Manual_Fase1/releases/download/v0.2-fase1/H2S_Manual_Fase1.zip"
EXPECTED = "774c176dbc96e8d76e838fe5492ffb8cbc741c098c25cdd0cd2010fd7fb09d44"
FOLDERS = ["01_Documentos_Fase1", "02_Prototipo_Navegable", "BAMBULAB_H2S_MANUAL", "_herramientas"]
if not (ROOT / "02_Prototipo_Navegable").is_dir():
    with urllib.request.urlopen(URL, timeout=120) as response:
        payload = response.read()
    if hashlib.sha256(payload).hexdigest() != EXPECTED:
        raise RuntimeError("El ZIP no coincide con el archivo original verificado")
    with tempfile.TemporaryDirectory() as temp:
        temp_path = Path(temp)
        with zipfile.ZipFile(io.BytesIO(payload)) as archive:
            for item in archive.infolist():
                target = (temp_path / item.filename).resolve()
                if not target.is_relative_to(temp_path.resolve()):
                    raise RuntimeError("Ruta de ZIP no permitida")
            archive.extractall(temp_path)
        source = temp_path / "H2S_Manual_Fase1"
        for item in source.iterdir():
            target = ROOT / item.name
            if item.is_dir():
                shutil.copytree(item, target, dirs_exist_ok=True)
            else:
                shutil.copy2(item, target)

prototype = ROOT / "02_Prototipo_Navegable"
old_entry = prototype / "index.html"
entry = prototype / "Manual-H2S.html"
if old_entry.exists():
    old_entry.rename(entry)
for folder in FOLDERS:
    for path in (ROOT / folder).rglob("*"):
        if path.is_file() and path.suffix.lower() in {".html", ".md", ".js", ".txt", ".csv", ".json"}:
            content = path.read_text(encoding="utf-8")
            updated = content.replace("index.html", "Manual-H2S.html")
            if updated != content:
                path.write_text(updated, encoding="utf-8")
for name in ["00_LEEME.html", "LEEME.md"]:
    path = ROOT / name
    path.write_text(path.read_text(encoding="utf-8").replace("index.html", "Manual-H2S.html"), encoding="utf-8")
html = entry.read_text(encoding="utf-8")
html = html.replace("<title>Manual Bambu Lab H2S</title>", "<title>Manual H2S</title>")
html = html.replace("<b>Manual Bambu Lab H2S</b>", "<b>Manual H2S</b>")
entry.write_text(html, encoding="utf-8")
redirect = """<!doctype html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Manual H2S</title>
<meta http-equiv="refresh" content="0; url=02_Prototipo_Navegable/Manual-H2S.html">
</head><body><p><a href="02_Prototipo_Navegable/Manual-H2S.html">Abrir Manual H2S</a></p></body></html>
"""
(ROOT / "Manual-H2S.html").write_text(redirect, encoding="utf-8")
(ROOT / "index.html").write_text(redirect, encoding="utf-8")
(ROOT / ".nojekyll").touch()
(ROOT / "README.md").write_text("""# Manual H2S

**[ABRIR MANUAL H2S EN EL NAVEGADOR](https://sbarria1209-droid.github.io/H2S_Manual_Fase1/Manual-H2S.html)**

Página web pública y compartible. No requiere descargar el ZIP, instalar programas ni iniciar sesión.

El manual abre directamente con sus imágenes, guías, navegación y documentos relacionados.

## Archivos del manual

- `02_Prototipo_Navegable/Manual-H2S.html`: página principal del manual.
- `02_Prototipo_Navegable/assets/` y `data/`: estilos, código y datos.
- `BAMBULAB_H2S_MANUAL/`: imágenes.
- `01_Documentos_Fase1/`: documentación.
- `_herramientas/`: herramientas originales.

Todos los archivos y carpetas del paquete están guardados en este repositorio.
El ZIP original se conserva en [Releases](https://github.com/sbarria1209-droid/H2S_Manual_Fase1/releases/tag/v0.2-fase1).

Las imágenes y marcas pertenecen a sus respectivos titulares. Se conservan los avisos y atribuciones del paquete original.
""", encoding="utf-8")
site = ROOT / "_site"
site.mkdir(exist_ok=True)
for name in FOLDERS + ["00_LEEME.html", "LEEME.md", "Manual-H2S.html", "index.html", ".nojekyll"]:
    source = ROOT / name
    if source.is_dir():
        shutil.copytree(source, site / name, dirs_exist_ok=True)
    else:
        shutil.copy2(source, site / name)
print("Manual H2S preparado con todas sus carpetas.")

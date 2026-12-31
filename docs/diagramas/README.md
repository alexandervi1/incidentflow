# Diagramas del proyecto

Diagramas del informe y del README, en PNG listo para imprimir y con su fuente
Mermaid para poder editarlos.

| Figura | PNG | Fuente |
|---|---|---|
| 2.1 Flujo actual del registro (manual) | `figura-2-1-flujo-actual.png` | `figura-2-1-flujo-actual.mmd` |
| 4.1 Contenedores, red y volumen | `figura-4-1-contenedores.png` | `figura-4-1-contenedores.mmd` |
| 4.2 Flujo de una petición | `figura-4-2-flujo-peticion.png` | `figura-4-2-flujo-peticion.mmd` |

Los `.mmd` empiezan con `%%{init: {'theme':'neutral'}}%%` para que la impresión
en blanco y negro conserve el contraste.

## Regenerar un PNG

Con conexión a internet, Kroki renderiza el Mermaid sin instalar nada:

```bash
python - <<'PY'
import base64, zlib, urllib.request, pathlib
for mmd in pathlib.Path("docs/diagramas").glob("*.mmd"):
    src = mmd.read_text(encoding="utf-8").encode()
    enc = base64.urlsafe_b64encode(zlib.compress(src, 9)).decode()
    req = urllib.request.Request(
        "https://kroki.io/mermaid/png/" + enc,
        headers={"User-Agent": "incidentflow-docs"},
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        mmd.with_suffix(".png").write_bytes(r.read())
    print("ok", mmd.name)
PY
```

Alternativa sin scripts: pegar el `.mmd` en <https://mermaid.live>, elegir tema
*neutral* y exportar PNG.

Los tres diagramas del informe están exportados; si cambia el proceso o el
stack, se edita el `.mmd` y se vuelve a correr el bloque anterior.

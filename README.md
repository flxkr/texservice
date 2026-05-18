# texservice

FastAPI microservice that renders CVs (`altacv`, `moderncv`) to PDF from structured JSON. Input is validated against a Pydantic schema, rendered via Jinja2 into a `.tex` file, and compiled with `latexmk`.

## Endpoints

| Method | Path       | Description                                   |
|--------|------------|-----------------------------------------------|
| GET    | `/health`  | Liveness probe — returns `{"ok": true}`.       |
| POST   | `/render`  | Render a CV. Returns `application/pdf` on success, or `422` with `{"message", "returncode", "log_tail"}` on LaTeX failure. |

### Request body
```json
{
  "template": "altacv",          // "altacv" or "moderncv"
  "engine":   "xelatex",         // "xelatex" | "pdflatex" | "lualatex"
  "data": { ... }                // CVData — see src/texservice/schema.py
}
```
A complete example is in `examples/sample.json`.

## Run — local (uv)

Requires a host TeX Live with `latexmk`, `xelatex`/`pdflatex`, and `moderncv`. `altacv` is vendored.

```bash
uv sync
uv run uvicorn texservice.app:app --host 0.0.0.0 --port 8000
```

## Run — Docker

The image bundles a lean TeX Live (xetex + latex-extra + fonts), so no host LaTeX install is needed.

```bash
docker build -t texservice .
docker run --rm -p 8000:8000 texservice
```

Or with Compose (adds healthcheck, read-only rootfs, dropped caps, mem/cpu limits):
```bash
docker compose up --build -d
docker compose logs -f texservice   # tail logs
docker compose down                  # stop
```

## Call

```bash
curl -X POST http://localhost:8000/render \
     -H 'content-type: application/json' \
     --data @examples/sample.json \
     -o out.pdf
open out.pdf
```

Switch templates by setting `"template": "moderncv"` (and `"engine": "pdflatex"`) in the JSON body.

On compile failure:
```bash
curl -sS -X POST http://localhost:8000/render \
     -H 'content-type: application/json' \
     --data @examples/sample.json | jq .
# { "detail": { "message": "latex compile failed", "returncode": 1, "log_tail": "..." } }
```

## Layout
```
src/texservice/
  schema.py     # Pydantic models (CVData, RenderRequest)
  render.py     # Jinja2 env (<< >> / <% %> delimiters), |tex escape filter
  compile.py    # latexmk runner, copies template assets into a tmpdir
  app.py        # FastAPI app
templates/
  altacv/       # cv.tex.j2 + vendored altacv.cls (pdfx disabled for TL ≤ 2020 compat) + pubs-*.bbx/.cbx
  moderncv/     # cv.tex.j2 (uses system moderncv)
examples/sample.json
Dockerfile
```

from __future__ import annotations

import tempfile
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import Response

from .compile import compile_tex
from .render import render_tex
from .schema import RenderRequest

app = FastAPI(title="texservice", version="0.1.0")


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/render")
def render(req: RenderRequest):
    try:
        tex = render_tex(req.template, req.data)
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"template render error: {e}")

    with tempfile.TemporaryDirectory(prefix="texservice-") as tmp:
        result = compile_tex(
            tex_source=tex,
            template=req.template,
            engine=req.engine,
            workdir=Path(tmp),
        )
        if result.pdf is None:
            tail = "\n".join(result.log.splitlines()[-60:])
            raise HTTPException(
                status_code=422,
                detail={"message": "latex compile failed", "returncode": result.returncode, "log_tail": tail},
            )
        return Response(content=result.pdf, media_type="application/pdf")

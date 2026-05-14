from __future__ import annotations

import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

from .render import TEMPLATES_DIR


@dataclass
class CompileResult:
    pdf: bytes | None
    log: str
    returncode: int


def compile_tex(
    tex_source: str,
    template: str,
    engine: str = "xelatex",
    timeout: int = 30,
    workdir: Path | None = None,
) -> CompileResult:
    """Compile tex_source into a PDF. Copies template assets (.cls/.bbx/...) into workdir."""
    if workdir is None:
        raise ValueError("workdir is required")

    workdir.mkdir(parents=True, exist_ok=True)

    tpl_dir = TEMPLATES_DIR / template
    if tpl_dir.is_dir():
        for asset in tpl_dir.iterdir():
            if asset.name.endswith(".j2"):
                continue
            shutil.copy(asset, workdir / asset.name)

    tex_path = workdir / "cv.tex"
    tex_path.write_text(tex_source, encoding="utf-8")

    cmd = [
        "latexmk",
        f"-{engine}",
        "-interaction=nonstopmode",
        "-halt-on-error",
        "-no-shell-escape",
        "-file-line-error",
        "cv.tex",
    ]
    try:
        proc = subprocess.run(
            cmd,
            cwd=workdir,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired as e:
        return CompileResult(pdf=None, log=f"timeout after {timeout}s\n{e.stdout or ''}", returncode=124)

    log = (proc.stdout or "") + "\n" + (proc.stderr or "")
    log_file = workdir / "cv.log"
    if log_file.exists():
        log = log_file.read_text(errors="replace")

    pdf_path = workdir / "cv.pdf"
    pdf_bytes = pdf_path.read_bytes() if pdf_path.exists() else None
    return CompileResult(pdf=pdf_bytes, log=log, returncode=proc.returncode)

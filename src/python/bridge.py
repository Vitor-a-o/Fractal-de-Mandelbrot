"""
Ponte Python <-> C usando ctypes.

Este módulo encapsula o carregamento da biblioteca compartilhada em C e
expõe um serviço simples para renderização do conjunto de Mandelbrot.
"""

from __future__ import annotations

import ctypes
import os
from pathlib import Path


class MandelbrotService:
    """Serviço de renderização que delega o cálculo para a biblioteca em C."""

    def __init__(self, library_path: str | None = None) -> None:
        resolved_path = self._resolve_library_path(library_path)
        self._lib = ctypes.CDLL(str(resolved_path))

        self._lib.mandelbrot_render.argtypes = [
            ctypes.POINTER(ctypes.c_uint8),
            ctypes.c_int,
            ctypes.c_int,
            ctypes.c_double,
            ctypes.c_double,
            ctypes.c_double,
            ctypes.c_int,
        ]
        self._lib.mandelbrot_render.restype = None

    @staticmethod
    def _resolve_library_path(explicit_path: str | None) -> Path:
        """Resolve o caminho da biblioteca por prioridade: argumento, env, padrão."""
        if explicit_path:
            candidate = Path(explicit_path).expanduser().resolve()
        elif os.getenv("MANDELBROT_LIB_PATH"):
            candidate = Path(os.environ["MANDELBROT_LIB_PATH"]).expanduser().resolve()
        else:
            repo_root = Path(__file__).resolve().parents[2]
            candidate = (repo_root / "build" / "libmandelbrot.so").resolve()

        if not candidate.exists():
            raise FileNotFoundError(
                f"Biblioteca C não encontrada em: {candidate}. "
                "Execute `make build` antes de rodar a interface."
            )
        return candidate

    def render(
        self,
        width: int,
        height: int,
        center_x: float,
        center_y: float,
        scale: float,
        max_iterations: int,
    ) -> bytes:
        """Retorna bytes RGB (P6 sem cabeçalho), na ordem linha a linha."""
        if width <= 0 or height <= 0:
            raise ValueError("width e height devem ser positivos")
        if scale <= 0:
            raise ValueError("scale deve ser positivo")
        if max_iterations <= 0:
            raise ValueError("max_iterations deve ser positivo")

        size = width * height * 3
        buffer = (ctypes.c_uint8 * size)()

        self._lib.mandelbrot_render(
            buffer,
            width,
            height,
            center_x,
            center_y,
            scale,
            max_iterations,
        )

        return bytes(buffer)

    def write_ppm(
        self,
        output_path: str | Path,
        width: int,
        height: int,
        center_x: float,
        center_y: float,
        scale: float,
        max_iterations: int,
    ) -> Path:
        """Gera um arquivo PPM em disco, útil para execução sem interface gráfica."""
        rgb_data = self.render(width, height, center_x, center_y, scale, max_iterations)
        output = Path(output_path)
        output.parent.mkdir(parents=True, exist_ok=True)

        with output.open("wb") as fp:
            header = f"P6\n{width} {height}\n255\n".encode("ascii")
            fp.write(header)
            fp.write(rgb_data)
        return output

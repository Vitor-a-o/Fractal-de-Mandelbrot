#!/usr/bin/env python3

from __future__ import annotations

import argparse
from pathlib import Path

from bridge import MandelbrotService


def rgb_to_photoimage(rgb_data: bytes, width: int, height: int):
    """Converte bytes RGB em objeto PhotoImage via stream PPM bruto."""
    import tkinter as tk

    ppm_data = f"P6\n{width} {height}\n255\n".encode("ascii") + rgb_data
    return tk.PhotoImage(data=ppm_data, format="PPM")


class MandelbrotApp:
    """UI simples para controlar parâmetros de renderização."""

    def __init__(self, service: MandelbrotService, args: argparse.Namespace) -> None:
        import tkinter as tk
        from tkinter import messagebox

        self._tk = tk
        self._messagebox = messagebox
        self._service = service
        self._args = args

        self.root = tk.Tk()
        self.root.title("Mandelbrot (Python UI + C Compute)")
        self.root.geometry("980x760")

        self._photo = None
        self._build_layout()
        self.render_image()

    def _build_layout(self) -> None:
        tk = self._tk

        controls = tk.Frame(self.root, padx=10, pady=10)
        controls.pack(fill="x")

        self.center_x_var = tk.StringVar(value=str(self._args.center_x))
        self.center_y_var = tk.StringVar(value=str(self._args.center_y))
        self.scale_var = tk.StringVar(value=str(self._args.scale))
        self.iter_var = tk.StringVar(value=str(self._args.max_iter))

        fields = [
            ("Centro X", self.center_x_var),
            ("Centro Y", self.center_y_var),
            ("Escala", self.scale_var),
            ("Iterações", self.iter_var),
        ]

        for col, (label, var) in enumerate(fields):
            tk.Label(controls, text=label).grid(row=0, column=col * 2, sticky="w", padx=(0, 4))
            tk.Entry(controls, textvariable=var, width=12).grid(
                row=0, column=col * 2 + 1, sticky="w", padx=(0, 12)
            )

        tk.Button(controls, text="Renderizar", command=self.render_image).grid(
            row=0, column=len(fields) * 2, padx=(6, 0)
        )

        self.status_var = tk.StringVar(value="Pronto")
        tk.Label(self.root, textvariable=self.status_var, anchor="w", padx=10).pack(fill="x")

        image_frame = tk.Frame(self.root, bd=1, relief="sunken")
        image_frame.pack(fill="both", expand=True, padx=10, pady=10)

        self.image_label = tk.Label(image_frame, text="Gerando imagem...")
        self.image_label.pack(expand=True)

    def render_image(self) -> None:
        try:
            center_x = float(self.center_x_var.get())
            center_y = float(self.center_y_var.get())
            scale = float(self.scale_var.get())
            max_iter = int(self.iter_var.get())
        except ValueError:
            self._messagebox.showerror("Parâmetros inválidos", "Use valores numéricos válidos.")
            return

        width = self._args.width
        height = self._args.height

        self.status_var.set("Renderizando...")
        self.root.update_idletasks()

        try:
            rgb_data = self._service.render(
                width=width,
                height=height,
                center_x=center_x,
                center_y=center_y,
                scale=scale,
                max_iterations=max_iter,
            )
        except Exception as exc:
            self._messagebox.showerror("Falha na renderização", str(exc))
            return

        self._photo = rgb_to_photoimage(rgb_data, width, height)
        self.image_label.configure(image=self._photo, text="")
        self.status_var.set(
            f"Imagem {width}x{height} renderizada | centro=({center_x}, {center_y}) | escala={scale}"
        )

    def run(self) -> None:
        self.root.mainloop()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Mandelbrot com interface Python (Tkinter) e cálculo em C."
    )
    parser.add_argument("--lib", dest="lib_path", default=None, help="Caminho da biblioteca libmandelbrot.so")
    parser.add_argument("--headless", action="store_true", help="Executa sem interface e salva PPM")
    parser.add_argument("--output", default="output/caso_estudo.ppm", help="Arquivo de saída no modo headless")
    parser.add_argument("--width", type=int, default=900, help="Largura da imagem")
    parser.add_argument("--height", type=int, default=600, help="Altura da imagem")
    parser.add_argument("--center-x", type=float, default=-0.5, help="Centro X no plano complexo")
    parser.add_argument("--center-y", type=float, default=0.0, help="Centro Y no plano complexo")
    parser.add_argument("--scale", type=float, default=1.5, help="Metade da largura da janela no plano complexo")
    parser.add_argument("--max-iter", type=int, default=300, help="Número máximo de iterações")
    return parser.parse_args()


def run_headless(service: MandelbrotService, args: argparse.Namespace) -> None:
    output_path = Path(args.output)
    final_path = service.write_ppm(
        output_path=output_path,
        width=args.width,
        height=args.height,
        center_x=args.center_x,
        center_y=args.center_y,
        scale=args.scale,
        max_iterations=args.max_iter,
    )
    print(f"Imagem gerada em: {final_path}")


def main() -> None:
    args = parse_args()
    service = MandelbrotService(args.lib_path)

    if args.headless:
        run_headless(service, args)
        return

    try:
        import tkinter  # noqa: F401
    except ModuleNotFoundError as exc:
        raise SystemExit(
            "Erro: módulo tkinter não encontrado.\n"
            "Alternativa sem interface: make run-case"
        ) from exc

    app = MandelbrotApp(service, args)
    app.run()


if __name__ == "__main__":
    main()

# Trabalho Final CLP - Mandelbrot com Duas Linguagens

Este repositório implementa uma aplicação gráfica usando **duas linguagens**:

- **Python**: interface com o usuário e apresentação da imagem (Tkinter).
- **C**: serviço de cálculo do fractal de Mandelbrot.

A integração entre as linguagens é feita via **`ctypes`**, carregando uma biblioteca compartilhada (`.so`) compilada em C.

## Estrutura do Repositório

- `src/c/mandelbrot.h`: interface pública do serviço de cálculo.
- `src/c/mandelbrot.c`: implementação do renderizador Mandelbrot em C.
- `src/python/bridge.py`: ponte Python/C com `ctypes`.
- `src/python/main.py`: aplicação principal (modo gráfico e modo headless).
- `docs/documentacao.pdf`: documentação em PDF.
- `Makefile`: automação de compilação e execução.

## Requisitos

- `gcc`
- `make`
- `python3`
- `tkinter` (Fedora: `sudo dnf install python3-tkinter`)

## Como Compilar

```bash
make build
```

Isso gera a biblioteca compartilhada em:

- `build/libmandelbrot.so`
- `build/mandelbrot_app`

## Como Executar

1. Interface gráfica:

```bash
make run
```

2. Caso de estudo (sem interface, gera imagem PPM):

```bash
make run-case
```

Saída do caso de estudo:

- `output/caso_estudo.ppm`

## Limpar o build

```bash
make clean
```

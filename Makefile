SHELL := /bin/bash

CC := gcc
CFLAGS := -O2 -Wall -Wextra -Wpedantic -std=c11 -fPIC
LDFLAGS := -shared -lm

PYTHON := python3
BUILD_DIR := build
OUTPUT_DIR := output
DOCS_DIR := docs

LIB := $(BUILD_DIR)/libmandelbrot.so
APP_WRAPPER := $(BUILD_DIR)/mandelbrot_app
DOC_TXT := $(DOCS_DIR)/documentacao.txt
DOC_PDF := $(DOCS_DIR)/documentacao.pdf
CASE_IMAGE := $(OUTPUT_DIR)/caso_estudo.ppm

.PHONY: all build run run-case docs clean

all: build

# Gera o artefato executável do serviço de cálculo em C (biblioteca compartilhada).
build: $(LIB) $(APP_WRAPPER)

$(BUILD_DIR)/.dir:
	mkdir -p $(BUILD_DIR)
	touch $(BUILD_DIR)/.dir

$(LIB): src/c/mandelbrot.c src/c/mandelbrot.h | $(BUILD_DIR)/.dir
	$(CC) $(CFLAGS) src/c/mandelbrot.c -o $(LIB) $(LDFLAGS)

$(APP_WRAPPER): src/python/main.py | $(BUILD_DIR)/.dir
	printf '%s\n' '#!/usr/bin/env bash' \
		'ROOT_DIR="$$(cd "$$(dirname "$$0")/.." && pwd)"' \
		'MANDELBROT_LIB_PATH="$$ROOT_DIR/build/libmandelbrot.so" exec python3 "$$ROOT_DIR/src/python/main.py" "$$@"' \
		> $(APP_WRAPPER)
	chmod +x $(APP_WRAPPER)

# Executa a interface gráfica em Python.
run: build
	@$(PYTHON) -c "import tkinter" >/dev/null 2>&1 || { echo "Tkinter não encontrado. Por favor, instale-o para rodar a interface gráfica."; exit 1; }
	$(APP_WRAPPER)

# Caso de estudo: renderização headless com parâmetros fixos.
run-case: build
	mkdir -p $(OUTPUT_DIR)
	$(APP_WRAPPER) \
		--headless \
		--output "$(CASE_IMAGE)" \
		--width 1280 \
		--height 720 \
		--center-x -0.74364388703 \
		--center-y 0.13182590421 \
		--scale 0.0006 \
		--max-iter 450
	@echo "Imagem do caso de estudo gerada em $(CASE_IMAGE)"

clean:
	rm -rf $(BUILD_DIR) $(CASE_IMAGE)

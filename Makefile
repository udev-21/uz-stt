# Build and install uz-stt from source (Linux and macOS).
#   make                       build
#   make install               install to /usr/local (may need sudo)
#   make install PREFIX=$HOME/.local
#   make uninstall

PREFIX  ?= /usr/local
DESTDIR ?=
BIN     := $(DESTDIR)$(PREFIX)/bin
LIBEXEC := $(DESTDIR)$(PREFIX)/libexec/uz-stt
SHARE   := $(DESTDIR)$(PREFIX)/share/uz-stt

.PHONY: all build check install uninstall clean

all: build

check:
	@command -v cargo >/dev/null || { echo "cargo not found: install Rust from https://rustup.rs"; exit 1; }
	@command -v ffmpeg >/dev/null || echo "warning: ffmpeg not found; uz-stt needs it at run time (apt install ffmpeg / brew install ffmpeg)"
	@command -v uv >/dev/null || echo "note: uv not found; it is needed only for uz-stt-dictate (https://docs.astral.sh/uv/)"

build: check
	cargo build --release

install: build
	install -d "$(BIN)" "$(LIBEXEC)" "$(SHARE)/models"
	install -m 755 target/release/uz-stt "$(LIBEXEC)/uz-stt"
	install -m 644 models/* "$(SHARE)/models/"
	install -m 755 scripts/dictate.py "$(BIN)/uz-stt-dictate"
	printf '#!/bin/sh\nMODELS_DIR="$${MODELS_DIR:-$(PREFIX)/share/uz-stt/models}" exec "$(PREFIX)/libexec/uz-stt/uz-stt" "$$@"\n' > "$(BIN)/uz-stt"
	chmod 755 "$(BIN)/uz-stt"
	@echo
	@echo "Installed. Run: uz-stt          (then, in another terminal: uz-stt-dictate)"
	@case ":$$PATH:" in *":$(PREFIX)/bin:"*) ;; *) echo "Add $(PREFIX)/bin to your PATH.";; esac

uninstall:
	rm -f "$(BIN)/uz-stt" "$(BIN)/uz-stt-dictate"
	rm -rf "$(LIBEXEC)" "$(SHARE)"

clean:
	cargo clean

# uz-stt

Local Uzbek speech-to-text. Runs on CPU, offline, no API keys. Built on [tinyasr](https://github.com/dkaraush/tinyasr)
(the model behind Telegram's voice dictation). Output uses the new Uzbek Latin alphabet (`ş ç ö ğ`);
set `ALPHABET=old` for `sh ch o' g'`.

## Quick start (Linux x86_64)

Needs `ffmpeg`. Download `uz-stt-0.0.1-linux-x86_64.tar.gz` from the
[releases](https://github.com/udev-21/uz-stt/releases), then:

```bash
tar xzf uz-stt-0.0.1-linux-x86_64.tar.gz && cd uz-stt-0.0.1-linux-x86_64
./uz-stt                  # http://127.0.0.1:8080 (web page: live text, record, upload)
```

Transcribe a file:

```bash
curl -X POST --data-binary @voice.ogg "http://127.0.0.1:8080/api/transcribe?lang=uz-Latn"
```

## Dictate in the terminal

With the server running (needs [uv](https://docs.astral.sh/uv/)):

```bash
./dictate.py        # SPACE starts/stops recording, text appears live, q quits
```

Options: `--lang`, `--beam`, `--device`, `--copy` (copy the result to the clipboard).

## Docker

A multi-arch image (`linux/amd64`, `linux/arm64`: Linux, Intel Macs and Apple Silicon) is published to
`ghcr.io/udev-21/uz-stt`. With Docker Engine (or Docker Desktop) and its compose plugin:

```bash
# Linux
curl -LO https://raw.githubusercontent.com/udev-21/uz-stt/main/docker-compose.linux.yml
docker compose -f docker-compose.linux.yml up -d

# macOS
curl -LO https://raw.githubusercontent.com/udev-21/uz-stt/main/docker-compose.macos.yml
docker compose -f docker-compose.macos.yml up -d
```

Open http://localhost:8080. Stop with `docker compose -f <file> down`. In a clone, add `--build` to build the image
from source instead of pulling it. The port is bound to `127.0.0.1`; edit `ports:` to open it to the network. The
container has no microphone: use the page from the host's browser (`localhost` allows the mic) or upload files.
Speaker diarization (`?diarize=1`) needs the separate Python sidecar and is not in the image.

## Install from source (Linux and macOS)

Needs [Rust](https://rustup.rs) and `ffmpeg` (`apt install ffmpeg` / `brew install ffmpeg`); `uv` for the dictation tool.

```bash
git clone https://github.com/udev-21/uz-stt && cd uz-stt
make
sudo make install                   # or: make install PREFIX=$HOME/.local
uz-stt                              # server; then in another terminal: uz-stt-dictate
```

`make uninstall` removes it. Without installing: `cargo build --release && ./target/release/uz-stt`.

Settings (`PORT`, `HOST`, `THREADS`, ...), the full API, speaker diarization and benchmarks: [docs/REFERENCE.md](docs/REFERENCE.md).

## Credits

This is a fork of [mfs1011/uz-stt](https://github.com/mfs1011/uz-stt) (Ma'ruf Sheraliyev): the server, speaker
diarization and benchmarks are theirs. Changes here: `scripts/dictate.py` (terminal dictation) and output in the
model's own new Uzbek Latin alphabet. Speech recognition is [tinyasr](https://github.com/dkaraush/tinyasr) by dkaraush
(vendored in `vendor/tinyasr`), the library behind Telegram's voice dictation.

## License

GPL-3.0-or-later (same as tinyasr). See the reference for model licenses.

# uz-stt

Local Uzbek speech-to-text. Runs on CPU, offline, no API keys. Built on [tinyasr](https://github.com/dkaraush/tinyasr)
(the model behind Telegram's voice dictation). Output uses the new Uzbek Latin alphabet (`ş ç ö ğ`);
set `ALPHABET=old` for `sh ch o' g'`.

## Quick start: Docker Compose

The easiest way. You need only Docker (Docker Engine with the compose plugin, or Docker Desktop). The image is
multi-arch (`linux/amd64`, `linux/arm64`), so it runs on Linux, Intel Macs and Apple Silicon.

```bash
# Linux
curl -LO https://raw.githubusercontent.com/udev-21/uz-stt/main/docker-compose.linux.yml
docker compose -f docker-compose.linux.yml up -d

# macOS
curl -LO https://raw.githubusercontent.com/udev-21/uz-stt/main/docker-compose.macos.yml
docker compose -f docker-compose.macos.yml up -d
```

Then open **<http://localhost:8080>**.

> ### 🌐 Browser version (the main way to use it)
> The page at `http://localhost:8080` gives you:
> - **Real vaqtda**: press the button and speak, the text appears while you talk;
> - **Record** a clip, or **upload** a file (ogg, mp3, m4a, wav, ...);
> - a player with the transcript, where each word lights up as it is spoken.
>
> The microphone works because browsers allow it on `localhost`.

Stop with `docker compose -f <file> down`. The port is bound to `127.0.0.1`; edit `ports:` to open it to the network
(then the microphone needs HTTPS, file upload still works). In a clone, add `--build` to build the image from source.
The container has no microphone of its own, which is why the browser page records on the host. Speaker diarization
(`?diarize=1`) needs a separate Python sidecar and is not in the image.

Transcribe a file from the command line:

```bash
curl -X POST --data-binary @voice.ogg "http://127.0.0.1:8080/api/transcribe?lang=uz-Latn"
```

## Alternative: dictate in the terminal

A small CLI we wrote, `scripts/dictate.py`: press **SPACE** to start recording, speak, press **SPACE** to stop. The
text appears live in the terminal. It talks to the same server, so start the server first (Docker Compose above works),
then, with [uv](https://docs.astral.sh/uv/) and `ffmpeg` installed on the host:

```bash
curl -LO https://raw.githubusercontent.com/udev-21/uz-stt/main/scripts/dictate.py && chmod +x dictate.py
./dictate.py        # SPACE starts/stops, q quits
```

Options: `--lang`, `--beam`, `--device`, `--copy` (copy the result to the clipboard). With a source install it is
`uz-stt-dictate`.

## Without Docker

**Release binaries** (Linux x86_64 / aarch64, macOS Apple Silicon) from the
[releases](https://github.com/udev-21/uz-stt/releases); needs `ffmpeg`:

```bash
tar xzf uz-stt-0.0.2-linux-x86_64.tar.gz && cd uz-stt-0.0.2-linux-x86_64
./uz-stt                  # http://127.0.0.1:8080
```

On macOS, if the system blocks the downloaded binary: `xattr -d com.apple.quarantine ./uz-stt`.

**From source** (Linux and macOS), needs [Rust](https://rustup.rs) and `ffmpeg` (`apt install ffmpeg` / `brew install ffmpeg`):

```bash
git clone https://github.com/udev-21/uz-stt && cd uz-stt
make
sudo make install                   # or: make install PREFIX=$HOME/.local
uz-stt                              # server; the dictation tool is `uz-stt-dictate`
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

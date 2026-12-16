#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["websockets>=12"]
# ///
"""Press SPACE to start recording, SPACE again to stop. The text appears live while you speak.

usage: dictate.py [--url ws://127.0.0.1:8080/ws/stream] [--lang uz-Latn] [--beam 4] [--copy] [--device default]

Needs the uz-stt server running and ffmpeg (Linux: PulseAudio/PipeWire, macOS: avfoundation).
Keys: SPACE start/stop, q or Ctrl-C quit.
"""

import argparse
import asyncio
import json
import shutil
import subprocess
import sys
import termios
import tty

CHUNK_BYTES = 1600 * 4  # 100 ms of 16 kHz mono f32, what the test page sends
DIM, RESET, CLEAR = "\033[2m", "\033[0m", "\r\033[K"


def ffmpeg_cmd(device: str) -> list[str]:
    if device.endswith((".wav", ".mp3", ".ogg", ".m4a")):  # test mode: play a file as if it were the mic
        src = ["-re", "-i", device]
    elif sys.platform == "darwin":
        src = ["-f", "avfoundation", "-i", f":{0 if device == 'default' else device}"]
    else:
        src = ["-f", "pulse", "-i", device]
    return ["ffmpeg", "-v", "error", "-nostdin", *src, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"]


def copy_to_clipboard(text: str) -> bool:
    for cmd in (["wl-copy"], ["xclip", "-selection", "clipboard"], ["pbcopy"]):
        if shutil.which(cmd[0]):
            subprocess.run(cmd, input=text.encode(), check=False)
            return True
    return False


class Dictation:
    def __init__(self, args):
        self.args = args
        self.url = f"{args.url}?lang={args.lang}&beam={args.beam}"
        self.proc = None
        self.pump_task = None
        self.recv_task = None
        self.ws = None
        self.commits: list[str] = []
        self.busy = False  # connecting or finishing: ignore SPACE

    @property
    def recording(self) -> bool:
        return self.proc is not None

    async def start(self):
        import websockets

        self.busy = True
        try:
            self.ws = await websockets.connect(self.url, max_size=None)
        except OSError as e:
            print(f"{CLEAR}cannot reach {self.url}: {e}\nstart the server with ./target/release/uz-stt")
            self.busy = False
            return
        self.commits = []
        self.proc = await asyncio.create_subprocess_exec(
            *ffmpeg_cmd(self.args.device), stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.DEVNULL
        )
        self.pump_task = asyncio.create_task(self.pump(self.proc))
        self.recv_task = asyncio.create_task(self.recv())
        print(f"{CLEAR}● recording... (SPACE to stop)")
        self.busy = False

    async def pump(self, proc):
        """Microphone -> server, until ffmpeg is stopped."""
        while data := await proc.stdout.read(CHUNK_BYTES):
            try:
                await self.ws.send(data)
            except Exception:
                break

    async def recv(self):
        """Server -> screen."""
        try:
            await self._recv()
        except Exception as e:  # the server closes without a close frame after "done"
            if type(e).__name__ not in ("ConnectionClosedError", "ConnectionClosedOK"):
                raise

    async def _recv(self):
        async for raw in self.ws:
            m = json.loads(raw)
            if m["type"] == "partial":
                # keep it on one line so \r can redraw it: show only the end if it is wider than the terminal
                room = shutil.get_terminal_size().columns - 2
                tail = m["tail"][-room:]
                op = m["open"]
                op = ("…" + op[-(room - len(tail) - 2):]) if len(op) + len(tail) + 1 > room and room - len(tail) > 2 else op
                sys.stdout.write(f"{CLEAR}{op} {DIM}{tail}{RESET}")
                sys.stdout.flush()
            elif m["type"] == "commit":
                self.commits.append(m["text"])
                print(f"{CLEAR}{m['text']}")
            elif m["type"] == "error":
                print(f"{CLEAR}server error: {m.get('error') or m}")
            elif m["type"] == "done":
                break

    async def stop(self):
        self.busy = True
        print(f"{CLEAR}■ finishing...")
        proc, self.proc = self.proc, None
        try:
            proc.terminate()
        except ProcessLookupError:  # already finished (e.g. a test file ended)
            pass
        await proc.wait()
        await self.pump_task
        try:
            await self.ws.send("stop")
            await asyncio.wait_for(self.recv_task, 30)
        except Exception as e:
            print(f"{CLEAR}(stream ended early: {e})")
        try:
            await self.ws.close()
        except Exception:
            pass
        text = " ".join(self.commits).strip()
        if text and self.args.copy:
            print("(copied to clipboard)" if copy_to_clipboard(text) else "(no clipboard tool found)")
        print("— press SPACE to record again, q to quit —")
        self.busy = False

    async def shutdown(self):
        if self.proc:
            self.proc.kill()
        if self.ws:
            await self.ws.close()


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="ws://127.0.0.1:8080/ws/stream")
    ap.add_argument("--lang", default="uz-Latn")
    ap.add_argument("--beam", type=int, default=4)
    ap.add_argument("--device", default="default", help="PulseAudio source name (Linux) or avfoundation audio index (macOS)")
    ap.add_argument("--copy", action="store_true", help="copy the final text to the clipboard after each recording")
    args = ap.parse_args()

    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg not found on PATH")
    if not sys.stdin.isatty():
        sys.exit("run this in a terminal")

    d = Dictation(args)
    loop = asyncio.get_running_loop()
    keys: asyncio.Queue[str] = asyncio.Queue()
    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    tty.setcbreak(fd)  # keys arrive at once, output still prints normally
    loop.add_reader(fd, lambda: keys.put_nowait(sys.stdin.read(1)))
    print("Press SPACE to start recording, SPACE to stop, q to quit.")
    try:
        while True:
            key = await keys.get()
            if key in ("q", "\x03"):
                break
            if key == " " and not d.busy:
                await (d.stop() if d.recording else d.start())
    finally:
        loop.remove_reader(fd)
        termios.tcsetattr(fd, termios.TCSADRAIN, old)
        await d.shutdown()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass

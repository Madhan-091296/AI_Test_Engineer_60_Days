"""Start ShopEasy in a background process for the test run, and stop it afterwards.
Each pytest-xdist worker gets its own app, port and database, so parallel workers never share data."""
import os
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class AppServer:
    def __init__(self, app_dir: Path, bugs: bool = False, latency_ms: int = 300):
        self.app_dir, self.bugs, self.latency_ms = app_dir, bugs, latency_ms
        self.port = free_port()
        self.url = f"http://127.0.0.1:{self.port}"
        self.workdir = Path(tempfile.mkdtemp(prefix="shopeasy-"))
        self.process: subprocess.Popen | None = None

    def start(self, timeout_s: float = 30) -> "AppServer":
        env = {**os.environ, "SHOPEASY_DB": str(self.workdir / "shop.db"), "SHOPEASY_UPLOADS": str(self.workdir / "uploads"),
               "SHOPEASY_TEST_MODE": "1", "SHOPEASY_BUGS": "1" if self.bugs else "0",
               "SHOPEASY_LATENCY_MS": str(self.latency_ms)}
        self.log = open(self.workdir / "server.log", "w")
        self.process = subprocess.Popen([sys.executable, "-m", "shopeasy_app", "--port", str(self.port), "--reset"],
                                        cwd=self.app_dir, env=env, stdout=self.log, stderr=subprocess.STDOUT)
        deadline = time.time() + timeout_s
        while time.time() < deadline:
            if self.process.poll() is not None:
                raise RuntimeError(f"ShopEasy stopped while starting; see {self.workdir / 'server.log'}")
            try:
                with urllib.request.urlopen(self.url + "/api/health", timeout=1) as r:
                    if r.status == 200:
                        return self
            except OSError:
                time.sleep(0.2)
        self.stop()
        raise TimeoutError(f"ShopEasy did not start within {timeout_s} s; see {self.workdir / 'server.log'}")

    def stop(self) -> None:
        if self.process and self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.process.kill()
        if getattr(self, "log", None):
            self.log.close()

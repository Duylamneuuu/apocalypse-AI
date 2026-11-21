"""W1.1 stub integration: start two real localhost child processes and stop them.

Uses a fake HTTP model and fake bridge in a temporary directory.
NOT an actual GGUF inference or test of android.bridge.
"""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import textwrap
import time
import unittest
import urllib.error
import urllib.request

from web import launch


@unittest.skipUnless(os.name == "posix", "Stub server needs POSIX executable shebang")
class LocalWebProcessTests(unittest.TestCase):
    def setUp(self):
        if not launch.is_port_free(18080) or not launch.is_port_free(18000):
            self.skipTest("Reserved localhost test ports are occupied")
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.model = self.root / "fixture.gguf"
        self.model.write_bytes(b"TEST-ONLY-NOT-A-REAL-GGUF")
        self.binary = self.root / "fake-llama-server"
        self.binary.write_text("#!/usr/bin/env python3\n" + textwrap.dedent("""
            import argparse
            import json
            from http.server import BaseHTTPRequestHandler, HTTPServer
            p=argparse.ArgumentParser()
            p.add_argument('--model'); p.add_argument('--alias')
            p.add_argument('--ctx-size'); p.add_argument('--host'); p.add_argument('--port',type=int)
            args=p.parse_args()
            class Handler(BaseHTTPRequestHandler):
                def do_GET(self):
                    body=json.dumps({'status':'ok','fake':True}).encode()
                    self.send_response(200 if self.path == '/health' else 404)
                    self.send_header('Content-Length',str(len(body)))
                    self.end_headers(); self.wfile.write(body)
            HTTPServer((args.host,args.port),Handler).serve_forever()
        """), encoding="utf-8")
        self.binary.chmod(0o755)
        package = self.root / "android"
        package.mkdir()
        (package / "__init__.py").write_text("", encoding="utf-8")
        (package / "bridge.py").write_text(textwrap.dedent("""
            import json
            from http.server import BaseHTTPRequestHandler,HTTPServer
            class Handler(BaseHTTPRequestHandler):
                def do_GET(self):
                    data=json.dumps({'bridge':'ok','mock':True}).encode()
                    self.send_response(200 if self.path == '/health' else 404)
                    self.send_header('Content-Length',str(len(data)))
                    self.end_headers(); self.wfile.write(data)
            HTTPServer(('127.0.0.1',18000),Handler).serve_forever()
        """), encoding="utf-8")

    def test_mock_two_service_launch_and_cleanup(self):
        launcher = Path(launch.__file__).resolve()
        copy = self.root / "web"
        copy.mkdir()
        # Isolate the test from production app and occupied default port 8080.
        patched = launcher.read_text(encoding="utf-8").replace(
            "REPO = Path(__file__).resolve().parent.parent",
            "REPO = Path(" + repr(str(self.root)) + ")",
        )
        patched = patched.replace("MODEL_PORT = 8080", "MODEL_PORT = 18080") \
            .replace("WEB_PORT = 8000", "WEB_PORT = 18000")
        (copy / "launch.py").write_text(patched, encoding="utf-8")
        cmd = [
            sys.executable, str(copy / "launch.py"),
            "--model", str(self.model), "--llama-server", str(self.binary),
            "--expected-sha256", hashlib.sha256(self.model.read_bytes()).hexdigest(),
            "--startup-timeout", "15", "--log-dir", str(self.root / "logs"),
        ]
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            deadline = time.monotonic() + 15
            while time.monotonic() < deadline:
                if proc.poll() is not None:
                    self.fail("launcher exited prematurely: " + str(proc.communicate()))
                try:
                    with urllib.request.urlopen("http://127.0.0.1:18000/health", timeout=0.5) as r:
                        self.assertEqual(r.status, 200)
                        self.assertTrue(r.read().startswith(b"{"))
                    with urllib.request.urlopen("http://127.0.0.1:18080/health", timeout=0.5) as r:
                        self.assertEqual(r.status, 200)
                    break
                except (urllib.error.URLError, TimeoutError):
                    time.sleep(0.2)
            else:
                self.fail("Both local servers did not become ready")
            proc.send_signal(signal.SIGINT)
            out, err = proc.communicate(timeout=10)
            self.assertEqual(proc.returncode, 0, (out, err))
            self.assertIn("Shutting down", out)
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait(timeout=4)
        deadline = time.monotonic() + 4
        while time.monotonic() < deadline and not (
            launch.is_port_free(18000) and launch.is_port_free(18080)
        ):
            time.sleep(0.2)
        self.assertTrue(launch.is_port_free(18000))
        self.assertTrue(launch.is_port_free(18080))


if __name__ == "__main__":
    unittest.main()

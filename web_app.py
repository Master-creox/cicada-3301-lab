#!/usr/bin/env python3
"""CicadaLab 3301 web toolkit (standard library only, for Render).

Playable slice of the lab: Caesar cracker, Vigenere, Gematria
Primus runes, prime check. Educational tribute — not affiliated
with 3301; Liber Primus remains unsolved.
"""
import html
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

from cicada.ciphers import caesar_crack, vigenere_decrypt, vigenere_encrypt
from cicada.gematria import gematria_sum, latin_to_runes
from cicada.primes import is_prime

MAX_BODY = 16 * 1024


def run_tool(kind, text, key=""):
    text = (text or "")[:2000]
    try:
        if kind == "caesar":
            shift, plain = caesar_crack(text)
            return f"Encoding shift: {shift}\nPlaintext: {plain}"
        if kind == "vigenere_enc":
            return vigenere_encrypt(text, key.strip())
        if kind == "vigenere_dec":
            return vigenere_decrypt(text, key.strip())
        if kind == "runes":
            return f"{latin_to_runes(text.upper())}\nGematria sum: {gematria_sum(text.upper())}"
        if kind == "prime":
            n = int(text.strip())
            if not 0 <= n < 2 ** 64:
                return "Enter a number below 2^64."
            return f"{n} is {'prime' if is_prime(n) else 'not prime'}."
    except Exception as exc:  # show a plain error, never a stack trace
        return f"Could not run that: {exc}"
    return "Unknown tool."


def render_page(result=None):
    out = ""
    if result is not None:
        out = "<h2>Result</h2><pre>" + html.escape(result) + "</pre>"
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CicadaLab 3301</title>
<style>body{{font-family:system-ui,sans-serif;background:#0d0d0e;color:#eee;
max-width:850px;margin:2rem auto;padding:0 1rem}}h1{{color:#f5c518}}
input,select{{width:100%;background:#1a1a1c;color:#eee;border:1px solid #555;
border-radius:8px;padding:.6rem;margin:.3rem 0}}button{{background:#f5c518;
border:0;padding:.6rem 1.2rem;border-radius:8px;font-weight:700}}
pre{{background:#1a1a1c;padding:1rem;border-radius:8px;overflow:auto;
white-space:pre-wrap}}</style></head><body>
<h1>CicadaLab 3301</h1>
<p>A cryptography lab inspired by the Cicada 3301 puzzles. Try the
toolkit below, or clone the repo for the full 4-stage hunt.
Educational tribute, not affiliated with 3301.</p>
<form method="post">
<label>Tool<select name="kind">
<option value="caesar">Crack a Caesar cipher</option>
<option value="vigenere_enc">Vigenere encrypt</option>
<option value="vigenere_dec">Vigenere decrypt</option>
<option value="runes">Latin to Gematria Primus runes</option>
<option value="prime">Prime check</option></select></label>
<label>Text / number<input name="text" required
placeholder="WKH NHB LV WKH LQVHFW"></label>
<label>Vigenere key (letters only, if needed)<input name="key"></label>
<p><button>Run</button></p></form>
{out}
<p>Built by Master Creox. The primes are sacred.</p></body></html>"""


class Handler(BaseHTTPRequestHandler):
    def _send(self, body, ctype="text/html; charset=utf-8"):
        data = body.encode() if isinstance(body, str) else body
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/health":
            self._send(json.dumps({"status": "ok", "app": "cicada-3301-lab"}),
                       "application/json")
        elif self.path in ("/", "/index.html"):
            self._send(render_page())
        else:
            self.send_error(404)

    def do_POST(self):
        length = min(int(self.headers.get("Content-Length") or 0), MAX_BODY)
        form = parse_qs(self.rfile.read(length).decode("utf-8", "replace"))
        result = run_tool((form.get("kind") or [""])[0],
                          (form.get("text") or [""])[0],
                          (form.get("key") or [""])[0])
        self._send(render_page(result))

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()

#!/usr/bin/python3
"""proef-dienst.py FOLDER PORT: stands in for YouTube's data service while testing (CATHODE_DIENST=http://127.0.0.1:PORT), with answers kept in FOLDER: next.json (film page), reacties.json and blad2.json (comments), antwoorden.json (replies).
WACHT=seconds before each answer, FOUT=n: the first n questions about comments fail, LEEG=1: a film without comments."""
import base64, json, os, sys, time, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
M, P = sys.argv[1], int(sys.argv[2]); fout = [int(os.environ.get("FOUT", 0))]; bladen = [0]
def lees(n): return open(os.path.join(M, n + ".json"), encoding="utf-8").read()
def antwoord(v):
    if "videoId" in v: return lees("next").replace('"comment-item-section"', '"none"') if os.environ.get("LEEG") else lees("next")
    if fout[0] > 0: fout[0] -= 1; return None
    if b"comment-replies-item" in base64.urlsafe_b64decode(urllib.parse.unquote(v["continuation"]) + "=="): return lees("antwoorden")
    bladen[0] += 1; return lees("reacties" if bladen[0] == 1 else "blad2")
class H(BaseHTTPRequestHandler):
    def do_POST(s):
        v = json.loads(s.rfile.read(int(s.headers["Content-Length"]))); time.sleep(float(os.environ.get("WACHT", 0))); a = antwoord(v); b = (a or "{}").encode()
        s.send_response(200 if a else 500); s.send_header("Content-Length", str(len(b))); s.end_headers(); s.wfile.write(b)
    def log_message(s, *a): pass
ThreadingHTTPServer(("127.0.0.1", P), H).serve_forever()

"""Local single-user order review. Start with python3 app.py or add --live."""
import argparse
import json
import os
import time
from getpass import getpass
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from documents import imported, InputError
from evidence import prompt
from review import review
from plan import plan
from intake import draft
from margins import apply_margin
from transport import connection, request, pace

ROOT = Path(__file__).resolve().parent
MODEL = "qwen/qwen3.8-27b"
URL = "https://api.groq.com/openai/v1/chat/completions"


def extract(client, key, text, locations=None):
    payload = dict(model=MODEL, messages=[dict(role="user", content=prompt(text))],
                   temperature=0, reasoning_effort="none", reasoning_format="hidden",
                   max_completion_tokens=512, response_format={"type": "json_object"})
    info, data = request(client, URL, {"Authorization": "Bearer " + key},
                         json.dumps(payload, ensure_ascii=False).encode())
    usage = data.get("usage") or {}
    delay = pace(info, usage)
    if info["http"] != 200:
        problem = info.get("issue") or "connection"
        return {"error": f"Groq · {problem} ({info['http']}). Check the connection or quota. No automatic retry."}, delay
    try:
        answer = data["choices"][0]
        obj = json.loads(answer["message"]["content"])
        if answer["finish_reason"] != "stop":
            raise ValueError
        raw = draft(obj, text, locations)
    except (KeyError, IndexError, TypeError, ValueError, AttributeError):
        return {"error": "Incomplete fields or missing source text. Check the order and try again."}, delay
    return {"raw": raw, "tokens": usage.get("total_tokens"), "seconds": info["seconds"]}, delay


def assess(data):
    """Leave the requested decision intact. A smaller quantity needs buyer approval."""
    result=review(data)
    if 'economics' in data:
        return apply_margin(data,result)
    if not data.get('alternative') or result['decision']!='hold':
        return result
    # With fixed terms any purchase covering N also covers every smaller gap.
    # Always retain the cheapest split at the largest affordable quantity.
    stock=data['available']
    low=stock
    high=data['need']-result.get('shortfall',0)
    best=dict(cash=0,packs=[0]*len(data['quotes']))
    while low<high:
        mid=(low+high+1)//2
        trial=plan({**data,'need':mid})
        if trial['decision']=='review':
            low=mid
            best=trial
        else:
            high=mid-1
    result['alternative']=dict(units=low,remaining=data['need']-low,
                               cash=best['cash'],packs=best['packs'])
    return result


class Desk(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, data, status=200, mime=None):
        html = isinstance(data, bytes)
        content = data if html else json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Type", (mime or ("text/html" if html else "application/json")) + "; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self):
        if self.path == "/":
            self.reply((ROOT / "index.html").read_bytes())
        elif self.path in ("/workspace.js", "/scenarios.js"):
            self.reply((ROOT / self.path[1:]).read_bytes(), mime="text/javascript")
        elif self.path == "/examples":
            self.reply(dict(live=bool(self.server.key),
                            packets=json.loads((ROOT / "examples/packets.json").read_text()),
                            examples=json.loads((ROOT / "examples/replays.json").read_text()) +
                                     json.loads((ROOT / "examples/evidence.json").read_text()) +
                                     [json.loads((ROOT / "examples/margin.json").read_text())]))
        else:
            self.reply({}, 404)

    def do_POST(self):
        host = "127.0.0.1:" + str(self.server.server_port)
        if (self.headers.get("Host") != host or self.headers.get("Origin") != "http://" + host
                or self.headers.get_content_type() != "application/json"):
            return self.reply({}, 403)
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= (1500000 if self.path in ("/import","/extract") else 32768):
                raise ValueError
            data = json.loads(self.rfile.read(size))
            if not isinstance(data, dict):
                raise ValueError
            if self.path == "/import":
                return self.reply(imported(data))
            if self.path == "/plan":
                if not isinstance(data.get("quotes"), list):
                    raise ValueError
                return self.reply(assess(data))
            if self.path == "/extract" and self.server.key:
                text = data["text"]
                if not isinstance(text, str) or not 0 < len(text.strip()) <= 4000:
                    raise ValueError
                wait = self.server.next_at - time.monotonic()
                if wait > 0:
                    return self.reply({"error": f"Wait {int(wait)+1}s before another extraction."}, 429)
                result, delay = extract(self.server.client, self.server.key, text, data.get("locations"))
                self.server.next_at = time.monotonic() + delay
                return self.reply(result, 502 if "error" in result else 200)
            self.reply({}, 404)
        except InputError as exc:
            self.reply({"error":str(exc)}, 400)
        except (KeyError, ValueError, TypeError, IndexError):
            self.reply({"error": "Check quantities, prices and pack limits. Keep orders small."}, 400)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Allow explicit Groq requests")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--proxy", help="Defaults to system settings")
    args = parser.parse_args()
    key = (os.getenv("GROQ_API_KEY") or getpass("Groq free key: ")) if args.live else None
    with HTTPServer(("127.0.0.1", args.port), Desk) as server:
        server.key, server.client, server.next_at = key, connection(args.proxy), 0
        print(f"Offerdesk  http://127.0.0.1:{server.server_port}/  " +
              ("Replay + live" if key else "Offline replay"), flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()

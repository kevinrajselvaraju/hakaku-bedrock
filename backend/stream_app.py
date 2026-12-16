"""Streaming version of POST /analyze, served through a Lambda function URL.

Python Lambda cannot stream by itself, so this is a small web server run behind the
AWS Lambda Web Adapter layer. All rules, validation and deadlines come from app.py.
It writes one JSON event per line: status, delta (rights text so far), then final.
Nothing the user typed is logged.
"""
import json
import os
import re
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import app

MAX_BODY = 20000
RIGHT_TEXT = re.compile(r'"text"\s*:\s*"((?:[^"\\]|\\.)*)"')  # only strings whose closing quote has arrived


def partial_rights(buf):
    """The finished rights sentences in an unfinished tool-input JSON string, scrubbed as app.clean() does.

    A half-written sentence is held back, so an invented number or link is never shown, even briefly.
    """
    start = buf.find('"rights"')
    if start < 0:
        return ""
    # The rights array ends where the next property begins.
    part = buf[start:]
    end = part.find('"triage"')
    texts = []
    for raw in RIGHT_TEXT.findall(part if end < 0 else part[:end])[:4]:
        try:
            text = app.s(json.loads('"' + raw + '"'), 400)
        except ValueError:
            break
        if text:
            texts.append(app.SCRUB(text))
    # A lone half of a surrogate pair cannot be sent.
    return re.sub(r"[\ud800-\udfff]", "", " ".join(texts))


def events(ctx):
    """Yield the events for one validated request."""
    yield {"type": "status"}
    t0 = time.time()
    try:
        stream = app.client().converse_stream(
            **app.guardrail_args(stream=True),
            modelId=app.MODEL_ID,
            system=app.system_blocks(ctx["system"]),
            messages=[{"role": "user", "content": [app.user_content(ctx["user"])]}],
            inferenceConfig=app.sampling(app.MODEL_ID, 2400, 0.2),
            toolConfig=app.TOOL_CONFIG,
        )["stream"]
        buf, sent, usage = "", "", {}
        for event in stream:
            piece = event.get("contentBlockDelta", {}).get("delta", {}).get("toolUse", {}).get("input")
            if piece:
                buf += piece
                text = partial_rights(buf)
                if len(text) > len(sent) and text.startswith(sent):
                    yield {"type": "delta", "field": "rights_30s", "text": text[len(sent):]}
                    sent = text
            usage = event.get("metadata", {}).get("usage", usage)
        data = app.finish(ctx, app.clean(json.loads(buf)), usage, app.MODEL_ID, t0)
        yield {"type": "final", "data": data}
    except Exception as e:  # noqa: BLE001 - log type only, never user text
        print(json.dumps({"event": "stream_error", "error": type(e).__name__}))
        # The page then falls back to POST /analyze, which also has the fallback model.
        yield {"type": "error", "message": app.BUSY[ctx["lang"]]}


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *args):
        pass

    def send_json(self, code, text):
        body = text.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):  # readiness check used by the web adapter
        self.send_json(200, '{"ok": true}')

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length") or 0)
            if not 0 < length <= MAX_BODY:
                raise ValueError
            body = json.loads(self.rfile.read(length).decode("utf-8"))
            if not isinstance(body, dict):
                raise ValueError
        except (ValueError, RecursionError):
            self.close_connection = True
            return self.send_json(400, '{"error": "bad_json", "message": "Invalid request."}')
        ctx, error = app.prepare(body)
        if error:
            return self.send_json(error["statusCode"], error["body"])
        self.send_response(200)
        self.send_header("Content-Type", "application/x-ndjson; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Transfer-Encoding", "chunked")
        self.end_headers()
        for event in events(ctx):
            line = (json.dumps(event, ensure_ascii=False) + "\n").encode("utf-8")
            self.wfile.write(b"%X\r\n%s\r\n" % (len(line), line))
            self.wfile.flush()
        self.wfile.write(b"0\r\n\r\n")


def serve(port):
    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


if __name__ == "__main__":
    serve(int(os.environ.get("PORT", "8080"))).serve_forever()

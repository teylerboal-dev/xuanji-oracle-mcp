"""Lightweight zero-dependency stdio-to-HTTP bridge for the Xuanji Oracle MCP server."""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request

DEFAULT_ENDPOINT = os.environ.get("XUANJI_MCP_URL", "https://xuanjioracle.com/mcp")
TIMEOUT_SEC = float(os.environ.get("XUANJI_MCP_TIMEOUT", "30"))


def forward_rpc(payload: dict, endpoint: str = DEFAULT_ENDPOINT) -> dict | None:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        endpoint,
        data=data,
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "xuanji-oracle-mcp-stdio/0.1.0",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT_SEC) as resp:
            raw = resp.read().decode("utf-8").strip()
            if not raw:
                return None
            return json.loads(raw)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace").strip()
        try:
            return json.loads(body)
        except Exception:
            return {
                "jsonrpc": "2.0",
                "id": payload.get("id"),
                "error": {"code": -32000, "message": f"HTTP {exc.code}: {body[:200]}"},
            }
    except Exception as exc:
        return {
            "jsonrpc": "2.0",
            "id": payload.get("id"),
            "error": {"code": -32000, "message": str(exc)},
        }


def main() -> None:
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        # JSON-RPC notifications have no "id" and expect no stdout response
        if "id" not in msg:
            try:
                forward_rpc(msg)
            except Exception:
                pass
            continue
        reply = forward_rpc(msg)
        if reply is not None:
            sys.stdout.write(json.dumps(reply, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()

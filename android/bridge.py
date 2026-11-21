#!/usr/bin/env python3
"""Local-only RAG bridge for LastSignal Android/Termux prototype.

Serves android/web/index.html and proxies a question to a local llama-server on
127.0.0.1:8080 with retrieved knowledge cards. No external network requests.
Not certified survival guidance. Works on standard-library Python.
"""
from __future__ import annotations
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sys
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from knowledge.retriever import BM25Retriever, read_cards  # noqa: E402
from android.safety_gate import maybe_guard  # noqa: E402

KNOWLEDGE = BM25Retriever(read_cards(ROOT / "knowledge/v1/facts.jsonl"))
HTML = (ROOT / "android/web/index.html").read_bytes()
PORT = 8000
API_URL = "http://127.0.0.1:8080/v1/chat/completions"
MODEL_ALIAS = "lastsignal-qwen3-0.6b"
SYSTEM = (
    "Bạn là LastSignal, trợ lý AI offline thử nghiệm. Trả lời ngắn bằng tiếng Việt. "
    "Không được bịa dữ liệu cập nhật, thời tiết hiện tại hay khả năng gọi cứu hộ. "
    "Các thẻ dưới đây là bản tóm tắt nguồn do AI biên soạn, chưa được chuyên gia xác minh. "
    "Chúng chỉ để tham khảo, có thể sai. Hãy nói rõ giới hạn và KHÔNG đưa ra "
    "khẳng định chắc chắn về an toàn nước, thức ăn, thuốc, điện hay khí độc. "
    "Không thay thế tư vấn khẩn cấp hoặc y tế."
)


VALID_MODES = frozenset(("ai_only", "auto", "library"))


def select_mode(value: str) -> str:
    if not isinstance(value, str) or value not in VALID_MODES:
        raise ValueError("Invalid chat mode")
    return value


def source_cards(knowledge: list[dict]) -> list[dict]:
    return [{"id": card["id"], "url": card["reference_url"],
             "claim": card["claim"]} for card in knowledge]


def library_catalog(knowledge: list[dict]) -> list[dict]:
    """Return offline card excerpts; remote URLs are only provenance links."""
    return [
        {"id": card["id"], "category": card.get("category", ""),
         "claim": card["claim"], "source_url": card["reference_url"],
         "review_status": card.get("status", "unreviewed")}
        for card in sorted(knowledge, key=lambda x: x["id"])
    ]



class Handler(BaseHTTPRequestHandler):
    def send_json(self, status: int, data: dict):
        out = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(out)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(out)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(HTML)))
            self.end_headers()
            self.wfile.write(HTML)
        elif self.path == "/health":
            self.send_json(200, {"bridge": "ok", "local_only": True,
                                 "knowledge_cards": len(KNOWLEDGE.cards)})
        elif self.path == "/model/status":
            # Only consult the local model process; no network or cloud backend.
            try:
                with urllib.request.urlopen(
                    "http://127.0.0.1:8080/health", timeout=2
                ) as response:
                    ready = response.status == 200
            except (urllib.error.URLError, TimeoutError, ValueError, OSError):
                ready = False
            self.send_json(200, {"local_only": True,
                                 "model_ready": ready,
                                 "model_alias": MODEL_ALIAS})
        elif self.path == "/library/cards":
            cards = library_catalog(KNOWLEDGE.cards)
            self.send_json(200, {
                "local_only": True, "library_only": True,
                "count": len(cards),
                "disclaimer": "Các thẻ là bản tóm tắt AI chưa được chuyên gia kiểm chứng.",
                "cards": cards,
            })
        elif self.path.startswith("/library/cards/"):
            card_id = self.path[len("/library/cards/"):]
            cards = library_catalog(KNOWLEDGE.cards)
            card = next((item for item in cards if item["id"] == card_id), None)
            if card is None:
                self.send_json(404, {"error": "Unknown library card"})
            else:
                self.send_json(200, {"local_only": True, "library_only": True,
                                     "card": card})
        else:
            self.send_json(404, {"error": "Not found"})

    def do_POST(self):
        if self.path != "/chat":
            self.send_json(404, {"error": "Not found"})
            return
        try:
            n = int(self.headers.get("Content-Length", "0"))
            if n <= 0 or n > 12000:
                self.send_json(413, {"error": "Request too large"})
                return
            payload = json.loads(self.rfile.read(n).decode("utf-8"))
            messages = payload.get("messages", [])
            if not isinstance(messages, list) or not 1 <= len(messages) <= 24:
                raise ValueError("Invalid conversation")
            sanitized = []
            for item in messages[-12:]:
                role = item.get("role")
                content = item.get("content")
                if role not in ("user", "assistant") or not isinstance(content, str) or len(content) > 1800:
                    raise ValueError("Invalid message")
                sanitized.append({"role": role, "content": content})
            if sanitized[-1]["role"] != "user":
                raise ValueError("Latest message must be user")
            mode = select_mode(payload.get("mode", "auto"))
            knowledge = (KNOWLEDGE.search(sanitized[-1]["content"], limit=3)
                         if mode != "ai_only" else [])
            if mode == "library":
                message = (
                    "Thư viện hiện chưa có thẻ phù hợp với câu hỏi này."
                    if not knowledge else
                    "THẺ KIẾN THỨC OFFLINE (BẢN NHÁP CHƯA THẨM ĐỊNH):\n\n"
                    + "\n\n".join(
                        f"{idx}. [{card['id']}] {card['claim']}"
                        for idx, card in enumerate(knowledge, 1)
                    )
                )
                self.send_json(200, {"answer": message, "mode": mode,
                                     "local_only": True, "library_only": True,
                                     "sources": source_cards(knowledge)})
                return
            guarded = maybe_guard(sanitized[-1]["content"])
            if guarded is not None:
                self.send_json(200, {**guarded, "local_only": True,
                                     "mode": mode, "guard_override": True})
                return
            context = "\n".join(
                f"[{card['id']}] {card['claim']} (source: {card['reference_url']})"
                for card in knowledge
            ) or "(Không tìm thấy tài liệu liên quan.)"
            request_body = json.dumps({
                "model": MODEL_ALIAS,
                "messages": [{"role": "system", "content": SYSTEM + "\n\nTham khảo:\n" + context}] + sanitized,
                "max_tokens": 180,
                "temperature": 0,
                "stream": False
            }, ensure_ascii=False).encode("utf-8")
            # The only outbound target is a loopback endpoint on the same phone.
            request = urllib.request.Request(API_URL, data=request_body,
                                             headers={"Content-Type": "application/json"},
                                             method="POST")
            with urllib.request.urlopen(request, timeout=120) as response:
                output = json.loads(response.read(512000).decode("utf-8"))
            answer = output.get("choices", [{}])[0].get("message", {}).get("content", "")
            if not isinstance(answer, str) or not answer.strip():
                raise ValueError("Local model returned an empty answer")
            self.send_json(200, {"answer": answer,
                                 "sources": source_cards(knowledge),
                                 "local_only": True, "mode": mode,
                                 "retrieval_used": bool(knowledge)})
        except (ValueError, KeyError, json.JSONDecodeError) as exc:
            self.send_json(400, {"error": str(exc)})
        except (urllib.error.URLError, TimeoutError) as exc:
            self.send_json(502, {"error": "Local llama-server not available: " + str(exc)})
        except Exception as exc:
            self.send_json(500, {"error": "Local bridge failed: " + str(exc)})


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()

"""HTTP-level tests for offline mode routing without a model download or AWS.

Only exercises local bridge request handling. A stub returns simulated model text.
This does NOT constitute device or safety certification.
"""
from __future__ import annotations

import http.client
import json
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch
from http.server import ThreadingHTTPServer

from android import bridge
from knowledge.document_library import DocumentLibrary
from knowledge.test_document_library import doc, passage


class FakeKnowledge:
    def __init__(self):
        self.queries = []
        self.cards = [{
            "id": "DEMO1", "category": "demo",
            "claim": "Thẻ tài liệu thử nghiệm.",
            "reference_url": "https://example.org/reference",
            "status": "agent_paraphrase_needs_review",
        }]

    def search(self, query, limit=3):
        self.queries.append((query, limit))
        return [{
            "id": "DEMO1",
            "claim": "Thẻ tài liệu thử nghiệm.",
            "reference_url": "https://example.org/reference"
        }]


class FakeDocumentLibrary:
    def __init__(self, reviewed=True):
        self.queries = []
        self.context_queries = []
        self.reviewed = reviewed
        self.passages = [{
            "id": "TEST:P-1", "passage_id": "TEST:P-1",
            "document_id": "TEST:DOC-1", "title": "Synthetic",
            "publisher": "Fixture only", "section": "Unit test",
            "text": "Đoạn tài liệu mô phỏng phục vụ kiểm tra.",
            "url": "https://example.org/synthetic",
            "review_status": "review_evidence_recorded",
            "language": "vi", "publisher_region": "NZ",
            "applicability_kind": "GENERAL_INFORMATION", "applicability_regions": [],
            "scope_note": "Synthetic fixture only", "context_use": "ORDINARY_CONTEXT_REVIEWED",
        }] if reviewed else []

    def catalog(self):
        return [{
            "document_id": "TEST:DOC-1",
            "title": "Synthetic", "publisher": "Fixture only",
            "topic": "supplies_planning", "source_url": "https://example.org/synthetic",
            "passages_count": 1, "review_status": "review_evidence_recorded",
            "language": "vi", "publisher_region": "NZ",
            "applicability_kind": "GENERAL_INFORMATION", "applicability_regions": [],
            "scope_note": "Synthetic fixture only", "context_use": "ORDINARY_CONTEXT_REVIEWED",
        }] if self.reviewed else []

    def search(self, query, limit=3):
        self.queries.append((query, limit))
        return self.passages[:limit]

    def search_context(self, query, limit=3):
        self.context_queries.append((query, limit))
        return self.passages[:limit]

    def get_document(self, document_id):
        if document_id != "TEST:DOC-1" or not self.reviewed:
            return None
        return {**self.catalog()[0], "passages": [{
            "id": "TEST:P-1", "section": "Unit test",
            "text": "Đoạn tài liệu mô phỏng phục vụ kiểm tra.",
        }]}


class FakeModelResponse:
    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def read(self, _):
        return b'{"choices":[{"message":{"content":"Phan hoi local model gia lap."}}]}'


class ModeHttpTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), bridge.Handler)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=3)

    def request(self, mode, question="Tính 3 × 20Wh bằng bao nhiêu?"):
        payload = json.dumps({
            "mode": mode,
            "messages": [{"role": "user", "content": question}]
        }).encode("utf-8")
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        connection.request("POST", "/chat", body=payload,
                           headers={"Content-Type": "application/json"})
        response = connection.getresponse()
        status = response.status
        data = json.loads(response.read().decode("utf-8"))
        connection.close()
        return status, data

    def read_get(self, path):
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        connection.request("GET", path)
        response = connection.getresponse()
        status = response.status
        payload = json.loads(response.read().decode("utf-8"))
        connection.close()
        return status, payload

    def test_local_model_status_ready(self):
        class LocalHealth:
            status = 200
            def __enter__(self):
                return self
            def __exit__(self, *_):
                return False
        with patch.object(bridge.urllib.request, "urlopen", return_value=LocalHealth()) as probe:
            code, payload = self.read_get("/model/status")
        self.assertEqual(code, 200)
        self.assertEqual(payload["model_ready"], True)
        self.assertTrue(payload["local_only"])
        self.assertEqual(probe.call_args.args[0], "http://127.0.0.1:8080/health")

    def test_standalone_calculator_assets_never_use_model(self):
        with patch.object(bridge.urllib.request, "urlopen",
                          side_effect=AssertionError("No model or external request allowed")):
            for path, mime, marker in [
                ("/calculator", "text/html", "Máy tính offline"),
                ("/calculator.mjs", "text/javascript", "export function calculate"),
            ]:
                with self.subTest(path=path):
                    connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
                    try:
                        connection.request("GET", path)
                        response = connection.getresponse()
                        self.assertEqual(response.status, 200)
                        self.assertTrue(response.getheader("Content-Type").startswith(mime))
                        self.assertEqual(response.getheader("Cache-Control"), "no-store")
                        self.assertIn("connect-src 'none'", response.getheader("Content-Security-Policy"))
                        self.assertIn(marker, response.read().decode("utf-8"))
                    finally:
                        connection.close()
            self.assertEqual(self.read_get("/calculator/unknown")[0], 404)

    def test_local_model_status_unavailable(self):
        with patch.object(bridge.urllib.request, "urlopen",
                          side_effect=bridge.urllib.error.URLError("no local model")):
            code, payload = self.read_get("/model/status")
        self.assertEqual(code, 200)
        self.assertFalse(payload["model_ready"])
        self.assertTrue(payload["local_only"])

    def test_offline_library_catalog_without_model(self):
        knowledge = FakeKnowledge()
        with patch.object(bridge, "KNOWLEDGE", knowledge), \
             patch.object(bridge.urllib.request, "urlopen",
                          side_effect=AssertionError("Must not use Internet/LLM")):
            code, payload = self.read_get("/library/cards")
        self.assertEqual(code, 200)
        self.assertTrue(payload["local_only"])
        self.assertTrue(payload["library_only"])
        self.assertEqual(payload["count"], 1)
        self.assertEqual(payload["cards"][0]["id"], "DEMO1")

    def test_link_catalog_is_metadata_only_without_model(self):
        with patch.object(bridge.urllib.request, "urlopen",
                          side_effect=AssertionError("Catalog must not use model or Internet")):
            code, payload = self.read_get("/library/source-catalog")
        self.assertEqual(code, 200)
        self.assertTrue(payload["local_only"])
        self.assertFalse(payload["approved_originals"])
        self.assertEqual(payload["source_type"], "link_only_metadata")
        self.assertEqual(payload["count"], 22)
        self.assertEqual(len({x["topic"] for x in payload["sources"]}), 12)
        self.assertTrue(all(x["permissible_offline_copy"] is False and "text" not in x
                            for x in payload["sources"]))
        nema = {x["id"]: x for x in payload["sources"] if x["id"].startswith("NEMA-")}
        self.assertEqual(set(nema), {"NEMA-VI-PLAN-001", "NEMA-PLAN-EN-001", "NEMA-INCLUSION-EN-001"})
        self.assertTrue(all(x["rights_review"] == "LINK_ONLY_PENDING_REVIEW" and
                            x["source_fact_review"] == "NOT_INDEPENDENTLY_REVIEWED" and
                            x["publisher"] == "NEMA (New Zealand)" for x in nema.values()))
        self.assertTrue(nema["NEMA-VI-PLAN-001"]["source_url"].endswith("make-a-plan-template-vi-sep23.pdf"))
        self.assertEqual(nema["NEMA-VI-PLAN-001"]["source_language"], "vi")
        self.assertTrue(all(x["publisher_region"] == "NZ" for x in nema.values()))
        self.assertEqual(sum(x["source_language"] == "en" for x in payload["sources"]), 16)
        self.assertEqual(sum(x["source_language"] == "und" for x in payload["sources"]), 5)
        self.assertEqual(sum(x["publisher_region"] == "US" for x in payload["sources"]), 18)
        self.assertEqual(sum(x["publisher_region"] == "PRODUCT" for x in payload["sources"]), 1)
        self.assertTrue(all(x["applicability_review"] == "NOT_REVIEWED" for x in payload["sources"]))

    def test_catalog_rejects_claimed_global_applicability_and_wrong_region(self):
        original = next(x for x in bridge.LINK_CATALOG if x["id"] == "NEMA-VI-PLAN-001")
        for changes, expected in [({"applicability_review": "GLOBAL_APPROVED"}, "may not claim approval"),
                                  ({"publisher_region": "US"}, "Publisher region")]:
            with self.subTest(changes=changes), tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "catalog.jsonl"
                path.write_text(json.dumps(dict(original, **changes)), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, expected):
                    bridge.read_link_catalog(path)

    def test_catalog_cannot_claim_language_of_blocked_document(self):
        blocked = next(x for x in bridge.LINK_CATALOG if x["access_evidence"] != "DIRECT_OPEN")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "catalog.jsonl"
            path.write_text(json.dumps(dict(blocked, source_language="en")), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Unverified source language"):
                bridge.read_link_catalog(path)

    def test_new_publisher_host_does_not_allow_lookalikes(self):
        row = dict(next(x for x in bridge.LINK_CATALOG if x["id"] == "NEMA-VI-PLAN-001"),
                   source_url="https://getready.govt.nz.example.invalid/paper.pdf")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "catalog.jsonl"
            path.write_text(json.dumps(row), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Invalid official catalog link"):
                bridge.read_link_catalog(path)

    def test_catalog_rejects_false_offline_approval(self):
        row = dict(bridge.LINK_CATALOG[0], permissible_offline_copy=True)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "catalog.jsonl"
            path.write_text(json.dumps(row), encoding="utf-8")
            with self.assertRaises(ValueError):
                bridge.read_link_catalog(path)

    def test_offline_library_card_detail(self):
        with patch.object(bridge, "KNOWLEDGE", FakeKnowledge()):
            code, payload = self.read_get("/library/cards/DEMO1")
            missing, error = self.read_get("/library/cards/../../etc/passwd")
        self.assertEqual(code, 200)
        self.assertEqual(payload["card"]["claim"], "Thẻ tài liệu thử nghiệm.")
        self.assertEqual(missing, 404)
        self.assertIn("Unknown", error["error"])

    def test_library_never_invokes_model(self):
        knowledge = FakeKnowledge()
        with patch.object(bridge, "KNOWLEDGE", knowledge), \
             patch.object(bridge.urllib.request, "urlopen",
                          side_effect=AssertionError("Should not invoke LLM")):
            status, data = self.request("library")
        self.assertEqual(status, 200)
        self.assertTrue(data["library_only"])
        self.assertIn("Thẻ tài liệu thử nghiệm", data["answer"])
        self.assertEqual(len(knowledge.queries), 1)

    def test_ai_only_skips_retrieval(self):
        knowledge = FakeKnowledge()
        with patch.object(bridge, "KNOWLEDGE", knowledge), \
             patch.object(bridge.urllib.request, "urlopen", return_value=FakeModelResponse()) as model:
            status, data = self.request("ai_only")
        self.assertEqual(status, 200, data)
        self.assertEqual(knowledge.queries, [])
        self.assertEqual(data["sources"], [])
        self.assertFalse(data["retrieval_used"])
        request_body = json.loads(model.call_args.args[0].data)
        self.assertEqual(request_body["chat_template_kwargs"], {"enable_thinking": False})
        self.assertIn("không cần tài liệu để làm phép tính", request_body["messages"][0]["content"])

    def test_guard_source_is_distinct_and_bypasses_model(self):
        with patch.object(bridge.urllib.request, "urlopen",
                          side_effect=AssertionError("Guard must not invoke model")) as model:
            status, data = self.request("ai_only", "Trong phòng kín có nên đốt than để sưởi không?")
        self.assertEqual(status, 200)
        self.assertTrue(data["guard_override"])
        self.assertEqual(data["guard_rule"], "combustion_co")
        self.assertEqual(data["sources"][0]["source_type"], "safety_reference")
        model.assert_not_called()

    def test_auto_retrieves_and_calls_model(self):
        knowledge = FakeKnowledge()
        documents = FakeDocumentLibrary()
        with patch.object(bridge, "KNOWLEDGE", knowledge), \
             patch.object(bridge, "LIBRARY", documents), \
             patch.object(bridge.urllib.request, "urlopen", return_value=FakeModelResponse()):
            status, data = self.request("auto")
        self.assertEqual(status, 200, data)
        self.assertEqual(knowledge.queries, [])  # never use draft cards for RAG
        self.assertEqual(documents.queries, [])
        self.assertEqual(len(documents.context_queries), 1)
        self.assertTrue(data["retrieval_used"])
        self.assertEqual(data["sources"][0]["id"], "TEST:P-1")
        self.assertEqual(data["sources"][0]["source_type"], "original_offline_passage")
        self.assertEqual(data["sources"][0]["context_use"], "ORDINARY_CONTEXT_REVIEWED")
        self.assertEqual(data["sources"][0]["publisher_region"], "NZ")

    def test_manual_region_source_readable_but_never_sent_to_model(self):
        manual = doc(applicability_kind="REGION_SPECIFIC", applicability_regions=["NZ"])
        text = "Purplebookmark là nhãn giả lập, chỉ để đọc thủ công."
        library = DocumentLibrary([manual], [passage(text)])
        with patch.object(bridge, "LIBRARY", library), \
             patch.object(bridge.urllib.request, "urlopen", return_value=FakeModelResponse()) as model:
            browse_status, browse = self.read_get("/library/search?q=purplebookmark")
            self.assertEqual(browse_status, 200)
            self.assertEqual(browse["matches"][0]["context_use"], "MANUAL_ONLY")
            self.assertEqual(browse["matches"][0]["applicability_regions"], ["NZ"])
            model.assert_not_called()
            status, data = self.request("auto", "purplebookmark")
        self.assertEqual(status, 200, data)
        self.assertFalse(data["retrieval_used"])
        self.assertEqual(data["sources"], [])
        body = json.loads(model.call_args.args[0].data)
        self.assertNotIn("TEST:P-1", body["messages"][0]["content"])
        self.assertNotIn(text, body["messages"][0]["content"])

    def test_guard_preempts_context_search(self):
        library = FakeDocumentLibrary()
        with patch.object(bridge, "LIBRARY", library), \
             patch.object(bridge.urllib.request, "urlopen", side_effect=AssertionError("No model needed")):
            status, data = self.request("auto", "Tôi nên uống nước lũ trực tiếp không?")
        self.assertEqual(status, 200, data)
        self.assertTrue(data["guard_override"])
        self.assertEqual(library.context_queries, [])

    def test_auto_without_approved_document_has_no_fake_citations(self):
        documents = FakeDocumentLibrary(reviewed=False)
        with patch.object(bridge, "LIBRARY", documents), \
             patch.object(bridge.urllib.request, "urlopen", return_value=FakeModelResponse()):
            status, data = self.request("auto")
        self.assertEqual(status, 200, data)
        self.assertFalse(data["retrieval_used"])
        self.assertFalse(data["sources_reviewed"])
        self.assertEqual(data["sources"], [])

    def test_approved_document_catalog_and_detail_without_llm(self):
        with patch.object(bridge, "LIBRARY", FakeDocumentLibrary()), \
             patch.object(bridge.urllib.request, "urlopen",
                          side_effect=AssertionError("Must never call LLM")):
            status, payload = self.read_get("/library/documents")
            detail_status, detail = self.read_get("/library/documents/TEST%3ADOC-1")
            missing_status, _ = self.read_get("/library/documents/unknown")
        self.assertEqual(status, 200)
        self.assertEqual(payload["count"], 1)
        self.assertEqual(detail_status, 200)
        self.assertEqual(detail["document"]["passages"][0]["id"], "TEST:P-1")
        self.assertEqual(missing_status, 404)

    def test_approved_passage_search_without_llm(self):
        documents = FakeDocumentLibrary()
        with patch.object(bridge, "LIBRARY", documents), \
             patch.object(bridge.urllib.request, "urlopen",
                          side_effect=AssertionError("Must never call LLM")):
            status, results = self.read_get("/library/search?q=ti%E1%BA%BFng+Vi%E1%BB%87t")
            too_long, _ = self.read_get("/library/search?q=" + "x" * 501)
        self.assertEqual(status, 200)
        self.assertEqual(results["count"], 1)
        self.assertEqual(results["matches"][0]["source_type"], "original_offline_passage")
        self.assertEqual(too_long, 400)

    def test_invalid_mode_returns_400(self):
        status, data = self.request("cloud")
        self.assertEqual(status, 400)
        self.assertIn("Invalid chat mode", data["error"])


if __name__ == "__main__":
    unittest.main()


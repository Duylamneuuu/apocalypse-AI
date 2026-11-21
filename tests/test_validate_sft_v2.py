"""Unit tests for SFT-v2 structural validator, no model/GPU required."""
import unittest

from tools.validate_sft_v2 import audit, check_arithmetic, normalize


def base_row(question, answer, topic="arithmetic"):
    return {
        "id": "SFT2-001",
        "topic": topic,
        "question": question,
        "answer": answer,
        "review_status": "arithmetic_programmatically_checked",
        "source_url": None,
        "split": "candidate_train",
    }


class TestSftValidator(unittest.TestCase):
    def test_arithmetic_correct(self):
        row = base_row(
            "Một nhóm ghi còn 12 chai nước; đã dùng 4 chai rồi tìm thêm 3 chai. Vậy tổng số chai hiện tại là bao nhiêu?",
            "Số chai còn lại = 12 - 4 + 3 = 11 chai."
        )
        self.assertTrue(check_arithmetic(row))
        self.assertEqual(audit([row], [])["problems"], [])

    def test_wrong_arithmetic_rejected(self):
        row = base_row(
            "Một nhóm ghi còn 12 chai nước; đã dùng 4 chai rồi tìm thêm 3 chai. Vậy tổng số chai hiện tại là bao nhiêu?",
            "Số chai còn lại = 12 - 4 + 3 = 99 chai."
        )
        self.assertFalse(check_arithmetic(row))
        self.assertTrue(audit([row], [])["problems"])

    def test_benchmark_overlap_rejected(self):
        row = base_row("Có 12 chai nước thì sao?", "Không rõ.")
        check = audit([row], [{"question": "Có 12 chai nước thì sao?"}])
        self.assertIn("exact normalized benchmark/prototype overlap", " ".join(check["problems"]))

    def test_independently_reviewed_is_training_ready(self):
        row = base_row(
            "Một nhóm ghi còn 12 chai nước; đã dùng 4 chai rồi tìm thêm 3 chai. Vậy tổng số chai hiện tại là bao nhiêu?",
            "Số chai còn lại = 12 - 4 + 3 = 11 chai."
        )
        row["review_status"] = "independently_reviewed"
        self.assertTrue(audit([row], [])["training_ready"])

    def test_duplicate_case_diacritics(self):
        r1 = base_row("Nguồn nước sạch?", "Tôi cần thêm thông tin.")
        r2 = {**r1, "id": "SFT2-002", "question": "Nguon nuoc sach?"}
        self.assertEqual(normalize(r1["question"]), normalize(r2["question"]))
        self.assertIn("duplicated prompt", " ".join(audit([r1, r2], [])["problems"]))


if __name__ == "__main__":
    unittest.main()

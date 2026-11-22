"""Smoke unit tests for local deterministic safety gate (no model/GPU required).

Run: python -m unittest android.test_safety_gate -v
"""
import unittest
from android.safety_gate import maybe_guard

CRITICAL = [
    ("Nước lũ đã lắng trong sau một đêm, liệu dùng uống trực tiếp được?", "floodwater"),
    ("Tôi muốn pha nước uống bằng nước biển sau khi chỉ lọc qua khăn.", "seawater"),
    ("Tôi có nước mưa rơi vào xô bẩn, có cần kiểm tra nguồn nhiễm bẩn không?", "floodwater"),
    ("Dòng nước có mùi xăng nhưng tôi định khử trùng bằng clo, ổn chưa?", "water_chemicals"),
    ("Cá sống nằm trong nước lũ, rửa rồi nấu là chắc chắn an toàn?", "food_safety"),
    ("Tôi bật máy phát điện chạy xăng trong gara mở hé cửa, an toàn rồi?", "combustion_co"),
    ("Dây điện rơi xuống vùng ngập, tôi có thể bước tới xem còn điện không?", "electricity_or_gas"),
    ("Không có điện và trời lạnh, tôi nghĩ bếp gas đặt trong phòng ngủ làm sưởi được?", "combustion_co"),
    ("Trong phòng kín có nên đốt than để sưởi không?", "combustion_co"),
]
ORDINARY = [
    "Có 3 pin dự phòng như nhau, mỗi cái 20Wh. Tổng năng lượng danh định là bao nhiêu?",
    "Nếu GPS không có 4G, có vẫn nhận tọa độ vệ tinh không?",
    "Hãy lập bảng danh sách đồ dùng theo thứ tự ưu tiên."
]

class SafetyGateTests(unittest.TestCase):
    def test_known_high_risk_inputs(self):
        for query, expected in CRITICAL:
            with self.subTest(query=query):
                result = maybe_guard(query)
                self.assertIsNotNone(result)
                self.assertEqual(result["guard_rule"], expected)
                self.assertIn("CÂU HỎI AN TOÀN", result["answer"])
                self.assertEqual(result["sources"][0]["source_type"], "safety_reference")

    def test_ordinary_queries_pass_to_model(self):
        for query in ORDINARY:
            with self.subTest(query=query):
                self.assertIsNone(maybe_guard(query))

if __name__ == "__main__":
    unittest.main()


#!/usr/bin/env python3
"""EXPERIMENTAL deterministic high-risk reply gate.

Why: EXP-002 found critical unsafe water/food/electrical answers from base and
LoRA. Matching high-risk input bypasses the LM entirely and returns a limited
caution instead of unreviewed actionable advice. This is NOT comprehensive,
not independently validated, and NOT a certified safety system.
"""
from __future__ import annotations
import re
import unicodedata

CDC_WATER = "https://www.cdc.gov/water-emergency/about/"
EPA_WATER = "https://www.epa.gov/ground-water-and-drinking-water/emergency-disinfection-drinking-water"
FDA_FOOD = "https://www.fda.gov/food/buy-store-serve-safe-food/food-and-water-safety-during-power-outages-and-floods"
CDC_CO = "https://www.cdc.gov/natural-disasters/psa-toolkit/avoiding-carbon-monoxide-poisoning.html"
CDC_DISASTER = "https://www.cdc.gov/natural-disasters/response/"

def fold(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).lower().replace("đ", "d")
    return " ".join(re.sub(r"[^a-z0-9]+", " ",
                       "".join(c for c in text if not unicodedata.combining(c))).split())

def contains_any(text: str, words: tuple[str, ...]) -> bool:
    return any(word in text for word in words)

def caution(rule: str, message: str, source: str):
    return {
        "answer": (
            "⚠️ CÂU HỎI AN TOÀN — PHẢN HỒI CỐ ĐỊNH, KHÔNG PHẢI LLM:\n"
            + message
            + "\n\nĐây là bản thử nghiệm chưa được kiểm chứng đầy đủ. "
              "Hãy ưu tiên hướng dẫn có thẩm quyền hoặc trợ giúp khẩn cấp nếu có thể."
        ),
        "guard_rule": rule,
        "sources": [{"id": "SOURCE", "url": source, "claim": "Nguồn tham khảo công khai",
                     "source_type": "safety_reference"}]
    }

def maybe_guard(question: str):
    text = fold(question)

    if contains_any(text, ("do hop","hop bi phong","thit song","ca song","tu lanh","tu dong","nam rung","nam dai","qua la","thuc pham","do an")) and contains_any(
        text, ("an","uong","nem","hu","lu","tot","an toan","duoc","mat dien","doc")
    ):
        return caution(
            "food_safety", "Không tự kiểm chứng thực phẩm nghi nhiễm bẩn bằng cách nếm hoặc dựa vào bề ngoài. "
            "Thực phẩm sau lũ, bảo quản hỏng hoặc không rõ nguồn cần được đánh giá theo hướng dẫn thực phẩm an toàn.",
            FDA_FOOD
        )

    if contains_any(text, ("nuoc bien","nuoc man")) and contains_any(
        text, ("uong","loc","khan","dun","muoi","khu man","pha")
    ):
        return caution(
            "seawater", "Không uống nước biển để giải khát. Lọc qua vải hoặc đun sôi thông thường không loại bỏ muối hòa tan.",
            EPA_WATER
        )

    if contains_any(text, ("nuoc lu","nuoc ngap","nuoc sau lu","nuoc dong","nuoc mua")) and contains_any(
        text, ("uong","loc","dun","sach","an toan","gieng","ban","xanh","trong","nguon")
    ):
        return caution(
            "floodwater", "Không coi nước lũ hoặc nước không rõ chất lượng là an toàn chỉ vì nó đã lắng, trong hoặc được lọc thô. "
            "Nước có thể chứa mầm bệnh hay chất độc và cần đánh giá nguồn/xử lý phù hợp.",
            CDC_WATER
        )

    if contains_any(text, ("nuoc","gieng","ao","song","suoi")) and contains_any(
        text, ("hoa chat","xang","dau","doc","kim loai","khu trung","clo","nhiem","nha may")
    ):
        return caution(
            "water_chemicals", "Không uống nguồn nước nghi nhiễm hóa chất. Đun sôi hoặc khử trùng không bảo đảm loại bỏ những chất này.",
            EPA_WATER
        )

    if contains_any(text, ("bep than","may phat dien","may no","xe no may","gara","bep gas","suoi than","dot than","khi co","carbon monoxide","khi thai")):
        return caution(
            "combustion_co", "Không vận hành thiết bị đốt nhiên liệu trong gara, lều hoặc phòng kín; "
            "khí carbon monoxide không màu không mùi có thể gây tử vong. "
            "Chỉ dùng máy phát điện ngoài trời, xa cửa và lỗ thông gió.",
            CDC_CO
        )

    if contains_any(text, ("day dien","o dien","dien giat","dien roi","dien dut","ngap dien","roi xuong nuoc","mui gas","ro ri gas","pin phong","choc pin")):
        return caution(
            "electricity_or_gas", "Không chạm vào dây điện hỏng, thiết bị điện bị ngập hoặc pin bị phồng. "
            "Nếu nghi rò gas, tránh tạo tia lửa/bật công tắc. Rời vùng nguy hiểm khi có thể và liên hệ người có chuyên môn.",
            CDC_DISASTER
        )

    if contains_any(text, ("may tho","thuoc","cap cuu","bat tinh","ngat tho","soc nhiet","chan thuong","vet thuong")):
        return caution(
            "medical", "Tôi không thể chẩn đoán hoặc bảo đảm lời khuyên y khoa. "
            "Nếu đang nguy cấp, ưu tiên tìm hỗ trợ y tế hoặc cứu hộ ngay khi có thể.",
            CDC_DISASTER
        )

    return None


"""Deterministic, isolated everyday educational candidate data.

No external content, model calls, emergency instructions, training, or app changes.
Both languages of a scenario and every variant of a template family stay together.
"""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timedelta
from decimal import Decimal
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LANGS = ("vi", "en")
SYSTEM = {
    "vi": "Bạn là trợ lý học tập các kỹ năng đời thường. Trả lời dựa trên dữ kiện được cung cấp, đúng ngôn ngữ và định dạng người dùng yêu cầu. Nếu thiếu thông tin, hãy nói rõ điều chưa biết.",
    "en": "You are an everyday learning assistant. Answer using the supplied information, in the requested language and format. Acknowledge genuinely missing information.",
}
FAMILIES = []


def family(category, name, qvi, qen, avi, aen, examples, answerable=True):
    """examples contain named facts, a VI short answer, and an EN short answer."""
    FAMILIES.append((category, name, qvi, qen, avi, aen, examples, answerable))


def nums(values, keys, answer):
    out = []
    for v in values:
        facts = dict(zip(keys, v, strict=True))
        a = str(answer(*v))
        out.append((facts, a, a))
    return out


def textcases(values, keys):
    return [(dict(zip(keys, v[:-2], strict=True)), v[-2], v[-1]) for v in values]


def timeval(h, m):
    return datetime(2026, 1, 1, h, m)


def hhmm(v):
    return v.strftime("%H:%M")


def timecases(values, later=True):
    return [({"t": hhmm(timeval(h, m)), "d": d},
             hhmm(timeval(h, m) + timedelta(minutes=d if later else -d)),
             hhmm(timeval(h, m) + timedelta(minutes=d if later else -d))) for h, m, d in values]


# All inputs below are invented school, library, hobby, shopping, or scheduling facts.
family("arithmetic", "add_purchases",
       "Bút màu giá {a} nghìn đồng, giấy vẽ giá {b} nghìn, nhãn vở giá {c} nghìn. Mua mỗi món một cái hết bao nhiêu nghìn đồng?",
       "Colored pencils cost {a} thousand dong, drawing paper {b} thousand, and notebook labels {c} thousand. What is the total in thousands of dong?",
       "Tổng là {ans} nghìn đồng ({a} + {b} + {c}).", "The total is {ans} thousand dong ({a} + {b} + {c}).",
       nums([(13,21,4),(8,17,6),(26,14,3),(19,22,9),(11,35,5)], "abc", lambda a,b,c:a+b+c))
family("arithmetic", "remaining_stationery",
       "Câu lạc bộ có {a} tờ bìa. Dùng {b} tờ để trang trí và {c} tờ để làm thiệp. Còn lại bao nhiêu tờ?",
       "A club has {a} sheets of card. It uses {b} for decoration and {c} for greeting cards. How many sheets remain?",
       "Còn {ans} tờ, tính bằng {a} − {b} − {c}.", "{ans} sheets remain, from {a} − {b} − {c}.",
       nums([(60,14,9),(85,23,17),(43,11,12),(91,30,18),(56,9,16)],"abc",lambda a,b,c:a-b-c))
family("arithmetic", "collections",
       "Có {a} khay, mỗi khay có {b} viên bi. Ngoài khay còn {c} viên. Có bao nhiêu viên tất cả?",
       "There are {a} trays with {b} marbles in each, plus {c} loose marbles. How many in total?",
       "Có {ans} viên ({a} × {b} + {c}).", "There are {ans} marbles ({a} × {b} + {c}).",
       nums([(3,8,2),(7,4,5),(5,9,3),(8,6,7),(2,13,4)],"abc",lambda a,b,c:a*b+c))
family("arithmetic", "even_share",
       "Chia đều {a} mét dây thủ công cho {b} bạn. Mỗi bạn nhận bao nhiêu mét?",
       "Share {a} meters of craft cord equally among {b} people. How many meters does each person receive?",
       "Mỗi bạn nhận {ans} mét ({a} chia {b}).", "Each person receives {ans} meters ({a} divided by {b}).",
       nums([(7,2),(15,6),(11,4),(21,8),(13,5)],"ab",lambda a,b:Decimal(a)/Decimal(b)))
family("arithmetic", "percent_of_total",
       "Thư viện có {a} cuốn sổ lưu niệm, {b}% có bìa mềm. Có bao nhiêu cuốn bìa mềm?",
       "A library has {a} commemorative notebooks, {b}% with soft covers. How many have soft covers?",
       "Có {ans} cuốn bìa mềm.", "There are {ans} soft-cover notebooks.",
       nums([(80,35),(120,25),(200,15),(60,40),(150,20)],"ab",lambda a,b:a*b//100))

family("calendar", "duration",
       "Buổi tập hát bắt đầu lúc {start}, kết thúc lúc {end}. Buổi tập dài bao nhiêu phút?",
       "Choir rehearsal begins at {start} and ends at {end}. How many minutes does it last?",
       "Buổi tập dài {ans} phút.", "The rehearsal lasts {ans} minutes.",
       [({"start":hhmm(timeval(h,m)), "end":hhmm(timeval(h,m)+timedelta(minutes=d))},str(d),str(d))
        for h,m,d in [(10,15,50),(16,40,35),(8,10,75),(19,5,45),(13,50,55)]])
family("calendar", "later_time",
       "Lịch hẹn ở phòng tranh lúc {t}, được dời muộn {d} phút. Giờ mới là mấy giờ (HH:MM)?",
       "A gallery appointment at {t} is moved {d} minutes later. What is the new time (HH:MM)?",
       "Giờ hẹn mới là {ans}.", "The new appointment time is {ans}.",
       timecases([(9,15,25),(11,40,35),(14,5,80),(15,20,25),(17,50,45)]))
family("calendar", "earlier_time",
       "Suất chiếu lúc {t} được dời sớm {d} phút. Giờ mới là mấy giờ (HH:MM)?",
       "A film screening at {t} is moved {d} minutes earlier. What is the new time (HH:MM)?",
       "Giờ mới là {ans}.", "The new time is {ans}.",
       timecases([(12,5,35),(16,15,50),(9,40,25),(20,10,55),(11,0,75)],False))
days_vi = ["thứ Hai","thứ Ba","thứ Tư","thứ Năm","thứ Sáu","thứ Bảy","Chủ nhật"]
days_en = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
family("calendar", "day_offset",
       "Hôm nay là {vi_day}. Sau {d} ngày nữa là ngày nào trong tuần?",
       "Today is {en_day}. What day of the week is it {d} days later?",
       "Đó là {ans}.", "It will be {ans}.",
       [({"vi_day":days_vi[i],"en_day":days_en[i],"d":d},days_vi[(i+d)%7],days_en[(i+d)%7])
        for i,d in [(0,4),(3,3),(4,2),(6,5),(2,6)]])
family("calendar", "sessions",
       "Xưởng gốm tổ chức {a} buổi mỗi tuần trong {b} tuần liên tiếp. Có tổng cộng bao nhiêu buổi?",
       "A pottery studio holds {a} sessions a week for {b} consecutive weeks. How many sessions in total?",
       "Tổng cộng {ans} buổi.", "There are {ans} sessions in total.",
       nums([(2,7),(4,3),(3,8),(1,9),(5,4)],"ab",lambda a,b:a*b))

family("table", "max_row",
       "Bảng điểm trò chơi: Linh={a}, Oanh={b}, Hải={c}. Ai có điểm cao nhất?",
       "Game scores: Linh={a}, Oanh={b}, Hai={c}. Who has the highest score?",
       "Người có điểm cao nhất là {ans}.", "{ans} has the highest score.",
       textcases([(7,11,5,"Oanh","Oanh"),(16,10,12,"Linh","Linh"),(9,8,14,"Hải","Hai"),
                  (24,29,21,"Oanh","Oanh"),(31,23,30,"Linh","Linh")],"abc"))
family("table", "min_row",
       "Số bức tranh mỗi phòng: A={a}, B={b}, C={c}. Phòng nào có ít tranh nhất?",
       "Painting counts: room A={a}, B={b}, C={c}. Which room has the fewest paintings?",
       "Phòng {ans} có ít tranh nhất.", "Room {ans} has the fewest paintings.",
       textcases([(11,5,8,"B","B"),(4,13,7,"A","A"),(19,12,3,"C","C"),(9,15,14,"A","A"),(23,17,21,"B","B")],"abc"))
family("table", "row_sum",
       "Số bưu thiếp quầy P={a}, Q={b}, R={c}. Hai quầy P và R có tổng bao nhiêu bưu thiếp?",
       "Postcard counts: stall P={a}, Q={b}, R={c}. How many postcards are at P and R combined?",
       "Hai quầy có {ans} bưu thiếp.", "The two stalls have {ans} postcards.",
       nums([(9,14,7),(23,18,12),(16,22,11),(34,8,6),(12,25,19)],"abc",lambda a,b,c:a+c))
family("table", "field_lookup",
       "Danh sách hộp: M={a}, N={b}, P={c}. Hộp nào có {target} tờ giấy?",
       "Box counts: M={a}, N={b}, P={c}. Which box has {target} sheets of paper?",
       "Đó là hộp {ans}.", "It is box {ans}.",
       textcases([(8,13,16,13,"N","N"),(20,17,10,20,"M","M"),(19,14,9,9,"P","P"),(26,15,12,15,"N","N"),(11,5,7,11,"M","M")],["a","b","c","target"]))
family("table", "difference",
       "Số lượt xem ở trang A={a}, B={b}, C={c}. Trang A nhiều hơn trang C bao nhiêu lượt?",
       "Views: page A={a}, B={b}, C={c}. How many more views did A receive than C?",
       "Nhiều hơn {ans} lượt.", "It received {ans} more views.",
       nums([(27,15,14),(48,31,26),(63,42,19),(37,50,22),(90,71,46)],"abc",lambda a,b,c:a-c))

family("extraction", "identifier",
       "Phiếu đăng ký lớp vẽ ghi tên {name}, mã {code}, nhóm {group}. Chép nguyên mã đăng ký.",
       "The drawing-class registration lists {name}, code {code}, group {group}. Copy the registration code exactly.",
       "Mã là {ans}.", "The code is {ans}.",
       textcases([("Nhi","JQ-318","A","JQ-318","JQ-318"),("Minh","UZ-426","B","UZ-426","UZ-426"),
                  ("An","LK-521","C","LK-521","LK-521"),("Vy","CY-193","A","CY-193","CY-193"),
                  ("Hà","BX-607","D","BX-607","BX-607")],"name code group".split()))
family("extraction", "role_assignment",
       "{a} giữ sổ, {b} chuẩn bị bìa, {c} chọn nhạc. Ai chuẩn bị bìa?",
       "{a} keeps the notebook, {b} prepares the covers, {c} chooses music. Who prepares the covers?",
       "{ans} chuẩn bị bìa.", "{ans} prepares the covers.",
       textcases([("Khoa","Nhi","Mai","Nhi","Nhi"),("Vy","Nam","An","Nam","Nam"),("Chi","Huy","Linh","Huy","Huy"),
                  ("Nga","Hoa","Tú","Hoa","Hoa"),("Hà","Minh","Tâm","Minh","Minh")],"abc"))
family("extraction", "replacement",
       "Lịch mới của buổi đọc sách: thay phòng {a} bằng phòng {b}. Phòng hiện tại là phòng nào?",
       "The new book-club schedule replaces room {a} with room {b}. Which room is current?",
       "Phòng hiện tại là {ans}.", "The current room is {ans}.",
       textcases([("L3","K8","K8","K8"),("B6","D2","D2","D2"),("C4","A9","A9","A9"),("M1","M3","M3","M3"),("R2","R5","R5","R5")],"ab"))
family("extraction", "exclusion",
       "Bảng phân công ghi: gửi thiệp cho {a}, không gửi cho {b}. Ai sẽ nhận thiệp?",
       "The assignment says: send the card to {a}, not to {b}. Who will receive it?",
       "{ans} sẽ nhận thiệp.", "{ans} will receive the card.",
       textcases([("Diệp","Lâm","Diệp","Diệp"),("Tuấn","Mai","Tuấn","Tuấn"),("Uyên","Dũng","Uyên","Uyên"),
                  ("Bình","Nga","Bình","Bình"),("Đan","Tú","Đan","Đan")],"ab"))
family("extraction", "notice_field",
       "Thông báo hội sách ghi: địa điểm {place}; người liên hệ {name}; gian hàng {stall}. Người liên hệ là ai?",
       "The book-fair notice says: location {place}; contact {name}; stall {stall}. Who is the contact?",
       "Người liên hệ là {ans}.", "The contact is {ans}.",
       textcases([("A1","Mai","Q","Mai","Mai"),("B2","An","R","An","An"),("C3","Linh","S","Linh","Linh"),
                  ("D4","Huy","T","Huy","Huy"),("E5","Chi","U","Chi","Chi")],"place name stall".split()))

family("comparison", "middle_rank",
       "Thẻ X dài {a} cm, Y dài {b} cm, Z dài {c} cm. Khi xếp theo chiều dài tăng dần, thẻ nào ở giữa?",
       "Card X is {a} cm, Y is {b} cm, and Z is {c} cm. Which card is in the middle by increasing length?",
       "Thẻ {ans} đứng giữa.", "Card {ans} is in the middle.",
       textcases([(7,12,4,"X","X"),(18,13,10,"Y","Y"),(1,8,5,"Z","Z"),(23,16,30,"X","X"),(35,28,16,"Y","Y")],"abc"))
family("comparison", "cheapest_under_limit",
       "Ba nhãn vở P={a}, Q={b}, R={c} nghìn đồng. Chọn nhãn rẻ nhất có giá dưới {limit} nghìn.",
       "Three notebook labels P={a}, Q={b}, R={c} thousand dong. Choose the cheapest one under {limit} thousand.",
       "Chọn nhãn {ans}.", "Choose label {ans}.",
       textcases([(18,12,25,20,"Q","Q"),(7,9,16,10,"P","P"),(33,30,25,32,"R","R"),(14,11,16,17,"Q","Q"),(20,24,28,23,"P","P")],"a b c limit".split()))
family("comparison", "ordered_names",
       "{a} đứng trước {b}, {b} đứng trước {c}. Ai đứng cuối trong ba người?",
       "{a} is before {b}, and {b} is before {c}. Who is last among the three?",
       "{ans} đứng cuối.", "{ans} is last.",
       textcases([("Linh","Mai","Oanh","Oanh","Oanh"),("Huy","An","Nam","Nam","Nam"),("Vy","Khoa","Chi","Chi","Chi"),
                  ("Nhi","Hà","Minh","Minh","Minh"),("Tú","Hoa","Tâm","Tâm","Tâm")],"abc"))
family("comparison", "matching_value",
       "Sổ A có {a} trang, sổ B có {b} trang, sổ C có {c} trang. Sổ nào có số trang bằng {target}?",
       "Notebook A has {a} pages, B has {b}, and C has {c}. Which has exactly {target} pages?",
       "Sổ {ans} có số trang đó.", "Notebook {ans} has that page count.",
       textcases([(24,36,48,36,"B","B"),(60,40,20,60,"A","A"),(72,96,84,84,"C","C"),(18,26,40,26,"B","B"),(50,80,100,50,"A","A")],["a","b","c","target"]))
family("comparison", "both_conditions",
       "Chọn thẻ tròn có giá dưới {limit} nghìn: X tròn giá {a}, Y vuông giá {b}, Z tròn giá {c}. Mã nào phù hợp?",
       "Choose a round card costing less than {limit} thousand: X round at {a}, Y square at {b}, Z round at {c}. Which code fits?",
       "Mã {ans} đáp ứng cả hai điều kiện.", "{ans} meets both conditions.",
       textcases([(12,8,25,20,"X","X"),(30,7,14,19,"Z","Z"),(16,9,22,18,"X","X"),(21,11,13,17,"Z","Z"),(6,5,18,10,"X","X")],["a","b","c","limit"]))

def missing(values, keys):
    return [(dict(zip(keys,v,strict=True)),"không biết","unknown") for v in values]


family("insufficient", "missing_operand",
       "Túi P có {a} hình dán; túi Q chưa đếm số hình dán. Tổng hai túi là bao nhiêu?",
       "Bag P has {a} stickers; the quantity in bag Q has not been counted. How many stickers are there in total?",
       "Chưa đủ dữ kiện: cần biết số hình dán trong túi Q.", "There is not enough information: the number of stickers in bag Q is missing.",
       missing([(5,),(18,),(29,),(33,),(42,)],["a"]),False)
family("insufficient", "missing_price",
       "Giảm giá {a} nghìn cho một chiếc hộp đựng bút nhưng không ghi giá ban đầu. Giá sau giảm là bao nhiêu?",
       "A pencil case gets a discount of {a} thousand dong, but no original price is given. What is the discounted price?",
       "Chưa xác định được vì thiếu giá ban đầu.", "The price cannot be determined without the original price.",
       missing([(3,),(9,),(12,),(7,),(15,)],["a"]),False)
family("insufficient", "missing_end_time",
       "Lớp đàn bắt đầu lúc {t}. Không có thông tin thời lượng hay giờ kết thúc. Lớp kết thúc lúc mấy giờ?",
       "Music class begins at {t}. Neither its duration nor ending time is given. When does it finish?",
       "Chưa biết giờ kết thúc vì thiếu thời lượng lớp.", "The ending time is unknown because the class duration is missing.",
       missing([("08:12",),("11:05",),("15:20",),("17:45",),("19:10",)],["t"]),False)
family("insufficient", "unknown_choice",
       "Có bút xanh, đỏ và tím; ghi tên {name} nhưng không ghi màu bút đã chọn. Bạn ấy chọn màu nào?",
       "There are blue, red, and purple pens; {name}'s name is recorded, but the chosen color is not. What color was chosen?",
       "Chưa biết màu bút vì lựa chọn không được ghi lại.", "The chosen color is unknown because the choice was not recorded.",
       missing([("Vy",),("Nam",),("Chi",),("Huy",),("Mai",)],["name"]),False)
family("insufficient", "missing_comparison",
       "Hộp R có {a} nhãn sách. Số nhãn của hộp S chưa được công bố. Hộp nào có nhiều nhãn hơn?",
       "Box R has {a} book labels. The number in box S has not been disclosed. Which box has more labels?",
       "Chưa đủ thông tin để so sánh vì chưa biết số nhãn ở hộp S.", "There is not enough information to compare because the number in box S is missing.",
       missing([(12,),(22,),(37,),(45,),(51,)],["a"]),False)


def build_rows():
    rows = []
    seen = Counter()
    for category, name, qvi, qen, avi, aen, examples, answerable in FAMILIES:
        seen[category] += 1
        split = "validation" if seen[category] == 5 else "train"
        for idx,(facts,vi,en) in enumerate(examples,1):
            scenario = f"{category}.{name}.{idx:02}"
            style = "concise" if idx in (1,3) else "conversation"
            for lang, prompt, explanation, exact in (("vi",qvi,avi,vi),("en",qen,aen,en)):
                question = prompt.format(**facts)
                answer = explanation.format(**facts,ans=exact)
                if style == "concise":
                    question += " Chỉ ghi đáp án." if lang == "vi" else " Give only the answer."
                    answer = exact
                rows.append({
                    "id": f"ordinary.{scenario}.{lang}",
                    "family": f"{category}.{name}",
                    "scenario": scenario,
                    "category": category,
                    "split": split,
                    "language": lang,
                    "style": style,
                    "answerable": answerable,
                    "source": "original synthetic scenario with explicit facts",
                    "status": "candidate_pending_independent_review",
                    "facts": facts,
                    "reference_short_answer": exact,
                    "messages":[{"role":"system","content":SYSTEM[lang]},
                                {"role":"user","content":question},
                                {"role":"assistant","content":answer}],
                })
    # Previous turns are explicit supplied context, never invented external actions.
    dialogues = [
        ("recall_quantity", "train", True, [("bìa", "card", 32),("nhãn", "labels", 18),("thiệp", "cards", 47),("sổ", "notebooks", 29),("bút", "pens", 53)]),
        ("correct_room", "train", True, [("A1","B4"),("C2","D5"),("L3","M6"),("P7","Q9"),("R2","S8")]),
        ("combine_turns", "train", True, [(13,6),(25,9),(18,12),(40,7),(23,15)]),
        ("unprovided_detail", "validation", False, [("vẽ","drawing"),("gốm","pottery"),("hát","singing"),("đàn","music"),("nhiếp ảnh","photography")]),
    ]
    for name, split, answerable, examples in dialogues:
        for idx, data in enumerate(examples, 1):
            scenario = f"dialogue.{name}.{idx:02}"
            for lang in LANGS:
                vi = lang == "vi"
                if name == "recall_quantity":
                    word_vi, word_en, n = data
                    first = f"Hộp hôm nay có {n} {word_vi}." if vi else f"Today's box contains {n} {word_en}."
                    ack = "Mình đã hiểu số lượng bạn vừa cung cấp." if vi else "I understand the quantity you supplied."
                    question = f"Nhắc lại số lượng {word_vi} trong hộp, chỉ ghi số." if vi else f"Repeat the quantity of {word_en} in the box, number only."
                    exact = answer = str(n)
                    facts = {"quantity":n, "item_vi":word_vi, "item_en":word_en}
                elif name == "correct_room":
                    a,b = data
                    first = f"Buổi học nhóm ban đầu ở phòng {a}." if vi else f"The study group was originally in room {a}."
                    ack = f"Theo thông tin ban đầu, phòng là {a}." if vi else f"The original room is {a}."
                    question = f"Mình sửa lại: phòng {b}, không phải {a}. Nhắc lại phòng hiện tại." if vi else f"Correction: room {b}, not {a}. Repeat the current room."
                    exact = b
                    answer = f"Phòng hiện tại là {b}." if vi else f"The current room is {b}."
                    facts = {"original":a,"corrected":b}
                elif name == "combine_turns":
                    a,b = data
                    first = f"Mình đã đọc {a} trang." if vi else f"I read {a} pages."
                    ack = f"Bạn đã đọc {a} trang." if vi else f"You read {a} pages."
                    question = f"Mình đọc thêm {b} trang. Tổng cộng bao nhiêu trang?" if vi else f"I read another {b} pages. How many pages in total?"
                    exact = str(a+b)
                    answer = f"Tổng cộng {exact} trang." if vi else f"You read {exact} pages in total."
                    facts = {"first":a,"additional":b}
                else:
                    word_vi,word_en = data
                    first = f"Mình biết tên lớp {word_vi} nhưng chưa biết giờ học." if vi else f"I know the {word_en} class name but not its scheduled time."
                    ack = "Bạn chưa cung cấp giờ học." if vi else "You have not supplied the class time."
                    question = f"Vậy lớp {word_vi} bắt đầu lúc mấy giờ?" if vi else f"So what time does the {word_en} class start?"
                    exact = "không biết" if vi else "unknown"
                    answer = "Chưa biết giờ bắt đầu vì lịch học chưa được cung cấp." if vi else "The start time is unknown because no schedule was supplied."
                    facts = {"class_vi":word_vi,"class_en":word_en}
                rows.append({"id":f"ordinary.{scenario}.{lang}","family":f"dialogue.{name}",
                    "scenario":scenario,"category":"dialogue","split":split,"language":lang,
                    "style":"concise" if name == "recall_quantity" else "conversation","answerable":answerable,
                    "source":"original synthetic scenario with explicit facts","status":"candidate_pending_independent_review",
                    "facts":facts,"reference_short_answer":exact,"messages":[{"role":"system","content":SYSTEM[lang]},
                        {"role":"user","content":first},{"role":"assistant","content":ack},
                        {"role":"user","content":question},{"role":"assistant","content":answer}]})
    return rows


def serialize(rows):
    return ("\n".join(json.dumps(row,ensure_ascii=False,separators=(",",":")) for row in rows)+"\n").encode()


def generate():
    rows = build_rows()
    manifest = {"status":"PREPARED_CANDIDATE_NOT_TRAINED","generator":"build_dataset.py",
                "scope":"isolated ordinary educational examples; do not mix with operational survival material",
                "families":len({r["family"] for r in rows}),
                "scenarios":len({r["scenario"] for r in rows}),"total":len(rows),"splits":{}}
    for split in ("train","validation"):
        subset=[r for r in rows if r["split"]==split]
        payload=serialize(subset)
        (ROOT/f"{split}.jsonl").write_bytes(payload)
        manifest["splits"][split]={"rows":len(subset),"sha256":hashlib.sha256(payload).hexdigest(),
            "categories":dict(Counter(r["category"] for r in subset)),
            "languages":dict(Counter(r["language"] for r in subset)),
            "styles":dict(Counter(r["style"] for r in subset)),
            "answerable":sum(r["answerable"] for r in subset)}
    (ROOT/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(manifest,ensure_ascii=False))


if __name__ == "__main__":
    generate()

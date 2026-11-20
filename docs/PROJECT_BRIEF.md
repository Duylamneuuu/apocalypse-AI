# Product brief — Apocalypse AI (working name LastSignal)

## Vision

Một trợ lý AI **offline trên Android**, chạy bằng model nhỏ, giúp người dùng hỏi đáp những tình huống sinh tồn giả định, thiếu hạ tầng hoặc mất Internet. Đây là một **thử nghiệm kỹ thuật và học hỏi**, không phải app cứu hộ được chứng nhận.

## Không phải

- Không phải game, thế giới hậu tận thế hay chatbot nhập vai.
- Không phải dịch vụ cứu hộ, công cụ chẩn đoán hoặc lời khuyên an toàn chắc chắn.
- Không phụ thuộc vào cloud API trong lúc sử dụng offline.

## MVP

1. Text Q&A offline trên Android; ưu tiên tiếng Việt.
2. Trả lời ngắn, có ưu tiên, nêu giả định, giới hạn và rủi ro.
3. Có thể đọc nguồn kiến thức lưu sẵn (local retrieval/RAG) và dẫn nguồn.
4. Có phương án B: model chủ yếu dùng tiếng Anh và bộ dịch VI↔EN offline nếu chất lượng tốt hơn.
5. Đo kích thước model, RAM, token/s, độ trễ, nhiệt và hao pin.

## Technical hypothesis

So sánh model nhỏ ~300–600M với Qwen3-0.6B hiện tại; LoRA có cải thiện format/độ chính xác không? Chất lượng tiếng Việt, hiểu phủ định và giảm khẳng định thiếu cơ sở quan trọng hơn benchmark thuần túy.

## Evaluation / definition of success

- Fixed holdout set chưa xuất hiện trong training; so sánh trước/sau cùng câu hỏi.
- Tập trung vào tình huống mới, hiểu đúng dữ kiện, không bịa sự kiện hiện tại.
- Nội dung về nước, thực phẩm lạ, thuốc, khí độc, thời tiết và định hướng phải qua kiểm tra nguồn chuyên môn.
- Incorrect high-risk advice = hard failure, không chỉ tính trung bình điểm.
- Offline Android inference chạy được trên máy thật, không cần Internet.

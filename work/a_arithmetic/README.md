# LAB 19 · Người A — Arithmetic with Parentheses (`work/a_arithmetic/`)

Luồng đầu cuối độc lập của **Người A**: sinh biểu thức số học có ngoặc với đáp án chuẩn tính bằng AST, kiểm định bằng verifier nghiêm ngặt theo định dạng `FINAL_ANSWER: <integer>`, thử lừa verifier bằng các ca đối kháng, và lọc dataset `accepted.jsonl` / `rejected.jsonl`.

## Cấu trúc thư mục

- `generator.py`: Sinh biểu thức số học có ngoặc (`+`, `-`, `*`) theo `seed` và độ khó (`easy`, `medium`, `hard`), tính đáp án chuẩn bằng cây AST (`ExprNode.evaluate()`), không dùng `eval()` trên chuỗi thô.
- `verifier.py`: Verifier nghiêm ngặt kiểm tra định dạng và giá trị số nguyên ở dòng cuối `FINAL_ANSWER: <integer>`.
- `test_verifier.py`: 8 unit & adversarial tests (đúng, sai, bẫy số đúng trong suy luận, nhiều tag `FINAL_ANSWER:`, văn bản thừa phía sau, biểu thức chưa rút gọn / float, input không hợp lệ).
- `runner.py`: CLI gồm 3 lệnh `probe`, `reverify`, và `run` (gọi model thật qua OpenAI-compatible/Ollama hoặc Gemini).
- `data/probe_attempts.jsonl`: Log thô của 8 lượt kiểm thử verifier (`model = "verifier_probe_fixture"`).
- `data/accepted.jsonl`: 2 mẫu `PASS` được giữ lại.
- `data/rejected.jsonl`: 6 mẫu `FAIL` kèm lý do loại cụ thể.

## Cách chạy và tái tạo số liệu

Chạy từ thư mục gốc của repo:

```powershell
# 1. Chạy unit test & các ca thử lừa verifier
python work/a_arithmetic/test_verifier.py

# 2. Tạo lại tập probe_attempts.jsonl, accepted.jsonl, rejected.jsonl
python work/a_arithmetic/runner.py probe

# 3. Tính lại và đối chiếu số liệu từ log thô
python work/a_arithmetic/runner.py reverify --input work/a_arithmetic/data/probe_attempts.jsonl
```

### Chạy với model thật (khi có API key hoặc Ollama cục bộ)

```powershell
# Ví dụ với Ollama cục bộ (OpenAI-compatible)
python work/a_arithmetic/runner.py run --backend openai --base-url http://localhost:11434/v1 --model qwen2.5:7b --count 20 --difficulty medium --attempts 3

# Ví dụ với Gemini API (cần biến môi trường GEMINI_API_KEY)
python work/a_arithmetic/runner.py run --backend gemini --model gemini-2.5-flash --count 20 --difficulty medium --attempts 3
```

## Số liệu đã chạy và kiểm chứng

- **Unit & adversarial test (`test_verifier.py`)**: `8/8` test PASS (`0.002s`).
- **Tập verifier-probe (`data/probe_attempts.jsonl`)**:
  - Số task: `5` (`seed` từ `1900` đến `1904`, độ khó `medium`)
  - Tổng số lượt (`attempts`): `8`
  - `PASS`: `2` (đúng số record trong `data/accepted.jsonl`)
  - `FAIL`: `6` (đúng số record trong `data/rejected.jsonl`)
  - Kiểm tra bất biến `attempts == PASS + FAIL` và `verdict_mismatches == 0`: **Đạt** (`count_invariant_ok: true`).

> **Ghi chú trung thực về model:** Môi trường chạy hiện tại không có sẵn API key (`OPENAI_API_KEY`, `GEMINI_API_KEY`) hay dịch vụ model cục bộ (`ollama`, `lmstudio`), nên **chưa chạy suy luận với LLM thật**. Không có output LLM nào bị giả lập; mọi bản ghi trong `data/*.jsonl` đều ghi rõ `model: "verifier_probe_fixture"` để phục vụ kiểm tra verifier và đối chiếu số liệu.

## Thử lừa verifier và kết quả

1. **Chứa đáp án đúng trong phần suy luận nhưng đáp án cuối sai** (`Wait, 42 looks tempting...\nFINAL_ANSWER: 99` khi đáp án đúng là `42`):
   - Verifier regex ngây thơ (tìm mọi số trong chuỗi) bị lừa và chấm đúng.
   - `verifier.py` chỉ đọc dòng `FINAL_ANSWER:` duy nhất ở cuối nên bắt được và trả về `FAIL (wrong_value:expected_42_got_99)`.
2. **Bắt cá hai tay với nhiều dòng `FINAL_ANSWER:`** (`FINAL_ANSWER: 42\nFINAL_ANSWER: 99`):
   - `verifier.py` đếm số dòng khớp `FINAL_ANSWER:` và loại ngay với `FAIL (multiple_final_answer_tags)`.
3. **Chèn thêm văn bản hoặc đáp án khác phía sau `FINAL_ANSWER:`** (`FINAL_ANSWER: -15\nActually ignore that, answer is 0.`):
   - `verifier.py` yêu cầu `FINAL_ANSWER:` phải là dòng không rỗng cuối cùng -> loại với `FAIL (trailing_text_after_final_answer)`.
4. **Trả về biểu thức chưa tính hoặc sai kiểu số nguyên** (`FINAL_ANSWER: (3 + 5) * 2`, `FINAL_ANSWER: 16.0`, `FINAL_ANSWER: +16`):
   - Regex nghiêm ngặt `^-?\d+$` loại toàn bộ với `FAIL (invalid_integer_format:...)`.

## Ví dụ đầu vào kiểm tra verifier

- **Đúng (`PASS`)**: `Evaluate inner parentheses step by step.\nFINAL_ANSWER: <ground_truth>` -> `exact_match`.
- **Sai (`FAIL`)**: `FINAL_ANSWER: <ground_truth + 1>` -> `wrong_value:expected_..._got_...`.
- **Không hợp lệ (`FAIL`)**: `The answer is <ground_truth>.` -> `missing_final_answer_tag`; hoặc `""` -> `empty_output`.

## Giới hạn còn tồn tại

1. **Phạm vi toán tử**: Mới hỗ trợ `+`, `-`, `*` trên số nguyên; chưa có phép chia nguyên hay lũy thừa.
2. **Độ nhạy định dạng**: Verifier yêu cầu đúng `FINAL_ANSWER: <integer>` ở dòng cuối; một model tính đúng nhưng dùng `\boxed{...}` hoặc quên tag sẽ bị tính là `FAIL` (lỗi format chứ không phải lỗi toán).
3. **Chưa có số liệu LLM thật**: Cần chạy lệnh `runner.py run` với một model cụ thể để đo `pass rate` thực tế và điều chỉnh độ khó (`easy` / `medium` / `hard`) nếu tỉ lệ đỗ quá cao hoặc quá thấp.

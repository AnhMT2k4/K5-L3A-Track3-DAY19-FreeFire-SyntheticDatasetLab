# LAB 19 · Mai Tuấn Anh — Arithmetic with Parentheses (`work/a_arithmetic/`)

Luồng đầu cuối độc lập của **Mai Tuấn Anh**: sinh biểu thức số học có ngoặc với đáp án chuẩn tính bằng AST, kiểm định bằng verifier nghiêm ngặt theo định dạng `FINAL_ANSWER: <integer>`, thử lừa verifier bằng các ca đối kháng, và lọc dataset `accepted.jsonl` / `rejected.jsonl`.

Dùng Codex hỗ trợ chỉnh sửa mã, kiểm tra và viết báo cáo; số liệu được tính lại từ log thô.

## Cấu trúc thư mục

- `generator.py`: Sinh biểu thức số học có ngoặc (`+`, `-`, `*`) theo `seed` và độ khó (`easy`, `medium`, `hard`), tính đáp án chuẩn bằng cây AST (`ExprNode.evaluate()`), không dùng `eval()` trên chuỗi thô.
- `verifier.py`: Verifier nghiêm ngặt kiểm tra định dạng và giá trị số nguyên ở dòng cuối `FINAL_ANSWER: <integer>`.
- `test_verifier.py`: 8 unit & adversarial tests (đúng, sai, bẫy số đúng trong suy luận, nhiều tag `FINAL_ANSWER:`, văn bản thừa phía sau, biểu thức chưa rút gọn / float, input không hợp lệ).
- `runner.py`: CLI gồm 3 lệnh `probe`, `reverify`, và `run` (gọi model thật qua OpenAI-compatible/Ollama hoặc Gemini).
- `data/attempts.jsonl`: Log thô của 60 lượt chạy model thật (`gemini:gemini-3.8-flash`, `temperature=0.7`, `20` task `medium`, `3` lượt/task).
- `data/accepted.jsonl`: 5 mẫu `PASS` được giữ lại từ model thật.
- `data/rejected.jsonl`: 55 lượt lỗi API bị verifier gắn `FAIL`; đây không phải 55 câu trả lời sai của model. Xem phần số liệu bên dưới.

## Cách chạy và tái tạo số liệu

Chạy từ thư mục gốc của repo:

```powershell
# 1. Chạy unit test & các ca thử lừa verifier
python work/a_arithmetic/test_verifier.py

# 2. Tính lại và đối chiếu số liệu từ log thô của lần chạy model thật
python work/a_arithmetic/runner.py reverify --input work/a_arithmetic/data/attempts.jsonl
```

### Chạy với model thật (khi có API key hoặc Ollama cục bộ)

```powershell
# Ví dụ với Ollama cục bộ (OpenAI-compatible)
python work/a_arithmetic/runner.py run --backend openai --base-url http://localhost:11434/v1 --model qwen2.5:7b --count 20 --difficulty medium --attempts 3

# Ví dụ với Gemini API (cần biến môi trường GEMINI_API_KEY)
python work/a_arithmetic/runner.py run --backend gemini --model gemini-2.5-flash --count 20 --difficulty medium --attempts 3
```

## Số liệu đã chạy và kiểm chứng

### Gemini thật (03/12/2026)

| Model, mức | Log thô | Lượt API thành công | PASS | FAIL do output model | Lỗi API |
|---|---|---:|---:|---:|---:|
| `gemini-2.5-flash`, medium | `data/gemini/attempts.jsonl` | 15 | 15 | 0 | 0 |
| `gemini-2.5-flash`, hard | `data/gemini_hard/attempts.jsonl` | 15 | 15 | 0 | 0 |
| `gemini-3.8-flash`, medium | `data/attempts.jsonl` | 5 | 5 | 0 | 55 |

Mỗi batch dùng temperature `0.7`. Hai batch `gemini-2.5-flash` có 5 task × 3 lượt; batch `gemini-3.8-flash` có 20 task × 3 lượt. Cả ba log đã được `runner.py reverify` kiểm lại với `verdict_mismatches = 0` và `count_invariant_ok = true`.

**Đọc đúng batch 60 lượt:** 55 record trong `data/rejected.jsonl` có `raw_output` bắt đầu bằng `__API_ERROR__:` (429/503) và bị verifier gắn `missing_final_answer_tag`. Đó là lỗi gọi API, **không phải 55 lời giải sai của model**. Chỉ 5 lượt API thành công, cả 5 PASS. Giữ log để kiểm chứng sự cố; không dùng 5/60 làm pass rate của model. `runner.py` hiện có `--delay` và retry khi gặp 429/503; nếu vẫn lỗi, lệnh dừng mà không ghi batch mới thành FAIL.

### Verifier probe (không phải LLM)

`test_verifier.py` có 8 unit/adversarial test. Tập probe cũ có 8 lượt trên 5 task, 2 PASS và 6 FAIL, nhưng `data/accepted.jsonl` và `data/rejected.jsonl` hiện đã được batch 60 lượt ghi lại. Muốn tái tạo probe, chạy `python work/a_arithmetic/runner.py probe --out-dir work/a_arithmetic/data/probe` để không ghi đè dữ liệu model. Các probe là ca thử verifier, không được tính vào tỉ lệ model.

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
3. **Độ khó chưa phân tách được model**: 35/35 lượt API thành công ở ba batch đều PASS. Cần tăng độ sâu biểu thức hoặc thử model yếu hơn để quan sát lỗi tính toán.
4. **Quota API**: Batch 60 lượt có 55 lỗi 429/503; dùng `--delay` và retry, đồng thời báo riêng lỗi API khi tính số liệu.

## Nguồn dữ liệu và model sử dụng

- **Dữ liệu đầu vào (synthetic)**: Sinh hoàn toàn bằng code cục bộ trong `generator.py` từ seed số nguyên (`1900`–`1919`), không dùng bộ dữ liệu bên ngoài.
- **Model**: `gemini-2.5-flash` và `gemini-3.8-flash` gọi qua Google Gemini API (`google-genai`).

# LAB 19 · Nguyễn Hữu Tiến — Dataset xếp lịch có verifier

Dùng Codex hỗ trợ viết mã, test và báo cáo; số liệu được audit lại từ output thô.

## Bài toán

Model nhận 6 ca `D1`–`D6`, 4 người và danh sách ca mỗi người không thể trực. Output phải là **một JSON object duy nhất** ánh xạ từng ca sang một người. Verifier kiểm đủ và chỉ đúng 6 ca, tên người hợp lệ, không xếp vào ca bận, tối đa 2 ca/người, và hai ca liên tiếp không cùng người. Generator cài sẵn một lịch hợp lệ trước khi sinh ca bận nên mọi task đều có lời giải. Task này hữu ích để thử khả năng tuân thủ nhiều ràng buộc cùng lúc; verifier chấm tự động được.

Chạy bằng Python 3, không cần thư viện ngoài:

```powershell
python work/b_schedule/schedule_lab.py run --tasks 10 --attempts 5
python work/b_schedule/schedule_lab.py audit
python -m unittest discover -s work/b_schedule -p 'test_*.py' -v
```

`run` tạo `data/prompts.jsonl`, `attempts.jsonl`, `accepted.jsonl`, `rejected.jsonl`, `summary.json`. Mỗi attempt có `task_id`, `seed`, `prompt`, `model`, `attempt`, `raw_output`, `verdict`, `reason`, `task`. `audit` chạy lại verifier trên **mọi output thô** và đối chiếu hai file lọc với số tổng. Chạy lại cùng tham số sẽ ghi đè dataset bằng cùng kết quả vì seed cố định.

## Kết quả đã chạy

### Gemini thật (03/12/2026)

Chạy `gemini-2.5-flash`, temperature `0.7`, 5 task × 3 lượt: **15 attempts, 3 PASS, 12 FAIL**. Lý do loại: `invalid_json` 8, `unavailable_person` 4. Output thô và các tập đã lọc nằm trong `data/gemini/`; `python work/b_schedule/schedule_lab.py audit --out work/b_schedule/data/gemini` đã chấm lại toàn bộ và khớp 3 accepted, 12 rejected. Đây là số liệu LLM thật, tách riêng khỏi baseline bên dưới. Mẫu nhỏ nên chưa đại diện cho năng lực chung của model.

### Baseline offline (không phải LLM)

Ngày 03/12/2026, chạy 10 task × 5 lượt với `stochastic_baseline_not_llm`: **50 attempts, 7 PASS, 43 FAIL**; giữ 7 record, loại 43. Lý do loại: `unavailable_person` 12, `missing_or_extra_shift` 12, `invalid_json` 11, `unknown_person` 8. Có thể tính lại bằng `audit` hoặc đếm dòng JSONL. Baseline là policy ngẫu nhiên sinh từ lịch chuẩn rồi cố ý làm hỏng một số lượt để kiểm tra pipeline; **đây không phải kết quả chạy LLM**. Không dùng dữ liệu bên ngoài.

## Thử lừa verifier

- Thêm lời dẫn trước JSON hợp lệ: bị `invalid_json`, vì verifier yêu cầu đúng một object.
- Lặp key `D1` với hai giá trị để JSON parser thông thường âm thầm giữ giá trị cuối: bị `invalid_json`.
- Bỏ ca hoặc thêm `D7`: bị `missing_or_extra_shift`.
- Dùng người không có trong đề hoặc xếp vào ca bận: bị `unknown_person` hoặc `unavailable_person`.

Các trường hợp trên nằm trong `test_schedule_lab.py`. Một lịch hợp lệ từ `reference` luôn PASS trong 100 seed đã thử. Verifier cũng kiểm quá tải và ca liền kề.

## Dùng output từ model thật

Nếu đã có `GEMINI_API_KEY` trong môi trường, có thể gọi Gemini trực tiếp và giữ dataset baseline ở thư mục riêng:

```powershell
python work/b_schedule/schedule_lab.py run --model gemini-2.5-flash --tasks 5 --attempts 3 --out work/b_schedule/data/gemini
python work/b_schedule/schedule_lab.py audit --out work/b_schedule/data/gemini
```

Hoặc dùng `python work/run_models.py` để chạy cả A và B; lệnh này đọc key từ `.env.local` ở gốc repo.

`data/prompts.jsonl` chứa prompt cho từng `(task_id, attempt)`. Gọi model bạn có sẵn cho từng dòng và lưu một file JSONL với đúng ba trường `task_id`, `attempt`, `raw_output` (output nguyên văn). Sau đó chạy:

```powershell
python work/b_schedule/schedule_lab.py run --tasks 10 --attempts 5 --responses path/to/model_responses.jsonl --out path/to/llm_dataset
python work/b_schedule/schedule_lab.py audit --out path/to/llm_dataset
```

Ghi tên, phiên bản, cấu hình model và cách gọi thật trong báo cáo khi dùng lệnh này; mã hiện gắn nhãn `external_user_supplied` vì không thể tự xác thực nguồn file. Để giữ kết quả baseline, dùng `--out` riêng như trên.

## Giới hạn

Đã có batch Gemini nhỏ, nhưng chưa thử model khác hoặc nhiều seed hơn. Bài toán cố tình nhỏ, chưa có ưu tiên cá nhân, cân bằng công bằng dài hạn hay ngày giờ thực. Policy baseline dùng lịch chuẩn để tạo PASS nên tỉ lệ 7/50 **không phản ánh năng lực model**. Tỉ lệ Gemini 3/15 là quan sát riêng trên 5 task, không phải ước lượng tổng quát.

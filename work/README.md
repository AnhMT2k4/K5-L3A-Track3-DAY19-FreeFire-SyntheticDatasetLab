# LAB 19 — nhóm 2 người

Nhóm gồm **Mai Tuấn Anh** và **Nguyễn Hữu Tiến**. Hai bài chạy độc lập, mỗi bài có generator, verifier, dữ liệu và báo cáo riêng:

Nhóm dùng Codex hỗ trợ viết/chỉnh sửa code, test và báo cáo; mọi số liệu nêu dưới đây được đối chiếu với log và verifier. Thông tin thành viên, vai trò và bằng chứng cá nhân nằm trong [TEAM.md](../TEAM.md).

| Người | Bài | Kiểm tra độc lập | Trạng thái dữ liệu hiện tại |
|---|---|---|---|
| Mai Tuấn Anh | [Số học có ngoặc](a_arithmetic/README.md) | `python work/a_arithmetic/test_verifier.py` và `python work/a_arithmetic/runner.py reverify --input work/a_arithmetic/data/gemini/attempts.jsonl` | Gemini 2.5: medium 15/15, hard 15/15 PASS. Gemini 3.8: 5/5 lượt API thành công PASS; 55 lỗi API có trong log 60 lượt và file rejected, không phải lời giải sai |
| Nguyễn Hữu Tiến | [Xếp lịch](b_schedule/README.md) | `python -m unittest discover -s work/b_schedule -p 'test_*.py'` và `python work/b_schedule/schedule_lab.py audit --out work/b_schedule/data/gemini` | Gemini 3 PASS, 12 FAIL. Baseline riêng: 7 PASS, 43 FAIL |

Các tập probe/baseline chỉ kiểm thử verifier và pipeline. Batch Gemini 2.5 nằm trong `data/gemini/` của từng bài; A còn có `data/gemini_hard/`. Batch Gemini 3.8 của A nằm ở `a_arithmetic/data/attempts.jsonl`; 55 record FAIL tại đó là lỗi API 429/503, không phải câu trả lời sai của model. Cả hai README ghi cách tái tạo và giới hạn. A chưa quan sát được lỗi giải toán ở 35 lượt API thành công; B đã có cả PASS và FAIL từ output model.

## Chạy cùng Gemini

Tạo `.env.local` ở gốc repo, chỉ một dòng `GEMINI_API_KEY=...`. File đã được `.gitignore` bỏ qua. Không đưa key vào tham số CLI, README hoặc commit. Sau đó chạy:

```powershell
python work/run_models.py --model gemini-2.5-flash --tasks 5 --attempts 3
```

Lệnh chạy A rồi B, mỗi bài 15 lượt model thật, ghi vào `work/a_arithmetic/data/gemini/` và `work/b_schedule/data/gemini/` để giữ nguyên dữ liệu probe/baseline. Nó chạy lại verifier/audit sau mỗi bài. Nếu một lời gọi API lỗi, tiến trình dừng và không ghi một batch giả thành FAIL. Để thử A ở mức khó mà không chạy lại B: `python work/run_models.py --only a --a-difficulty hard --tasks 5 --attempts 3`.

Không cần chạy lệnh chung để hai bài hoạt động: mỗi người vẫn có thể tự chạy lệnh trong README riêng.

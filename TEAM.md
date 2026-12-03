# Team

LAB 19 · Dataset từ environment của bạn. Nhóm 1–3 người · 105 phút trong buổi · nộp 12:45–13:00.

Hai phần: **environment** (task + verifier) và **dataset** (sinh → chấm → lọc). Nộp ba thứ: code, dataset, README một trang. Cách chấm: [RUBRIC.md](RUBRIC.md).

## Thông tin nhóm

- Tên nhóm (`TenNhom`, không dấu, không khoảng trắng): `FreeFire`
- Lớp: `L3A`
- Nơi nộp (repo, notebook hoặc thư mục; hình thức tự do, miễn người khác mở ra và hiểu được): [GitHub repo](https://github.com/AnhMT2k4/K5-L3A-Track3-DAY19-FreeFire-SyntheticDatasetLab), bắt đầu từ [README bài nộp](work/README.md)
- Task nhóm chọn: Hai environment độc lập có verifier và dataset riêng: tính biểu thức số học có ngoặc; xếp lịch 6 ca với ràng buộc người trực.

## Thành viên

Họ tên đầy đủ và MSSV của mọi thành viên. Nhóm một người chỉ điền dòng 1; nhóm hai người để trống dòng 3.

Vai do nhóm tự chia theo hai phần của lab:

- **Environment:** task, `reset` / action / `step`, chỗ model làm việc.
- **Verifier:** code trả PASS hoặc FAIL kèm lý do, và một ca đã thử lừa verifier (kết quả, và cách vá nếu lách được).
- **Dataset và README:** số lượt sinh, số giữ, vài mẫu bị loại kèm lý do, giới hạn còn thiếu.

| STT | Họ và tên | MSSV | Vai |
| --: | --------- | ---- | --- |
|   1 | Mai Tuấn Anh | 2A202603574 | Environment, verifier, sinh và lọc dataset số học; README và kiểm chứng số liệu phần số học. |
|   2 | Nguyễn Hữu Tiến | 2A202603598 | Environment, verifier, sinh và lọc dataset xếp lịch; README và kiểm chứng số liệu phần xếp lịch. |
|   3 |           |      |     |

## Cá nhân

Mỗi thành viên tự viết một mục bên dưới (chép mẫu, đổi tiêu đề thành họ tên không dấu và MSSV, ví dụ `## NguyenVanAn-20241234`).

## MaiTuanAnh-2A202603574

### Phần việc phụ trách

Phụ trách trọn luồng số học: phần 1 ở `work/a_arithmetic/generator.py`, `verifier.py`, `test_verifier.py`; phần 2 ở `runner.py`, `data/` và `README.md` cùng thư mục.

### Đóng góp cụ thể

Task sinh biểu thức số nguyên có ngoặc và các phép `+`, `-`, `*`; đáp án chuẩn được tính từ AST. Verifier chỉ PASS khi output có đúng một dòng cuối `FINAL_ANSWER: <integer>` và giá trị khớp đáp án. Đã thử đặt số đúng trong phần giải thích nhưng đáp án cuối sai: verifier trả FAIL (`wrong_value`); thử hai tag `FINAL_ANSWER:`: trả FAIL (`multiple_final_answer_tags`). Các ca này cho thấy verifier hiện tại không bị lách bằng số mồi hoặc nhiều đáp án; không cần vá thêm cho hai ca đó.

Gemini 2.5 Flash: 5 task medium × 3 lượt và 5 task hard × 3 lượt, giữ 30/30 output hợp lệ, không có output model bị loại. Batch Gemini 3.8 Flash: 20 task × 3 lượt gọi, chỉ 5 lượt API thành công và cả 5 PASS; 55 lượt còn lại là lỗi API 429/503, không phải câu trả lời sai của model. Đã bổ sung delay/retry trong runner; không tính lỗi API vào pass rate. Dùng Codex hỗ trợ chỉnh sửa mã, kiểm tra và viết báo cáo; kết quả chạy và số đếm được kiểm lại từ log.

### Bằng chứng

Code, test, dataset và báo cáo: [work/a_arithmetic/](work/a_arithmetic/README.md). Tính lại ba batch từ log thô:

```powershell
python work/a_arithmetic/test_verifier.py
python work/a_arithmetic/runner.py reverify --input work/a_arithmetic/data/gemini/attempts.jsonl
python work/a_arithmetic/runner.py reverify --input work/a_arithmetic/data/gemini_hard/attempts.jsonl
python work/a_arithmetic/runner.py reverify --input work/a_arithmetic/data/attempts.jsonl
```

Hai batch đầu mỗi batch 15 sinh, 15 giữ, 0 loại. Batch cuối có 60 lượt gọi: 5 output model giữ, 55 lỗi API bị verifier ghi FAIL trong file rejected; [README số học](work/a_arithmetic/README.md) giải thích riêng giới hạn này. Chưa quan sát được lời giải toán sai từ model ở 35 lượt API thành công.

## NguyenHuuTien-2A202603598

### Phần việc phụ trách

Phụ trách trọn luồng xếp lịch: phần 1 ở `work/b_schedule/schedule_lab.py` (generator, prompt, verifier) và `test_schedule_lab.py`; phần 2 ở `schedule_lab.py` (gọi model, lọc, audit), `data/` và `README.md` cùng thư mục. `work/run_models.py` hỗ trợ chạy chung hai bài.

### Đóng góp cụ thể

Task xếp 4 người vào 6 ca `D1`–`D6`. Generator tạo sẵn một lời giải để mỗi task có nghiệm. Verifier kiểm JSON object, đủ và chỉ đúng 6 ca, người hợp lệ, không xếp vào ca bận, tối đa 2 ca/người và không trực hai ca liên tiếp. Thử thêm lời dẫn trước JSON hợp lệ: verifier trả FAIL (`invalid_json`); thử lặp key `D1` để parser âm thầm ghi đè: verifier trả FAIL (`invalid_json`) nhờ kiểm key trùng. Hai cách thử không lách được verifier hiện tại.

Gemini 2.5 Flash: 5 task × 3 lượt = 15 output; giữ 3 PASS, loại 12 FAIL (8 `invalid_json`, 4 `unavailable_person`). Baseline offline riêng có 50 lượt, giữ 7 và loại 43; đó là policy ngẫu nhiên dùng kiểm pipeline, không phải kết quả LLM. Dùng Codex hỗ trợ viết mã, test và báo cáo; số liệu đã được audit lại từ output thô.

### Bằng chứng

Code, test, dataset và báo cáo: [work/b_schedule/](work/b_schedule/README.md). Tính lại số liệu Gemini và baseline:

```powershell
python -m unittest discover -s work/b_schedule -p "test_*.py" -v
python work/b_schedule/schedule_lab.py audit --out work/b_schedule/data/gemini
python work/b_schedule/schedule_lab.py audit
```

Audit Gemini phải trả `attempts: 15`, `pass: 3`, `fail: 12`, `accepted: 3`, `rejected: 12`; audit baseline trả 50, 7, 43 tương ứng. Giới hạn của bài xếp lịch và kích thước mẫu được ghi trong [README xếp lịch](work/b_schedule/README.md).

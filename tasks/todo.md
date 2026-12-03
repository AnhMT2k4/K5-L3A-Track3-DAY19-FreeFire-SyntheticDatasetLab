# Việc song song — nhóm 2 người

## Người A — `work/a_arithmetic/` (không phụ thuộc B)

- [ ] Tạo task số học có ngoặc, seed tái lập và đáp án chuẩn tính bằng code; có tập task độ khó vừa phải.
- [ ] Viết verifier chỉ chấp nhận định dạng đáp án đã công bố; thử đúng, sai, chuỗi chứa số đúng nhưng đáp án sai, và output không hợp lệ.
- [ ] Chạy model nhiều lượt trên nhiều task; lưu output thô, verdict, reason, cấu hình và seed. Không bịa lượt chạy.
- [ ] Xuất accepted/rejected JSONL và README riêng: lệnh chạy, số liệu tính lại được, thử lừa verifier, giới hạn.
- [ ] Tự chạy lại các lệnh kiểm tra và đối chiếu tổng số record.

## Người B — `work/b_schedule/` (không phụ thuộc A)

- [ ] Tạo instance xếp lịch nhỏ có lời giải tham chiếu; seed tái lập và ràng buộc được ghi trong prompt.
- [ ] Viết verifier parse JSON và kiểm đủ ca, người hợp lệ, không trùng ca, mọi ràng buộc; thử đúng, sai, thiếu ca, ca lặp và JSON không hợp lệ.
- [ ] Chạy model nhiều lượt trên nhiều instance; lưu output thô, verdict, reason, cấu hình và seed. Không bịa lượt chạy.
- [ ] Xuất accepted/rejected JSONL và README riêng: lệnh chạy, số liệu tính lại được, thử lừa verifier, giới hạn.
- [ ] Tự chạy lại các lệnh kiểm tra và đối chiếu tổng số record.

## Đóng gói (sau khi mỗi người tự hoàn tất)

- [ ] Thêm mục lục `work/README.md` trỏ đến hai bài và xác nhận mỗi bài chạy độc lập.
- [ ] Đối chiếu hai README với `RUBRIC.md`: verifier, tự thử lừa, số liệu, ý tưởng và giới hạn.

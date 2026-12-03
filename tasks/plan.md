# Kế hoạch nhóm 2 người — LAB 19

## Căn cứ

Repo hiện chỉ có đề bài, rubric và guide; chưa có mã lab hay dataset. Bài nộp cần code environment/verifier/generator, dataset đã lọc kèm mẫu bị loại, và README nêu số liệu, thử lừa verifier, giới hạn. Rubric ưu tiên khả năng chấm thật, thử phá verifier và số liệu tính lại được; không ưu tiên dataset lớn.

## Cách chia độc lập

Mỗi người sở hữu **một luồng đầu cuối riêng**, trong thư mục riêng. Cả hai bắt đầu ngay, tự chọn model/công cụ sẵn có và tự chạy thử. Không dùng chung module, schema, file output hay lượt gọi API. Nếu một người dừng, phần của người còn lại vẫn là một bài nộp hoàn chỉnh. Hai bài chỉ được gộp bằng phần tổng hợp sau khi đã hoàn tất; không cần tích hợp code.

| Người | Bài toán gợi ý | Thư mục sở hữu | Luồng đầu cuối |
|---|---|---|---|
| A | Tạo phép tính số học có ngoặc, yêu cầu model trả về **một số nguyên** | `work/a_arithmetic/` | sinh đề và đáp án độc lập → gọi model nhiều lượt → verifier parse đáp án và so với kết quả chuẩn → lọc dataset → báo cáo |
| B | Tạo bài xếp lịch nhỏ (người, ca, ràng buộc không trùng), yêu cầu model trả về lịch JSON | `work/b_schedule/` | sinh instance có lời giải → gọi model nhiều lượt → verifier kiểm JSON, đủ ca và mọi ràng buộc → lọc dataset → báo cáo |

Đây là đề tài mặc định để hai người bắt tay làm ngay. Nếu một đề tài quá khó hoặc tỉ lệ PASS luôn 0/100%, người sở hữu tự thu hẹp độ khó trong **thư mục của mình**, ghi rõ thay đổi; không phụ thuộc người kia.

## Hợp đồng đầu ra giống nhau, triển khai độc lập

Mỗi thư mục có `README.md`, mã chạy và hướng dẫn lệnh chạy, `data/accepted.jsonl`, `data/rejected.jsonl` (ít nhất vài mẫu có lý do), và log thô hoặc lệnh tái tạo số liệu. Mỗi record cần `task_id`, `seed`, `prompt`, `model`, `attempt`, `raw_output`, `verdict`, `reason`; thêm dữ liệu riêng của bài toán khi cần. Không ghi số liệu hoặc tuyên bố đã chạy nếu chưa chạy thật.

README riêng của mỗi người ghi số task, số lượt thử, PASS/FAIL, số mẫu giữ/loại, cách tính lại, cấu hình model, ít nhất hai cách thử lừa verifier và kết quả, giới hạn còn tồn tại. Có ví dụ đúng, sai và đầu vào không hợp lệ để người khác kiểm tra verifier. Dùng nguồn dữ liệu/model nào thì ghi nguồn và điều kiện sử dụng.

## Ranh giới chỉnh sửa

- A chỉ sửa `work/a_arithmetic/**`; B chỉ sửa `work/b_schedule/**`.
- Không sửa `guide/**`, `RUBRIC.md`, `README.md` gốc trong lúc làm song song. Nếu cần ghi chú chung, mỗi người ghi vào README của mình.
- Khi nộp, một người có thể thêm `work/README.md` làm mục lục trỏ tới hai kết quả. Việc này chỉ là đóng gói, không chặn hai luồng thực hiện.

## Mốc thời gian cho buổi 105 phút

| Thời gian tương đối | Cả A và B, làm song song |
|---|---|
| 0–20 phút | Chốt task, viết generator và verifier, chạy ví dụ chuẩn |
| 20–40 phút | Thử output sai và ít nhất hai kiểu lừa verifier; sửa lỗi chấm |
| 40–75 phút | Chạy model trên batch nhỏ, lưu mọi attempt và verdict; điều chỉnh độ khó theo số liệu thật |
| 75–95 phút | Lọc accepted/rejected, tính lại số liệu, viết README riêng |
| 95–105 phút | Mỗi người tự kiểm bài của mình; gộp bằng mục lục nếu cả hai đã xong |

## Kiểm tra trước khi nộp

Mỗi người tự chạy lại lệnh trong README của mình, kiểm tổng `attempts = PASS + FAIL`, số record accepted bằng PASS thực sự được giữ, và mỗi rejected có lý do. Một người bất kỳ có thể đọc record, chạy verifier lại và thu cùng verdict. Nếu chưa gọi được model, vẫn nộp phần chạy được và ghi rõ phần chưa chạy theo rubric; không giả lập output model rồi gọi đó là kết quả thực nghiệm.

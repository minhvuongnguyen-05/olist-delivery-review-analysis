# Giao hàng trễ và mức độ hài lòng của khách hàng (Olist)

Phân tích đơn hàng thương mại điện tử Brazil để trả lời: giao trễ liên quan thế nào đến điểm đánh giá, và trễ tập trung ở đâu?

## Phạm vi và quy tắc
- Kỳ phân tích: 01/2017 – 08/2018 (theo ngày đặt hàng).
- Doanh thu và giao hàng: chỉ dùng đơn `delivered`.
- Mỗi `order_id` giữ một review mới nhất.
- Khách hàng định danh bằng `customer_unique_id`.
- `order_items` và `order_payments` được gộp về mức đơn hàng trước khi ghép.
- Trễ: ngày khách nhận sau ngày giao dự kiến (tính theo ngày lịch).

## Kết quả chính
- 96.203 đơn đã giao có đủ ngày nhận, 6,79% giao trễ.
- Tỷ lệ 1–2 sao: 62,4% ở đơn trễ, 9,2% ở đơn đúng hạn.
- Điểm trung bình: 4,29 (đúng hạn), 3,29 (trễ 1–3 ngày), 2,10 (trễ 4–7 ngày).
- Tỷ lệ trễ cao vào 11/2017 (12,4%), 02/2018 (14,1%) và 03/2018 (19,0%).
- Trong các bang có từ 200 đơn, AL (21,5%) và MA (17,5%) trễ nhiều nhất.

![Số đơn theo tháng](outputs/figures/don_theo_thang.png)
![Trễ giao hàng và review](outputs/figures/tre_va_review.png)

## Chất lượng dữ liệu (trong kỳ, mọi trạng thái)
| Kiểm tra | Số lượng |
|---|---|
| Đơn có hơn 1 review | 545 |
| `review_id` bị lặp | 776 |
| Đơn không có sản phẩm | 739 |
| Đơn không có thanh toán | 0 |
| Giao cho vận chuyển trước khi duyệt | 1.359 |
| Khách nhận trước khi giao cho vận chuyển | 19 |

Đơn lỗi logic được đánh dấu, không xóa.

## Đề xuất
- Ưu tiên không để đơn trễ quá 3 ngày.
- Tăng năng lực giao hàng hoặc điều chỉnh ngày dự kiến vào mùa cao điểm và ở bang hay trễ.
- Chủ động thông báo khi đơn có nguy cơ trễ.

## Hạn chế
Đây là phân tích tương quan, chưa chứng minh giao trễ là nguyên nhân duy nhất của đánh giá thấp.

## Cách chạy
1. Tải dữ liệu theo hướng dẫn trong [data/README.md](data/README.md).
2. Cài thư viện: `pip install -r requirements.txt`
3. Chạy: `python src/analysis.py`

## Cấu trúc
```
├── data/             # CSV tải từ Kaggle
├── src/analysis.py   # toàn bộ phân tích
├── outputs/figures/  # biểu đồ
├── outputs/tables/   # bảng theo người bán, ngành hàng
└── requirements.txt
```

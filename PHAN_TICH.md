# Bài 5: Phân tích lỗi đếm số cách đi trong trò chơi Lì xì MoMo

## 1. Liệt kê các cách đi và xác định trường hợp cơ sở

| Số ô | Các cách đi | Số cách |
| --- | --- | ---: |
| 2 | 1-1; 2 | 2 |
| 3 | 1-1-1; 1-2; 2-1 | 3 |
| 4 | 1-1-1-1; 1-1-2; 1-2-1; 2-1-1; 2-2 | 5 |

- `route_count(0) = 1`: người chơi đã ở đích, có một cách là không di chuyển.
- `route_count(1) = 1`: chỉ có cách tiến 1 ô.
- `route_count(cells) = 0` khi `cells < 0`: không tồn tại cách đi hợp lệ.

Trong mã cũ, `if cells <= 1: return cells` trả về 0 khi `cells = 0`, đúng ra phải trả về 1. Khi số ô âm, hàm trả về chính số âm đó, trái với quy ước số cách đi phải bằng 0. Chỉ trường hợp `cells = 1` được xử lý đúng.

## 2. Ba câu hỏi kiểm tra đệ quy

1. **Trường hợp cơ sở trả đúng chưa?** Chưa. Hàm trả sai khi số ô bằng 0 hoặc âm.
2. **Cách ghép kết quả bài toán nhỏ có đúng không?** Có. Công thức `route_count(cells - 1) + route_count(cells - 2)` đúng vì lượt đầu chỉ có hai lựa chọn, tiến 1 ô hoặc 2 ô. Tuy nhiên, kết quả cuối sai do trường hợp cơ sở sai.
3. **Mỗi lần gọi có tiến về trường hợp cơ sở không?** Có. Khi `cells > 1`, mỗi lời gọi giảm số ô đi 1 hoặc 2, nên cuối cùng sẽ đạt 0 hoặc 1.

Ví dụ, `route_count(-3)` trong mã cũ trả về -3, trong khi kết quả đúng là 0.

## 3. Cây lời gọi của route_count(5) trong mã cũ

```text
route_count(5)
├── route_count(4)
│   ├── route_count(3)
│   │   ├── route_count(2)
│   │   │   ├── route_count(1)
│   │   │   └── route_count(0)
│   │   └── route_count(1)
│   └── route_count(2)
│       ├── route_count(1)
│       └── route_count(0)
└── route_count(3)
    ├── route_count(2)
    │   ├── route_count(1)
    │   └── route_count(0)
    └── route_count(1)
```

- `route_count(3)` xuất hiện 2 lần.
- `route_count(2)` xuất hiện 3 lần.
- Tổng cộng có 15 lời gọi, tính cả lời gọi ban đầu.

Các bài toán con chồng lấn bị tính lặp lại nhiều lần.

## 4. Đo số lời gọi của hàm cũ

Mã đo thực nghiệm (chạy riêng, không thay thế bản sửa trong `li_xi.py`):

```python
call_count = 0


def route_count(cells):
    global call_count
    call_count += 1

    if cells <= 1:
        return cells

    return route_count(cells - 1) + route_count(cells - 2)


for n in (10, 20, 25):
    call_count = 0
    result = route_count(n)
    print(n, result, call_count)
```

Kết quả đo thực tế:

| n | Kết quả của hàm cũ | Tổng số lời gọi |
| ---: | ---: | ---: |
| 10 | 55 | 177 |
| 20 | 6.765 | 21.891 |
| 25 | 75.025 | 242.785 |

Gọi T(n) là tổng số lời gọi, bao gồm lời gọi gốc. Ta có T(0) = T(1) = 1 và T(n) = 1 + T(n-1) + T(n-2). Theo công thức này, T(40) = 331.160.281 lời gọi (tính từ công thức, không chạy hàm cũ với n = 40).

Do tính đi tính lại các bài toán con, số lời gọi tăng theo hàm mũ. Độ phức tạp thời gian có cận trên O(2^n), chính xác hơn là Θ(φ^n), với φ xấp xỉ 1,618. Độ phức tạp không gian ngăn xếp đệ quy là O(n). Với hàng trăm triệu lời gọi ở bản đồ 40 ô, chương trình mất nhiều thời gian và chưa thể in kết quả, khiến người dùng tưởng màn hình bị treo.

## 5. Phương án cải thiện: ghi nhớ kết quả (memoization)

Sử dụng `@lru_cache(maxsize=None)` từ `functools` để lưu kết quả theo tham số `cells`. Khi một bài toán con đã được tính, hàm lấy lại kết quả trong cache thay vì tiếp tục đệ quy.

```python
from functools import lru_cache


@lru_cache(maxsize=None)
def route_count(cells):
    if cells < 0:
        return 0
    if cells == 0 or cells == 1:
        return 1
    return route_count(cells - 1) + route_count(cells - 2)
```

Khi gọi `route_count(80)` với cache ban đầu rỗng:

- Có 81 bài toán con khác nhau, từ 0 đến 80, nên thân hàm thực sự chạy 81 lần (81 cache misses).
- Trong đó có 2 trường hợp cơ sở và 79 phép cộng kết quả bài toán con.
- Có 78 lần lấy kết quả từ cache (cache hits).
- Kết quả: `37889062373143906`.
- Độ phức tạp thời gian: O(n), theo số bài toán con, giả sử phép cộng và truy cập cache có chi phí hằng số.
- Độ phức tạp không gian: O(n), do lưu kết quả và ngăn xếp đệ quy, trong một lần tính với cache rỗng (tính theo số phần tử).

Đã chạy kiểm tra thực tế: lần tính 80 ô với cache rỗng mất khoảng 0,000032 giây trong môi trường thử nghiệm, thấp hơn giới hạn 2 giây. Thời gian thực tế phụ thuộc máy chạy.

## 6. Ba bộ dữ liệu thử

| Trường hợp | Đầu vào | Kết quả mong đợi | Kết quả thực tế |
| --- | ---: | ---: | ---: |
| Đã ở đích | 0 | 1 | 1 |
| Bản đồ 4 ô | 4 | 5 | 5 |
| Số ô âm | -3 | 0 | 0 |

## 7. Kết quả chạy chương trình

```text
Bản đồ 1 ô: 1 cách đi
Bản đồ 2 ô: 2 cách đi
Bản đồ 5 ô: 8 cách đi
Bản đồ 10 ô: 89 cách đi
Bản đồ 0 ô (đã ở đích): 1 cách đi
Bản đồ 40 ô: 165580141 cách đi
Bản đồ 80 ô: 37889062373143906 cách đi
```

Đã đối chiếu kết quả console, kiểm tra các giá trị cơ sở, các bản đồ nhỏ và lớn, số ô âm và thời gian xử lý. Tệp `kiem_tra.py` gốc không được cung cấp nên chưa thể xác nhận kết quả bốn mục của bộ kiểm tra gốc. Khối `if __name__ == "__main__":` được bổ sung để khi tệp kiểm tra import hàm, chương trình không tự in kịch bản chạy thử.

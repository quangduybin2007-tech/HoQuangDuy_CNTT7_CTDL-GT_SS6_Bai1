# Phân tích và thiết kế: hàng chờ đơn ở bếp trung tâm

## 1. Input / Output

| Thao tác | Đầu vào | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `KitchenQueue(capacity)` | `capacity`: int dương | Đối tượng hàng đợi rỗng, mảng có đúng `capacity` ô | 0, số âm, số thực, chuỗi hoặc bool: `ValueError("Sức chứa phải là số nguyên dương")` |
| `enqueue(code)` | Mã đơn (thường là str; cũng hỗ trợ int như trong bài test) | `True`, ghi đơn vào cuối hàng | Đầy: `False`, không đổi trạng thái. Có ô trống ở đầu: quay vòng để ghi vào ô đó. Sức chứa 1 vẫn hoạt động |
| `dequeue()` | Không có tham số ngoài `self` | Mã đơn đầu hàng; ô vừa lấy được gán `None` | Rỗng: `None`. Khi lấy hết, mọi ô đều là `None` |
| `peek()`, `size()`, `is_full()`, `to_list()` | Không có tham số ngoài `self` | Lần lượt: mã đầu hàng, số đơn (int), trạng thái đầy (bool), list các mã theo FIFO | Rỗng: `None`, `0`, `False`, `[]`. Đầy: `size()` bằng capacity, `is_full()` là `True`. Sau khi quay vòng, `to_list()` vẫn đúng thứ tự |

Bẫy 5: `_data` luôn giữ nguyên đối tượng và độ dài; chỉ gán vào các ô đã cấp phát. Các thao tác thêm và lấy không dịch phần tử. `to_list()` tạo bản sao kết quả, không mở rộng `_data`.

## 2. Thông tin cần lưu thêm; vùng lưu trữ qua từng bước của bẫy 2

- `_capacity`: sức chứa cố định.
- `_front`: chỉ số vật lý của đơn đầu hàng, khởi tạo bằng 0.
- `_size`: số đơn đang chờ, khởi tạo bằng 0, dùng để phân biệt đầy và rỗng.
- `_data`: mảng cố định được cấp phát khi khởi tạo. Không cần lưu riêng chỉ số cuối vì có thể tính trực tiếp từ `_front` và `_size`.

Ví dụ sức chứa 3, thêm A, B, C; lấy hai đơn rồi thêm D, E. Ký hiệu `None` là ô trống.

| Bước | _data | Đầu hàng | Số đơn |
|---|---|---|---:|
| Khởi tạo | `[None, None, None]` | 0 (rỗng) | 0 |
| Thêm A | `[A, None, None]` | 0 | 1 |
| Thêm B | `[A, B, None]` | 0 | 2 |
| Thêm C | `[A, B, C]` | 0 | 3 |
| Lấy A | `[None, B, C]` | 1 | 2 |
| Lấy B | `[None, None, C]` | 2 | 1 |
| Thêm D | `[D, None, C]` | 2 | 2 |
| Thêm E | `[D, E, C]` | 2 | 3 |
| Lấy C | `[D, E, None]` | 0 | 2 |
| Lấy D | `[None, E, None]` | 1 | 1 |
| Lấy E | `[None, None, None]` | 2 (rỗng) | 0 |

Minh họa lúc thêm E:

```text
Chỉ số vật lý:      0       1       2
                 +-------+-------+-------+
_data:           |   D   |   E   |   C   |
                 +-------+-------+-------+
                                     ^ front = 2
Thứ tự FIFO: C (2) -> D (0) -> E (1)
```

Mã giả:

```text
enqueue(code):
    nếu size == capacity: trả False
    rear = (front + size) mod capacity
    data[rear] = code
    size = size + 1
    trả True

dequeue():
    nếu size == 0: trả None
    code = data[front]
    data[front] = None
    front = (front + 1) mod capacity
    size = size - 1
    trả code
```

## 3. Công thức ô ghi và ô đầu hàng

- Ô ghi đơn mới: `rear = (_front + _size) % _capacity`, chỉ thực hiện khi chưa đầy.
- Ô đầu hàng sau khi lấy: `_front = (_front + 1) % _capacity`, chỉ thực hiện khi chưa rỗng.
- Ô vật lý của đơn thứ `i` (tính từ 0 trong thứ tự FIFO): `(_front + i) % _capacity`.

Phép chia lấy dư giữ chỉ số trong khoảng từ 0 đến `capacity - 1`. Ví dụ capacity = 3, front = 2, size = 1: ô ghi D là `(2 + 1) % 3 = 0`; sau đó ô ghi E là `(2 + 2) % 3 = 1`. Khi lấy C ở ô 2, đầu hàng mới là `(2 + 1) % 3 = 0`. Không cần dịch các ô khác.

## 4. So với list và pop(0)

Với list đang có m đơn, `pop(0)` phải dịch m - 1 tham chiếu còn lại. Nếu hàng luôn có đủ 50 đơn trước mỗi lần lấy, 200.000 lần lấy phải dịch `200000 * 49 = 9.800.000` tham chiếu. Đây là trường hợp xấu nhất, giả định hàng được bổ sung để luôn đầy. Nếu chỉ lấy hết từng lô 50 đơn rồi nạp lại, tổng là `4000 * (49 + 48 + ... + 0) = 4.900.000` tham chiếu.

Trong đúng kịch bản chạy thử, mỗi lần lấy diễn ra khi có 41 đơn, tổng số lượt lấy là 199.960; nếu dùng list và `pop(0)` sẽ phải dịch `199960 * 40 = 7.998.400` tham chiếu. Hàng đợi vòng không dịch bất kỳ tham chiếu nào giữa các ô.

Nếu sau này được phép mở rộng khi đầy, cấp mảng mới lớn hơn (ví dụ gấp đôi). Chép từng đơn theo thứ tự FIFO: `new_data[i] = old_data[(front + i) % old_capacity]` với `i` từ 0 tới `size - 1`. Sau khi chép, đặt `_front = 0`, cập nhật `_capacity`, giữ nguyên `_size`. Ví dụ `[D, E, C]`, front = 2, size = 3 sẽ thành `[C, D, E, None, None, None]`. Lần mở rộng tốn O(size) thời gian và vùng mới O(capacity mới); nếu tăng gấp đôi, enqueue có thời gian O(1) trung bình phân bổ. Đây chỉ là phương án mở rộng tương lai, không áp dụng trong code hiện tại.

## 5. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| capacity lần lượt là 0, -3, 2.5, `"3"`, True | ValueError đúng thông báo | ValueError đúng thông báo |
| capacity 2, thêm A, B, C | `[True, True, False]`, hàng `[A, B]`, đầy | `[True, True, False]`, hàng `[A, B]`, đầy |
| Lấy 3 lần từ hàng `[A, B]` | `[A, B, None]`, peek = None, size = 0 | `[A, B, None]`, peek = None, size = 0 |
| capacity 3, thêm A, B, C; lấy A, B; thêm D, E | `_data = [D, E, C]`, FIFO `[C, D, E]` | `_data = [D, E, C]`, FIFO `[C, D, E]` |
| capacity 1, thêm i, thêm 99 rồi lấy, i = 0..4 | Lặp lại True, False, i; ô trống sau khi lấy | True, False, i ở cả 5 lần; ô trống sau khi lấy |
| Lấy hết hàng `[C, D, E]` ở ví dụ quay vòng | `[C, D, E]`, `_data = [None, None, None]` | `[C, D, E]`, `_data = [None, None, None]` |
| capacity 5, thêm A, B, C; lấy hai lần | A, B; size = 1; peek = C | A, B; size = 1; peek = C |
| capacity 50, thêm 200.000 mã số, lấy khi size > 40 | Còn 40 mã, từ 199960 đến 199999, dưới 1 giây, mảng vẫn có 50 ô | Đúng 40 mã, đúng thứ tự, cùng đối tượng mảng, 50 ô; 0,056–0,059 giây |

Kết quả trên được kiểm thử độc lập bằng Python 3.13.5. Phép đo dùng `timeit.repeat`, 5 lần, mỗi lần chạy toàn bộ kịch bản 200.000 đơn; các thời gian (giây) làm tròn đến 6 chữ số: 0,058222; 0,058789; 0,057707; 0,056034; 0,057356. Kịch bản chạy `python hang_cho_vong.py` cũng khớp đề. Ngoài ra, 20.000 thao tác ngẫu nhiên ở bốn mức sức chứa đã được đối chiếu với hàng đợi tham chiếu. Kiểm tra mã bằng AST không phát hiện thao tác thay đổi kích thước bị cấm. Chưa chạy trực tiếp file pytest gốc do không tải được tệp trong môi trường thực thi; cần giữ file test của giảng viên và chạy `pytest -q` trên máy cá nhân.

## 6. Độ phức tạp

Gọi C là capacity và m là số đơn hiện tại (0 <= m <= C).

| Thao tác | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `enqueue(code)` | O(1) | O(1) |
| `dequeue()` | O(1) | O(1) |
| `peek()` | O(1) | O(1) |
| `size()` | O(1) | O(1) |
| `is_full()` | O(1) | O(1) |
| `to_list()` | O(m), xấu nhất O(C) | O(m) tính cả list kết quả, O(1) nếu không tính đầu ra |

Khởi tạo: O(C) thời gian và O(C) bộ nhớ cho vùng lưu trữ. Sau khởi tạo, hàng đợi chỉ lưu thêm số lượng hằng số thuộc tính O(1); không cấp thêm ô cho `_data` khi thêm hoặc lấy đơn. Tổng vùng lưu trữ của hàng là O(C). `to_list()` là thao tác xuất bản sao theo yêu cầu nghiệp vụ, không thay đổi vùng lưu trữ cố định.

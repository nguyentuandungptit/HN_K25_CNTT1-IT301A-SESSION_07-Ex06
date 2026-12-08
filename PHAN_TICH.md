# Phân tích và thiết kế: giá cổ phiếu SSI

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Thêm giá phiên mới** | Chọn `'1'` (`str`); giá đóng cửa `text` (`str` số nguyên trong `1.000..10.000.000`, cho phép khoảng trắng ở hai đầu) | Thêm giá vào cuối danh sách `prices` và in `Đã thêm phiên <số_phiên>.` (vd `Đã thêm phiên 11.`). | **Bẫy 5 (nhập sai: `500`, `10000001`, `1.5`, `abc`, `""`, `-5000`)**: `Lỗi: Giá phải là số nguyên từ 1.000 đến 10.000.000` (không thêm vào list, chương trình tiếp tục). |
| **2. Xem k phiên gần nhất** | Chọn `'2'` (`str`); số phiên `k` (`str` chuyển sang `int > 0`) | Dòng 1: `<giá_1>, <giá_2>, ...` (định dạng `money`); Dòng 2: `Trung bình <m> phiên: <giá_tb>` (làm tròn xuống, `m = min(k, len(prices))`). | - **Bẫy 3 (`k > len(prices)` hoặc rỗng)**: `k > len(prices)` lấy toàn bộ các phiên hiện có (vd `k = 20` với 11 phiên in `Trung bình 11 phiên: 99.790đ`); nếu `prices` rỗng in `Chưa có dữ liệu phiên nào.`.<br>- **Bẫy 5 (`k <= 0` hoặc không phải số nguyên dương, vd `'0'`, `'-1'`, `'abc'`)**: `Lỗi: Số phiên phải là số nguyên dương`. |
| **3. Thời điểm mua bán tốt nhất trong quá khứ** | Chọn `'3'` (`str`) | `Mua phiên <a>, bán phiên <b>: lãi <tiền> mỗi cổ phiếu.` (vd `Mua phiên 4, bán phiên 10: lãi 8.100đ mỗi cổ phiếu.`). | - **Bẫy 1 (giá giảm dần)**: `Không có cách mua bán nào có lãi.` (không bán trước mua).<br>- **Bẫy 2 (cùng lãi `[5000, 3000, 3000, 6000, 6000]`)**: chọn bán sớm nhất rồi mua sớm nhất -> `Mua phiên 2, bán phiên 4: lãi 3.000đ mỗi cổ phiếu.`.<br>- **Bẫy 3 (rỗng hoặc 1 phiên)**: `Không có cách mua bán nào có lãi.`.<br>- **Bẫy 4 (500.000 phiên)**: xử lý 1 lượt duyệt dưới 1 giây (~39 ms). |
| **4. Đo hiệu năng** | Chọn `'4'` (`str`) | Bảng `n \| best_trade (ms) \| getsizeof list giá (byte)` cho `n = 50.000, 100.000, 200.000`, kèm hệ số tăng thời gian `(x...)` so với mốc trước. | Xếp dữ liệu giả lập `make_big_prices(n)` trước khi đo `timeit` để chỉ đo đúng thời gian hàm `best_trade`. |
| **5. Thoát** | Chọn `'5'` (`str`) | `Lưu ý: số liệu chỉ để học, không phải khuyến nghị đầu tư. Tạm biệt!` và kết thúc vòng lặp. | — |
| **Menu chính sai** | Chuỗi khác `'1'..'5'` (vd `'x'`, `''`) | — | **Bẫy 5**: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` và quay lại menu. |

## 2. Luồng chương trình

1. Khởi tạo danh sách giá mẫu `prices = make_prices()` (10 phiên ban đầu của mã FPT).
2. Lặp vô hạn (`while True`):
   - Gọi `show_menu()` in menu 5 chức năng.
   - Đọc `choice = input("Chọn chức năng (1-5): ").strip()`.
   - Nếu `choice == "1"`: đọc chuỗi giá, gọi `add_price(prices, text)` trong `try ... except ValueError`. Hợp lệ thì in `Đã thêm phiên <len>.`; sai thì in `Lỗi: <thông báo>`.
   - Nếu `choice == "2"`: đọc chuỗi số phiên, kiểm tra số nguyên dương (`parse_positive_int`). Sai thì in `Lỗi: Số phiên phải là số nguyên dương` và quay lại vòng lặp. Hợp lệ thì gọi `recent_average(prices, k)` và in dãy giá gần nhất cùng trung bình làm tròn xuống.
   - Nếu `choice == "3"`: gọi `best_trade(prices)`. Nếu `None` thì in `Không có cách mua bán nào có lãi.`; ngược lại in `Mua phiên <a>, bán phiên <b>: lãi <tiền> mỗi cổ phiếu.`.
   - Nếu `choice == "4"`: gọi `benchmark((50000, 100000, 200000))` và in bảng `n`, `best_trade (ms)` (kèm tỷ lệ tăng từ dòng thứ 2), `getsizeof list giá (byte)`.
   - Nếu `choice == "5"`: in câu tạm biệt kèm lưu ý học tập và `break`.
   - Ngược lại: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`.

Mã giả hàm `best_trade(prices)`:

```text
hàm best_trade(prices):
    nếu len(prices) < 2:
        trả về None
    min_price = prices[0]
    min_session = 1
    max_profit = 0
    best_buy = 0
    best_sell = 0

    với idx từ 1 đến len(prices) - 1:
        current_price = prices[idx]
        current_session = idx + 1
        profit = current_price - min_price

        nếu profit > max_profit:          # chỉ cập nhật khi lãi lớn hơn hẳn -> ưu tiên bán sớm
            max_profit = profit
            best_buy = min_session
            best_sell = current_session

        nếu current_price < min_price:    # chỉ cập nhật khi giá nhỏ hơn hẳn -> ưu tiên mua sớm
            min_price = current_price
            min_session = current_session

    nếu max_profit <= 0:
        trả về None
    trả về (best_buy, best_sell, max_profit)
```

## 3. Thử mọi cặp và một lượt duyệt

| Cách | Số phép so sánh | Big-O | Ước tính 500.000 phiên |
|---|---|---|---|
| Thử mọi cặp | Xét `n(n - 1) / 2` cặp `(b, s)` với `b < s`, mỗi cặp kiểm tra `p > 0` và `p > best` (tổng ~`n²` phép so sánh) | Thời gian `O(n²)`, bộ nhớ phụ `O(1)` | Khoảng `1,25 × 10¹¹` (125 tỷ) cặp; với Python (~10⁷ phép lặp/giây) mất khoảng **~12.500 giây (> 3 giờ)**, không thể chạy xong trong phiên CLI. |
| Một lượt | Duyệt `n - 1` phiên, mỗi phiên tối đa 2 phép so sánh (`profit > max_profit`, `current_price < min_price`), tổng `2(n - 1)` phép so sánh | Thời gian `O(n)`, bộ nhớ phụ `O(1)` | Khoảng `1.000.000` phép so sánh; đo thực tế trên máy mất **~39.23 ms (~0.04 giây)**, đạt yêu cầu `< 1 giây`. |

Chạy tay trên 10 phiên mẫu (`[97500, 98200, 96800, 95400, 99100, 101300, 100200, 102800, 101900, 103500]`):

| Phiên | Giá | Phiên thấp nhất đến đây | Lãi tốt nhất |
|---|---|---|---|
| 1 | 97.500đ | Phiên 1 (97.500đ) | Chưa có (chưa có phiên sau để bán) |
| 2 | 98.200đ | Phiên 1 (97.500đ) | 700đ (mua phiên 1, bán phiên 2) |
| 3 | 96.800đ | Phiên 3 (96.800đ) | 700đ (mua phiên 1, bán phiên 2) |
| 4 | 95.400đ | Phiên 4 (95.400đ) | 700đ (mua phiên 1, bán phiên 2) |
| 5 | 99.100đ | Phiên 4 (95.400đ) | 3.700đ (mua phiên 4, bán phiên 5) |
| 6 | 101.300đ | Phiên 4 (95.400đ) | 5.900đ (mua phiên 4, bán phiên 6) |
| 7 | 100.200đ | Phiên 4 (95.400đ) | 5.900đ (mua phiên 4, bán phiên 6) |
| 8 | 102.800đ | Phiên 4 (95.400đ) | 7.400đ (mua phiên 4, bán phiên 8) |
| 9 | 101.900đ | Phiên 4 (95.400đ) | 7.400đ (mua phiên 4, bán phiên 8) |
| 10 | 103.500đ | Phiên 4 (95.400đ) | 8.100đ (mua phiên 4, bán phiên 10) |

## 4. Số đo trên máy của bạn

Phiên bản Python, máy đo: Python `3.14.10`, Linux `x86_64` (`AMD Ryzen 5 7520U with Radeon Graphics`).

| n | best_trade (ms) | getsizeof (byte) |
|---|---|---|
| 50.000 | 4.23 | 444.376 |
| 100.000 | 8.04 (x1.9) | 800.984 |
| 200.000 | 14.96 (x1.9) | 1.624.056 |

- **Mức tăng khi `n` gấp đôi:**
  - Thời gian `best_trade`: từ `50.000` lên `100.000` tăng `8.04 / 4.23 ≈ 1.90` lần; từ `100.000` lên `200.000` tăng `14.96 / 8.04 ≈ 1.86` lần (đều xấp xỉ **×2 lần**, phù hợp với độ phức tạp tuyến tính `O(n)`).
  - `sys.getsizeof(prices)`: từ `50.000` lên `100.000` tăng `800.984 / 444.376 ≈ 1.80` lần; từ `100.000` lên `200.000` tăng `1.624.056 / 800.984 ≈ 2.03` lần (xấp xỉ **×2 lần**; lệch nhẹ do cơ chế cấp phát dư theo bậc của `list` trong CPython).
- **`sys.getsizeof` của list giá có tính bộ nhớ của các số bên trong không?**
  - **Không.** `sys.getsizeof(prices)` chỉ đo kích thước phần header của đối tượng `list` và mảng các con trỏ tham chiếu tới phần tử (8 byte mỗi con trỏ trên 64-bit, nên `200.000 × 8 ≈ 1.600.000` byte gần bằng `1.624.056` byte), **không** cộng thêm dung lượng của từng đối tượng `int` riêng lẻ bên trong (~28 byte mỗi số nguyên).

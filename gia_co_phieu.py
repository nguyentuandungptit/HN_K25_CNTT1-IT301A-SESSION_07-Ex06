"""Nghiệp vụ theo dõi giá đóng cửa một mã cổ phiếu trên ứng dụng SSI iBoard (dùng để học phân tích dữ liệu, không phải khuyến nghị đầu tư).

Giá đóng cửa các phiên lưu trong list số nguyên (đồng), phiên cũ trước, phiên mới sau; phiên đánh số từ 1.
"""
import sys
import timeit

SAMPLE = [97500, 98200, 96800, 95400, 99100, 101300, 100200, 102800, 101900, 103500]


def make_prices():
    """Có sẵn. Trả về bản sao giá 10 phiên mẫu của mã FPT."""
    return SAMPLE[:]


def make_big_prices(n):
    """Có sẵn. Giá giả lập n phiên."""
    return [50000 + (k * 7919) % 30000 for k in range(n)]


def money(amount):
    """Có sẵn. 103500 -> "103.500đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def add_price(prices, text):
    """Thêm giá phiên mới vào cuối, trả về số phiên. Giá phải là số nguyên từ 1.000 đến 10.000.000, sai báo
    ValueError("Giá phải là số nguyên từ 1.000 đến 10.000.000")."""
    error_message = "Giá phải là số nguyên từ 1.000 đến 10.000.000"
    cleaned = text.strip() if isinstance(text, str) else ""
    # Chỉ nhận chuỗi chữ số ASCII để loại bỏ số âm, số thực, dấu gạch dưới hay chữ cái
    if not (cleaned.isascii() and cleaned.isdigit()):
        raise ValueError(error_message)
    price = int(cleaned)
    if not 1000 <= price <= 10_000_000:
        raise ValueError(error_message)
    prices.append(price)
    return len(prices)


def recent_average(prices, k):
    """(list k giá gần nhất theo thứ tự phiên, giá trung bình làm tròn xuống); k lớn hơn số phiên thì lấy tất cả; rỗng trả ([], None)."""
    if not prices or k <= 0:
        return ([], None)
    recent_prices = prices[-k:]
    average_price = sum(recent_prices) // len(recent_prices)
    return (recent_prices, average_price)


def best_trade(prices):
    """Mua một lần rồi bán ở một phiên SAU đó: bộ (phiên mua, phiên bán, lãi) với lãi lớn nhất (phiên đánh số từ 1).
    Nhiều cách cùng lãi thì chọn phiên bán sớm nhất, rồi phiên mua sớm nhất. Không có cách nào lãi (> 0) trả None.
    Một lượt duyệt, bộ nhớ phụ O(1)."""
    if len(prices) < 2:
        return None

    min_price = prices[0]
    min_session = 1
    max_profit = 0
    best_buy = 0
    best_sell = 0

    # Duyệt một lượt từ phiên 2: bán tại phiên hiện tại với giá mua thấp nhất trước đó
    for idx in range(1, len(prices)):
        current_price = prices[idx]
        current_session = idx + 1
        profit = current_price - min_price

        # Dùng '>' để giữ phiên bán sớm nhất (và phiên mua sớm nhất) khi cùng mức lãi
        if profit > max_profit:
            max_profit = profit
            best_buy = min_session
            best_sell = current_session

        # Dùng '<' để giữ lại phiên mua sớm nhất nếu xuất hiện giá bằng nhau
        if current_price < min_price:
            min_price = current_price
            min_session = current_session

    if max_profit <= 0:
        return None
    return (best_buy, best_sell, max_profit)


def benchmark(sizes, number=5):
    """Với từng n trong sizes, trên make_big_prices(n): đo bằng timeit một lần best_trade (ms) và lấy sys.getsizeof của list giá.
    Trả về list bộ (n, ms, byte)."""
    results = []
    for n in sizes:
        prices = make_big_prices(n)
        total_seconds = timeit.timeit(lambda: best_trade(prices), number=number)
        avg_ms = (total_seconds / number) * 1000
        size_bytes = sys.getsizeof(prices)
        results.append((n, avg_ms, size_bytes))
    return results

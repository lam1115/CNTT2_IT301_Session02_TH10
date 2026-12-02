"""Nghiên cứu mở rộng về Timsort (hàm sorted của Python) trên 200.000 phần tử và tính ổn định."""

import random
import timeit


def measure_sorted(data, number=3):
    """Đo thời gian trung bình (ms) của sorted(data) qua number lần chạy."""
    elapsed = timeit.timeit(lambda: sorted(data), number=number)
    return (elapsed / number) * 1000


if __name__ == "__main__":
    n = 200000
    rng = random.Random(42)

    random_data = [rng.randint(0, n) for _ in range(n)]
    sorted_data = list(range(n))
    reversed_data = list(range(n, 0, -1))

    nearly_sorted = list(range(n))
    # Đảo 1% số vị trí (khoảng 2.000 phần tử -> 1.000 cặp hoán đổi)
    swaps = n // 200
    for _ in range(swaps):
        i = rng.randrange(n)
        j = rng.randrange(n)
        nearly_sorted[i], nearly_sorted[j] = nearly_sorted[j], nearly_sorted[i]

    print(f"Đo sorted() trên {n} số (ms):")
    print(f"- Ngẫu nhiên:       {measure_sorted(random_data):.2f} ms")
    print(f"- Đã xếp:           {measure_sorted(sorted_data):.2f} ms")
    print(f"- Xếp ngược:        {measure_sorted(reversed_data):.2f} ms")
    print(f"- Đã xếp, đảo 1%:   {measure_sorted(nearly_sorted):.2f} ms")

    # Minh họa tính ổn định với các người chơi bằng điểm
    sample = [
        ["An", 2000],
        ["Bình", 2350],
        ["Chi", 2000],
        ["Dũng", 2350],
        ["Hà", 2000],
    ]
    ranked = sorted(sample, key=lambda p: p[1], reverse=True)
    print("\nMinh họa tính ổn định (giữ thứ tự đăng ký khi bằng điểm):")
    print("Trước sắp xếp:", sample)
    print("Sau sắp xếp:  ", ranked)

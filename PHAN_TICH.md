# Phân tích và thiết kế: bảng xếp hạng Liên Quân

## 1. Input / Output

| Chức năng                  | Dữ liệu nhập (kiểu)                                                                                 | Kết quả in ra khi hợp lệ                                                                                    | Thông báo trong các bẫy                                                                                                                                                                                                                                  |
| -------------------------- | --------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1 (Xem top k)              | Lựa chọn `"1"` và số lượng `raw_k: str`                                                             | In tối đa `k` dòng dạng `<hạng>. <tên> - <điểm> điểm` (điểm cao trước; bằng điểm giữ thứ tự đăng ký trước). | **Bẫy 1**: `ShadowFox` trước `KiraVN` (cùng 2350 điểm).<br>**Bẫy 2**: `k > len(players)` in toàn bộ bảng; danh sách rỗng không in dòng nào.<br>**Bẫy 5** (`k <= 0`, số thực, chữ): in `Lỗi: Số người phải là số nguyên dương`.                           |
| 2 (Cập nhật điểm sau trận) | Tên `name: str` (không phân biệt hoa/thường) và `delta_text: str` (`-100..100`, có thể kèm `+`/`-`) | Cộng/trừ điểm, cập nhật hạng mới và in `<tên> có <điểm> điểm, hạng <h>/<n>.`.                               | **Bẫy 4**: Nếu điểm sau trừ `< 0` thì gán về `0`.<br>**Bẫy 5** (bảng giữ nguyên):<br>- Không tìm thấy tên -> `Lỗi: Không có người chơi <tên>`<br>- Điểm trận sai định dạng hoặc ngoài `-100..100` -> `Lỗi: Điểm trận phải là số nguyên từ -100 đến 100`. |
| 3 (Tra cứu hạng)           | Tên `name: str`                                                                                     | In `Hạng của <tên>: <h>/<n> (<điểm> điểm).`.                                                                | **Bẫy 3**: `rank_fast` không sắp xếp, chạy 1 lượt sau khi biết điểm.<br>**Bẫy 5**: Tên không tồn tại in `Không có người chơi <tên>`.                                                                                                                     |
| 4 (Đo so sánh)             | Không cần nhập thêm (`SIZES = (500, 1000, 2000)`)                                                   | In bảng `n \| bản cũ (ms) \| bản mới (ms)` kèm tỉ lệ tăng `(x...)` so với mức `n` trước.                    | Không làm thay đổi danh sách người chơi đang dùng.                                                                                                                                                                                                       |
| Menu chính & Thoát         | Lựa chọn menu `choice: str`                                                                         | `"1"`..`"4"` chạy chức năng rồi quay lại menu; `"5"` in `Đã khóa bảng xếp hạng. GG!` và thoát.              | **Bẫy 5**: Chọn sai (`"0"`, `"9"`, chữ, rỗng...) in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` và lặp lại menu.                                                                                                                               |

### Luồng chương trình (`main`)

```plaintext
BẮT ĐẦU main():
    players <- make_players()   // Bản sao 6 người chơi mẫu

    LẶP VÔ HẠN:
        Hiển thị menu chính (1..5)
        Đọc choice (xóa khoảng trắng hai đầu)

        NẾU choice == "1": Đọc raw_k -> kiểm tra nguyên dương -> gọi top_fast(players, k) và in từng dòng.
        NGƯỢC LẠI NẾU choice == "2": Đọc name, delta_text -> thử apply_match rồi rank_fast -> in kết quả hoặc "Lỗi: ...".
        NGƯỢC LẠI NẾU choice == "3": Đọc name -> gọi find_player -> có thì gọi rank_fast và in hạng, không thì báo không có người chơi.
        NGƯỢC LẠI NẾU choice == "4": Gọi benchmark((500, 1000, 2000)) -> in bảng ms và tỉ lệ tăng.
        NGƯỢC LẠI NẾU choice == "5": In "Đã khóa bảng xếp hạng. GG!" -> THOÁT VÒNG LẶP.
        NGƯỢC LẠI: In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
KẾT THÚC
```

## 2. Phân tích bản cũ

| Hàm         | Việc làm                                                                                                                         | Số bước theo n                                                      | Big-O                                        |
| ----------- | -------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------- | -------------------------------------------- |
| `top_slow`  | Tạo bản sao `pool = players[:]`; lặp `k` lần (tối đa `n` lần), mỗi lần quét tìm người điểm cao nhất trong `pool` rồi `pop(best)` | `n + (n - 1) + ... + (n - k + 1)` _(với `k = n` là `n(n + 1) / 2`)_ | `O(n * k)` _(xấu nhất `O(n^2)` khi `k = n`)_ |
| `rank_slow` | Gọi `top_slow(players, len(players))` dựng toàn bộ bảng xếp hạng rồi mới duyệt tìm `name`                                        | `n(n + 1) / 2 + n`                                                  | `O(n^2)`                                     |

**Vì sao tra hạng một người lại tốn như dựng cả bảng?**
Vì `rank_slow` không tính trực tiếp số người đứng trên `name`, mà gọi `top_slow(players, len(players))` để sắp xếp lại **toàn bộ `n` người chơi** bằng thuật toán chọn (`Selection Sort` `O(n^2)`) rồi mới dò vị trí của `name`. Chỉ để trả về 1 con số hạng, hàm đã phải thực hiện `~n^2 / 2` phép so sánh và cấp phát cả mảng `ranked` dài `n`.

## 3. Thiết kế bản mới; bằng điểm

- **`top_fast(players, k)`:** Dùng hàm `sorted(players, key=lambda p: p[1], reverse=True)[:k]`.
  - `sorted` tạo danh sách mới nên không làm thay đổi `players` gốc.
  - **Vì sao bằng điểm vẫn đúng thứ tự:** Python dùng thuật toán **Timsort có tính ổn định (stable)**, kể cả khi truyền `reverse=True`. Khi hai người chơi có cùng điểm `p[1]`, Timsort vẫn giữ nguyên thứ tự tương đối của họ trong danh sách đăng ký ban đầu (`ShadowFox` trước `KiraVN`, `Bông` trước `Zed99`).
- **`rank_fast(players, name)`:** Không sắp xếp và không gọi `top_fast`.
  1. Duyệt tìm người chơi có tên khớp `name` (không phân biệt hoa/thường), ghi lại cả chỉ số đăng ký `target_index` và điểm `target_score` (nếu không thấy trả về `None`).
  2. Duyệt đúng **1 lượt** qua `players` đếm số người xếp trên `ahead`: người chơi ở vị trí `i` đứng trên người cần tìm khi và chỉ khi `players[i][1] > target_score` **hoặc** (`players[i][1] == target_score` và `i < target_index`).
  3. Trả về `ahead + 1`.

## 4. Big-O và số đo

- **So sánh Big-O:**
  - `top_slow`: `O(n * k)` (xấu nhất `O(n^2)`), bộ nhớ phụ `O(n)` -> `top_fast`: **`O(n log n)`**, bộ nhớ phụ `O(n)` (200.000 người chơi chạy trong vài chục mili-giây).
  - `rank_slow`: `O(n^2)`, bộ nhớ phụ `O(n)` -> `rank_fast`: **`O(n)`**, bộ nhớ phụ **`O(1)`**.

Phiên bản Python, máy đo: **Python `3.14.5`**, hệ điều hành **Windows 11 (`10.0.26300`)**, CPU **`Intel64 Family 6 Model 186 Stepping 2`**.

| n     | Bản cũ `rank_slow` (ms) | Bản mới `rank_fast` (ms) |
| ----- | ----------------------- | ------------------------ |
| 500   | `4.12`                  | `0.05`                   |
| 1.000 | `17.02 (x4.1)`          | `0.08 (x1.8)`            |
| 2.000 | `67.40 (x4.0)`          | `0.16 (x1.9)`            |

**Nhận xét:** Khi `n` tăng gấp đôi, `rank_slow` tăng thời gian gấp **~4 lần** (`O(n^2)`), còn `rank_fast` chỉ tăng dưới **2 lần** (`O(n)`), ở `n = 2.000` nhanh hơn bản cũ **~421 lần**.

## Nghiên cứu mở rộng

Chạy thực nghiệm trong [nghien_cuu.py](file:///c:/Users/admin/OneDrive/Desktop/BTVN/DSA/Session_03/Bai_3/nghien_cuu.py) với `200.000` số nguyên:

| Dữ liệu 200.000 số | Thời gian `sorted` (ms) |
| ------------------ | ----------------------- |
| Ngẫu nhiên         | `26.29`                 |
| Đã xếp             | `1.45`                  |
| Xếp ngược          | `1.90`                  |
| Đã xếp, đảo 1%     | `3.75`                  |

**Tính ổn định và Timsort:**

- **Tính ổn định (Stability):** Một thuật toán sắp xếp gọi là ổn định nếu khi hai phần tử có **khóa sắp xếp bằng nhau**, thứ tự tương đối ban đầu của chúng trước khi sắp xếp vẫn được giữ nguyên sau khi sắp xếp. Trong ví dụ minh họa của `nghien_cuu.py` (`An: 2000`, `Bình: 2350`, `Chi: 2000`, `Dũng: 2350`, `Hà: 2000`), sau khi `sorted(..., reverse=True)`, cặp `Bình`–`Dũng` (cùng 2350) và bộ ba `An`–`Chi`–`Hà` (cùng 2000) vẫn giữ đúng thứ tự đăng ký ban đầu. Nhờ tính chất này, `top_fast` chỉ cần khóa sắp xếp là điểm `p[1]` mà không cần thêm chỉ số phụ.
- **Vì sao Timsort chạy rất nhanh trên dữ liệu gần như đã xếp (và xếp ngược):** Timsort là thuật toán lai giữa **Merge Sort** và **Insertion Sort**. Trước khi trộn, Timsort quét qua mảng để phát hiện các đoạn con đã có thứ tự tự nhiên (_natural runs_ — tăng dần hoặc giảm dần chặt rồi đảo ngược lại). Với dữ liệu đã xếp hoặc xếp ngược, toàn bộ `200.000` số chỉ tạo thành **1 run duy nhất** nên độ phức tạp giảm xuống gần **`O(n)`** (`1.45–1.90 ms`, nhanh gấp ~14–18 lần dữ liệu ngẫu nhiên `26.29 ms`). Với dữ liệu đã xếp nhưng đảo 1% vị trí, các đoạn có thứ tự vẫn rất dài và phần tử lệch ít được xử lý nhanh bằng Insertion Sort rồi trộn lại nên vẫn chỉ mất `3.75 ms`.

**Nguồn đã đọc:**

1. Python Software Foundation — _Sorting Techniques (Sorting HOW TO: Sort Stability and Complex Sorts)_: https://docs.python.org/3/howto/sorting.html
2. Tim Peters / Wikipedia — _Timsort_: https://en.wikipedia.org/wiki/Timsort

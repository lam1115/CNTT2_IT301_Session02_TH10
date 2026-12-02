"""Nghiệp vụ bảng xếp hạng mùa giải của giải đấu Liên Quân Mobile do Garena tổ chức.

Mỗi người chơi là một list: [tên trong game, điểm xếp hạng]. Tên không trùng nhau (không phân biệt hoa thường).
Bảng xếp hạng: điểm cao trước; bằng điểm thì ai đứng trước trong danh sách đăng ký xếp trước.
"""

import timeit

SAMPLE_PLAYERS = [
    ["ShadowFox", 2350],
    ["Bông", 1980],
    ["KiraVN", 2350],
    ["MèoMun", 1520],
    ["Tí Nị", 2100],
    ["Zed99", 1980],
]


def make_players():
    """Có sẵn. Trả về bản sao danh sách đăng ký mẫu."""
    return [p[:] for p in SAMPLE_PLAYERS]


def make_big_players(n):
    """Có sẵn. Danh sách giả lập n người chơi, nhiều người bằng điểm."""
    return [[f"P{k:06d}", 1000 + (k * 7919) % 1500] for k in range(n)]


def top_slow(players, k):
    """Có sẵn. Bản cũ, KHÔNG sửa. List k người đứng đầu bảng xếp hạng (ít hơn k thì trả tất cả); không làm đổi players."""
    pool = players[:]
    result = []
    while pool and len(result) < k:
        best = 0
        for i in range(1, len(pool)):
            if pool[i][1] > pool[best][1]:
                best = i
        result.append(pool.pop(best))
    return result


def rank_slow(players, name):
    """Có sẵn. Bản cũ, KHÔNG sửa. Hạng (đếm từ 1) của người chơi có tên name hoặc None."""
    ranked = top_slow(players, len(players))
    for i, p in enumerate(ranked):
        if p[0].lower() == name.strip().lower():
            return i + 1
    return None


def top_fast(players, k):
    """Cùng kết quả với top_slow; không gọi bản cũ; 200.000 người chơi trong 2 giây."""
    if k <= 0 or len(players) == 0:
        return []
    # Timsort (sorted) có tính ổn định nên khi reverse=True theo điểm vẫn giữ thứ tự đăng ký khi bằng điểm -> O(n log n)
    ranked = sorted(players, key=lambda p: p[1], reverse=True)
    return ranked[:k]


def rank_fast(players, name):
    """Cùng kết quả với rank_slow; không gọi bản cũ, không sắp xếp; một lượt duyệt sau khi biết điểm của người cần tìm."""
    cleaned_name = name.strip().lower()
    target_index = -1
    target_score = 0

    for i in range(len(players)):
        if players[i][0].lower() == cleaned_name:
            target_index = i
            target_score = players[i][1]
            break

    if target_index == -1:
        return None

    # Một lượt duyệt đếm số người xếp trên: điểm cao hơn, hoặc bằng điểm nhưng đăng ký trước -> O(n), bộ nhớ O(1)
    ahead = 0
    for i in range(len(players)):
        score = players[i][1]
        if score > target_score or (score == target_score and i < target_index):
            ahead += 1

    return ahead + 1


def find_player(players, name):
    """Người chơi có tên name (không phân biệt hoa thường, bỏ khoảng trắng hai đầu) hoặc None."""
    cleaned_name = name.strip().lower()
    for p in players:
        if p[0].lower() == cleaned_name:
            return p
    return None


def apply_match(players, name, delta_text):
    """Cộng điểm trận (có thể âm) cho người chơi; điểm không xuống dưới 0. Trả về người chơi. Lỗi (bảng giữ nguyên):
    "Không có người chơi <tên>", "Điểm trận phải là số nguyên từ -100 đến 100"."""
    cleaned_name = name.strip()
    player = find_player(players, cleaned_name)
    if player is None:
        raise ValueError(f"Không có người chơi {cleaned_name}")

    cleaned_delta = delta_text.strip()
    digits_part = cleaned_delta
    if cleaned_delta.startswith("+") or cleaned_delta.startswith("-"):
        digits_part = cleaned_delta[1:]

    if not (digits_part.isascii() and digits_part.isdigit()):
        raise ValueError("Điểm trận phải là số nguyên từ -100 đến 100")

    delta = int(cleaned_delta)
    if delta < -100 or delta > 100:
        raise ValueError("Điểm trận phải là số nguyên từ -100 đến 100")

    player[1] = max(0, player[1] + delta)
    return player


def benchmark(sizes, number=1):
    """Với từng n trong sizes, trên make_big_players(n), tra hạng của người cuối danh sách:
    đo bằng timeit một lần rank_slow và rank_fast (ms). Trả về list bộ (n, ms bản cũ, ms bản mới).
    """
    results = []
    for n in sizes:
        big_players = make_big_players(n)
        last_name = big_players[-1][0]
        t_slow = timeit.timeit(lambda: rank_slow(big_players, last_name), number=number)
        t_fast = timeit.timeit(lambda: rank_fast(big_players, last_name), number=number)
        results.append((n, (t_slow / number) * 1000, (t_fast / number) * 1000))
    return results

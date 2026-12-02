"""Chương trình menu dòng lệnh bảng xếp hạng Liên Quân. Chạy: python main.py"""

from xep_hang import (
    make_players,
    top_fast,
    rank_fast,
    find_player,
    apply_match,
    benchmark,
)

SIZES = (500, 1000, 2000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== GARENA LIÊN QUÂN - BẢNG XẾP HẠNG MÙA 30 =====")
    print("1. Xem top k")
    print("2. Cập nhật điểm sau trận")
    print("3. Tra cứu hạng")
    print("4. Đo so sánh bản cũ và bản mới")
    print("5. Thoát")


def top_menu(players):
    """Chức năng 1: hỏi k (số nguyên dương), in top k "<hạng>. <tên> - <điểm> điểm"."""
    raw_k = input("Số người: ").strip()
    if not (raw_k.isascii() and raw_k.isdigit()) or int(raw_k) <= 0:
        print("Lỗi: Số người phải là số nguyên dương")
        return

    top_list = top_fast(players, int(raw_k))
    for i in range(len(top_list)):
        print(f"{i + 1}. {top_list[i][0]} - {top_list[i][1]} điểm")


def match_menu(players):
    """Chức năng 2: hỏi tên và điểm trận; in điểm mới và hạng mới, hoặc "Lỗi: <thông báo>"."""
    name = input("Tên người chơi: ")
    delta_text = input("Điểm trận (+/-): ")
    try:
        player = apply_match(players, name, delta_text)
        rank = rank_fast(players, player[0])
        print(f"{player[0]} có {player[1]} điểm, hạng {rank}/{len(players)}.")
    except ValueError as error:
        print(f"Lỗi: {error}")


def benchmark_menu():
    """Chức năng 4: in bảng thời gian tra hạng của bản cũ và bản mới với n = 500, 1.000, 2.000."""
    rows = benchmark(SIZES)
    print("n | bản cũ (ms) | bản mới (ms)")

    prev_slow = 0
    prev_fast = 0
    for row in rows:
        n = row[0]
        ms_slow = row[1]
        ms_fast = row[2]

        if prev_slow == 0:
            slow_text = f"{ms_slow:.2f}"
        else:
            slow_text = f"{ms_slow:.2f} (x{ms_slow / prev_slow:.1f})"

        if prev_fast == 0:
            fast_text = f"{ms_fast:.2f}"
        else:
            fast_text = f"{ms_fast:.2f} (x{ms_fast / prev_fast:.1f})"

        print(f"{n} | {slow_text} | {fast_text}")
        prev_slow = ms_slow
        prev_fast = ms_fast


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lựa chọn sai in thông báo và hỏi lại."""
    players = make_players()

    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()

        if choice == "1":
            top_menu(players)
        elif choice == "2":
            match_menu(players)
        elif choice == "3":
            name = input("Tên người chơi: ")
            player = find_player(players, name)
            if player is None:
                print(f"Không có người chơi {name.strip()}")
            else:
                rank = rank_fast(players, player[0])
                print(
                    f"Hạng của {player[0]}: {rank}/{len(players)} ({player[1]} điểm)."
                )
        elif choice == "4":
            benchmark_menu()
        elif choice == "5":
            print("Đã khóa bảng xếp hạng. GG!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()

"""Chương trình menu dòng lệnh tra bưu gửi VNPost. Chạy: python main.py"""
from buu_gui import Tracker, make_codes, check_code, benchmark


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VNPOST - TRA BƯU GỬI EMS =====")
    print("1. Xem bưu gửi trong kho")
    print("2. Nhận bưu gửi")
    print("3. Phát xong bưu gửi")
    print("4. Kiểm tra hàng loạt")
    print("5. Đo so sánh list và set")
    print("6. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-6; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    tracker = Tracker(make_codes())
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-6): ").strip()
        try:
            if choice == "1":
                if not tracker.codes:
                    print("Kho trống")
                else:
                    for idx, code in enumerate(tracker.codes):
                        print(f"{idx}. {code}")
            elif choice == "2":
                text = input("Số hiệu bưu gửi: ")
                code, idx = tracker.add(text)
                print(f"Đã nhận {code} ở vị trí {idx}")
            elif choice == "3":
                text = input("Số hiệu bưu gửi: ")
                code = tracker.deliver(text)
                print(f"Đã phát {code}")
            elif choice == "4":
                text = input("Danh sách số hiệu: ")
                found, missing = tracker.batch(text)
                total = len(found) + len(missing)
                print(f"Có {len(found)}/{total} số hiệu trong kho")
                if missing:
                    print(f"Không có: {', '.join(missing)}")
            elif choice == "5":
                print("n | list nhị phân (ms) | set (ms) | list (KB) | set (KB)")
                for n, ms_list, ms_set, kb_list, kb_set in benchmark():
                    print(f"{n} | {ms_list:.2f} | {ms_set:.2f} | {kb_list:.1f} | {kb_set:.1f}")
            elif choice == "6":
                print(f"Kho còn {len(tracker.codes)} bưu gửi. Tạm biệt!")
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")
        except ValueError as error:
            print(f"Lỗi: {error}")


if __name__ == "__main__":
    main()

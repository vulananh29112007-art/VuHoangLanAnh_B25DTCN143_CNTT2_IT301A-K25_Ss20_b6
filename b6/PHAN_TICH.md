# Phân tích và thiết kế: tra bưu gửi VNPost

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Xem bưu gửi trong kho** | Lựa chọn `"1"` (`str`) | In từng số hiệu theo thứ tự tăng dần kèm chỉ số từ `0`: `<idx>. <mã>`. | - **Kho rỗng:** in `Kho trống`.<br>- **Đồng bộ:** `self.codes` luôn bằng `sorted(self.code_set)`. |
| **2. Nhận bưu gửi** | Lựa chọn `"2"`, sau đó nhập `text: str` (`Số hiệu bưu gửi: `) | Chuẩn hóa viết hoa, bỏ khoảng trắng; chèn đúng vị trí tăng dần vào `codes` và thêm vào `code_set`; in `Đã nhận <MÃ> ở vị trí <idx>`. | - **Viết thường / khoảng trắng** (`" ee100200400vn "`): chuẩn hóa thành `"EE100200400VN"`.<br>- **Sai định dạng** (`EE10020030VN`, `EA...`, `""`): in `Lỗi: Số hiệu phải có dạng EE, 9 chữ số, VN`.<br>- **Trùng số hiệu:** in `Lỗi: Số hiệu đã có: <MÃ>`, không làm thay đổi kho. |
| **3. Phát xong bưu gửi** | Lựa chọn `"3"`, sau đó nhập `text: str` (`Số hiệu bưu gửi: `) | Xóa đồng bộ khỏi `codes` (`pop(idx)`) và `code_set` (`remove(code)`); in `Đã phát <MÃ>`. | - **Không có trong kho / kho rỗng:** in `Lỗi: Không có số hiệu: <MÃ>`.<br>- **Sai định dạng:** in `Lỗi: Số hiệu phải có dạng EE, 9 chữ số, VN`. |
| **4. Kiểm tra hàng loạt** | Lựa chọn `"4"`, sau đó nhập `text: str` (`Danh sách số hiệu: `, cách nhau bởi khoảng trắng hoặc dấu phẩy) | Phân loại bằng `has_list`, in `Có <x>/<tổng> số hiệu trong kho` và dòng `Không có: ...` (nếu có mã thiếu). | - **Rỗng / chỉ có dấu phẩy và khoảng trắng** (`" , "`): in `Lỗi: Chưa nhập số hiệu nào`.<br>- **Có 1 mã sai định dạng trong chuỗi:** báo `Lỗi: Số hiệu phải có dạng EE, 9 chữ số, VN` cho cả lượt, không xử lý nửa chừng. |
| **5. Đo so sánh list và set** | Lựa chọn `"5"` (`str`) | In bảng đo với `n = 100.000, 200.000, 400.000` và `20.000` lần tra: `n \| list nhị phân (ms) \| set (ms) \| list (KB) \| set (KB)`. | - Bộ nhớ `list` luôn nhỏ hơn nhiều so với `set` cùng số phần tử. |
| **6. Thoát / Lựa chọn khác** | Lựa chọn `"6"` hoặc chuỗi khác (`"9"`, `""`...) | Với `"6"`: in `Kho còn <số lượng> bưu gửi. Tạm biệt!` và kết thúc. | - **Lựa chọn ngoài `1..6`:** in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` và quay lại menu chính. |

## 2. Luồng chương trình

```text
Bắt đầu main():
  tracker <- Tracker(make_codes())
  Lặp vô hạn:
    Gọi show_menu()
    choice <- input("Chọn chức năng (1-6): ").strip()
    Thử (try):
      Nếu choice == "1":
        Nếu tracker.codes rỗng -> in "Kho trống"
        Ngược lại -> duyệt (idx, code) từ 0, in f"{idx}. {code}"
      Nếu choice == "2":
        text <- input("Số hiệu bưu gửi: ")
        code, idx <- tracker.add(text)
        In f"Đã nhận {code} ở vị trí {idx}"
      Nếu choice == "3":
        text <- input("Số hiệu bưu gửi: ")
        code <- tracker.deliver(text)
        In f"Đã phát {code}"
      Nếu choice == "4":
        text <- input("Danh sách số hiệu: ")
        found, missing <- tracker.batch(text)
        In f"Có {len(found)}/{len(found) + len(missing)} số hiệu trong kho"
        Nếu missing không rỗng -> in f"Không có: {', '.join(missing)}"
      Nếu choice == "5":
        In tiêu đề bảng đo và duyệt từng dòng của benchmark()
      Nếu choice == "6":
        In f"Kho còn {len(tracker.codes)} bưu gửi. Tạm biệt!"
        Thoát vòng lặp (break)
      Ngược lại:
        In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6."
    Bắt ValueError as error:
      In f"Lỗi: {error}"
```

## 3. has_list và deliver: giải thuật, chạy tay

### Giải thuật
- **`has_list(self, code)`:**
  1. Tìm vị trí chèn bên trái bằng tìm kiếm nhị phân: `idx = bisect_left(self.codes, code)`.
  2. Kiểm tra điều kiện biên: `idx < len(self.codes) and self.codes[idx] == code`.
  - Việc kiểm tra `idx < len(self.codes)` là bắt buộc để tránh `IndexError` khi `code` lớn hơn mọi phần tử trong `self.codes` (hoặc khi `self.codes` rỗng, lúc đó `idx == 0 == len(self.codes)`).
- **`deliver(self, text)`:**
  1. Chuẩn hóa và kiểm tra định dạng: `code = check_code(text)`.
  2. Tìm vị trí bằng `idx = bisect_left(self.codes, code)`.
  3. Nếu `idx >= len(self.codes) or self.codes[idx] != code`: ném `ValueError(f"Không có số hiệu: {code}")`.
  4. Xóa đồng bộ khỏi cả hai cấu trúc: `self.codes.pop(idx)` và `self.code_set.remove(code)`, rồi trả về `code`.

### Chạy tay trên 8 mã mẫu của `make_codes()`
`codes = ["EE100200301VN", "EE100200315VN", "EE100200342VN", "EE100200388VN", "EE100200410VN", "EE100200457VN", "EE100200493VN", "EE100200520VN"]` (chỉ số `0..7`):

1. **`has_list("EE100200301VN")` (có ở đầu):** `bisect_left` trả `idx = 0`; `0 < 8` và `codes[0] == "EE100200301VN"` -> `True`.
2. **`has_list("EE100200400VN")` (không có ở giữa):** `bisect_left` trả `idx = 4` (vị trí của `"EE100200410VN"`); `codes[4] != "EE100200400VN"` -> `False`.
3. **`has_list("EE100200999VN")` (lớn hơn mọi mã):** `bisect_left` trả `idx = 8`; `8 < 8` là `False` -> trả `False` ngay mà không truy cập `codes[8]`.
4. **`deliver("EE100200301VN")`:** `check_code` hợp lệ -> `idx = 0`, `codes[0] == "EE100200301VN"` -> `codes.pop(0)` và `code_set.remove("EE100200301VN")`, trả `"EE100200301VN"`, còn 7 mã khớp nhau.

## 4. Số đo và Big-O

| n | list nhị phân (ms) | set (ms) | list (KB) | set (KB) |
|---|---|---|---|---|
| 100000 | 7.51 | 1.09 | 781.3 | 4096.2 |
| 200000 | 11.19 | 2.86 | 1562.6 | 8192.2 |
| 400000 | 14.75 | 3.11 | 3125.1 | 16384.2 |

Phiên bản Python, máy đo: Python 3.15.2, Windows (AMD64 Family 26 Model 36 Stepping 0, AuthenticAMD), `20.000` lần tra mỗi mức `n`.

- **Độ phức tạp thời gian và bộ nhớ:**
  - `has_list`: **`O(log n)`** (tìm kiếm nhị phân bằng `bisect_left`). Khi `n` tăng gấp đôi (`100k -> 200k -> 400k`), thời gian tra chỉ tăng tuyến tính nhẹ (`7.51 -> 11.19 -> 14.75 ms`).
  - `has_set`: **`O(1)`** trung bình (bảng băm), nhanh hơn `has_list` khoảng 3.5–7 lần.
  - `add` và `deliver` trên `Tracker`: tra vị trí tốn `O(log n)`, thao tác trên `code_set` tốn `O(1)`, nhưng `self.codes.insert(idx, code)` và `self.codes.pop(idx)` phải dịch chuyển các phần tử phía sau nên tốn **`O(n)`**.
  - `batch` với `m` số hiệu: **`O(m log n)`** (kiểm tra định dạng `O(m)` + `m` lần `has_list` tốn `O(m log n)`).
  - **Bộ nhớ phụ:** `list` chỉ lưu con trỏ liên tiếp nên tốn khoảng `8 byte/phần tử` (`~3.1 MB` cho `400.000` mã), còn `set` là bảng băm thưa (hệ số tải thấp) nên tốn khoảng **5.2 lần** bộ nhớ của `list` (`~16.4 MB` cho `400.000` mã).

## 5. Chọn list hay set

- **Chọn `list` + tìm kiếm nhị phân khi:**
  - Dữ liệu ít thay đổi (chủ yếu tra cứu, ít chèn/xóa ở giữa), cần **tiết kiệm RAM** (chỉ bằng ~1/5 bộ nhớ của `set`), hoặc cần **duyệt/hiển thị theo thứ tự tăng dần** (như chức năng 1 xem bưu gửi trong kho theo vị trí `0..n-1`).
- **Chọn `set` khi:**
  - Hệ thống có tần suất tra cứu (`has`) và thêm/xóa (`add`, `remove`) cực lớn và liên tục (cả hai đều `O(1)` trung bình, không bị `O(n)` khi thêm/xóa như `list`), không yêu cầu giữ thứ tự sắp xếp và có đủ bộ nhớ.

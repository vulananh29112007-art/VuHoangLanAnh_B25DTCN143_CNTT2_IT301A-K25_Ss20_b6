"""Tra số hiệu bưu gửi EMS của Bưu điện Việt Nam (VNPost): list xếp sẵn + tìm kiếm nhị phân và set; đo thời gian, bộ nhớ."""
from bisect import bisect_left
import random
import re
import sys
import timeit


def make_codes():
    """Có sẵn. Dữ liệu mẫu: các số hiệu đang lưu kho, đã xếp tăng dần."""
    return ["EE100200301VN", "EE100200315VN", "EE100200342VN", "EE100200388VN", "EE100200410VN",
            "EE100200457VN", "EE100200493VN", "EE100200520VN"]


def check_code(text):
    """Số hiệu dạng EE + 9 chữ số + VN (không phân biệt hoa thường); trả chuỗi viết hoa."""
    cleaned = str(text).strip().upper()
    if not re.fullmatch(r"EE\d{9}VN", cleaned):
        raise ValueError("Số hiệu phải có dạng EE, 9 chữ số, VN")
    return cleaned


class Tracker:
    """Kho bưu gửi: codes là list luôn xếp tăng dần, code_set là set cùng nội dung (hai cấu trúc luôn khớp)."""

    def __init__(self, codes=()):
        self.codes = sorted(codes)
        self.code_set = set(self.codes)

    def has_list(self, code):
        """Có số hiệu trong list không: tìm vị trí bằng bisect rồi so một phần tử; không dùng in trên list."""
        # Tìm vị trí đầu tiên >= code bằng tìm kiếm nhị phân và kiểm tra biên.
        idx = bisect_left(self.codes, code)
        return idx < len(self.codes) and self.codes[idx] == code

    def has_set(self, code):
        """Có số hiệu trong set không."""
        return code in self.code_set

    def add(self, text):
        """Nhận bưu gửi vào kho; trả (số hiệu, vị trí trong list)."""
        code = check_code(text)
        # Dùng bisect_left để vừa kiểm tra trùng, vừa lấy đúng vị trí chèn giữ thứ tự tăng dần.
        idx = bisect_left(self.codes, code)
        if idx < len(self.codes) and self.codes[idx] == code:
            raise ValueError(f"Số hiệu đã có: {code}")
        self.codes.insert(idx, code)
        self.code_set.add(code)
        return code, idx

    def deliver(self, text):
        """Phát xong: bỏ số hiệu khỏi cả list và set; trả số hiệu."""
        code = check_code(text)
        # Tìm vị trí bằng bisect_left để xóa đồng bộ khỏi list và set.
        idx = bisect_left(self.codes, code)
        if idx >= len(self.codes) or self.codes[idx] != code:
            raise ValueError(f"Không có số hiệu: {code}")
        self.codes.pop(idx)
        self.code_set.remove(code)
        return code

    def batch(self, text):
        """Kiểm tra nhiều số hiệu (cách nhau bởi khoảng trắng hoặc dấu phẩy); trả (list có, list không có) theo thứ tự nhập."""
        tokens = str(text).replace(",", " ").split()
        if not tokens:
            raise ValueError("Chưa nhập số hiệu nào")

        # Kiểm tra toàn bộ định dạng trước để tránh xử lý nửa chừng khi có mã sai.
        validated = []
        for token in tokens:
            validated.append(check_code(token))

        found = []
        missing = []
        for code in validated:
            if self.has_list(code):
                found.append(code)
            else:
                missing.append(code)
        return found, missing


def benchmark(sizes=(100000, 200000, 400000), queries=20000):
    """Mỗi n một dòng (n, ms list nhị phân, ms set, KB list, KB set) cho cùng queries số hiệu ngẫu nhiên; hạt giống 20."""
    rng = random.Random(20)
    results = []
    for n in sizes:
        codes = ["EE%09dVN" % k for k in rng.sample(range(10 ** 9), n)]
        tracker = Tracker(codes)
        query_list = ["EE%09dVN" % rng.randrange(10 ** 9) for _ in range(queries)]

        ms_list = timeit.timeit(lambda: [tracker.has_list(q) for q in query_list], number=1) * 1000
        ms_set = timeit.timeit(lambda: [tracker.has_set(q) for q in query_list], number=1) * 1000
        kb_list = sys.getsizeof(tracker.codes) / 1024
        kb_set = sys.getsizeof(tracker.code_set) / 1024
        results.append((n, ms_list, ms_set, kb_list, kb_set))
    return results

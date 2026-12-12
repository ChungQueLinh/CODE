"""PHƯƠNG PHÁP 1 – MẢNG SẮP XẾP: giữ mảng luôn theo thứ tự khóa, tìm bằng tìm kiếm nhị phân tự viết."""
# MỤC 4 – PHÂN TÍCH ĐỘ PHỨC TẠP (n = số liên hệ, k = số kết quả trả về)
#   Thao tác          Tốt nhất        Trung bình      Xấu nhất
#   Tìm theo tên      O(log n + k)    O(log n + k)    O(log n + k)    (tìm nhị phân)
#   Thêm              O(log n)        O(n)            O(n)            (tìm vị trí O(log n) + dồn phần tử O(n))
#   Xóa               O(log n)        O(n)            O(n)
#   Tìm theo số       O(1)            O(n)            O(n)            (duyệt tuần tự)
#   In theo chữ cái   O(n)            O(n)            O(n)            (mảng đã có thứ tự)
#   Bộ nhớ: O(n) – một con trỏ cho mỗi liên hệ
from common import base_key, make_key, norm_phone, merge_sort, dedupe_sorted


class SortedArray:
    label = "Mảng sắp xếp"

    def __init__(self):
        self.a = []

    def __len__(self):
        return len(self.a)

    def _lower_bound(self, key):
        """Vị trí đầu tiên có khóa >= key (tìm nhị phân, O(log n))."""
        lo, hi = 0, len(self.a)
        while lo < hi:
            mid = (lo + hi) // 2
            if self.a[mid].key < key:
                lo = mid + 1
            else:
                hi = mid
        return lo

    def add(self, c):
        i = self._lower_bound(c.key)
        if i < len(self.a) and self.a[i].key == c.key:
            return False                              # trùng khóa
        self.a.insert(i, c)                           # dồn các phần tử sau i sang phải: O(n)
        return True

    def remove(self, name, phone):
        key = make_key(name, phone)
        i = self._lower_bound(key)
        if i < len(self.a) and self.a[i].key == key:
            return self.a.pop(i)
        return None

    def find_by_name(self, name):
        b = base_key(name)
        i, out = self._lower_bound((b, "")), []
        while i < len(self.a) and self.a[i].key[0] == b:
            out.append(self.a[i]); i += 1
        return out

    def find_by_phone(self, phone):
        p = norm_phone(phone)
        return [c for c in self.a if c.phone == p]    # duyệt tuần tự O(n)

    def prefix(self, text):
        pb = base_key(text)
        i, out = self._lower_bound((pb, "")), []
        while i < len(self.a) and self.a[i].key[0].startswith(pb):
            out.append(self.a[i]); i += 1
        return out

    def items(self):
        return list(self.a)

    def load(self, contacts):
        """Nạp lô: sắp xếp bằng sắp xếp trộn rồi bỏ phần tử trùng khóa."""
        self.a = dedupe_sorted(merge_sort(contacts))

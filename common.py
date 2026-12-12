"""Dùng chung: Contact, khóa so sánh, hai thuật toán sắp xếp, đọc/ghi CSV, sinh dữ liệu."""
import csv
import random
import re
import unicodedata

GROUPS = ["Gia đình", "Bạn bè", "Đồng nghiệp", "Khách hàng", "Khác"]


def base_key(text):
    """Tên không dấu, chữ thường; chữ đ xếp riêng sau d (đ -> 'd{'). Dùng để so sánh và tìm kiếm."""
    t = " ".join(text.lower().split()).replace("đ", "d{")
    return "".join(ch for ch in unicodedata.normalize("NFD", t) if unicodedata.category(ch) != "Mn")


def norm_phone(p):
    """Chuẩn hóa số điện thoại về dạng 0xxxxxxxxx; sai định dạng thì ném ValueError."""
    s = re.sub(r"[ .\-()]", "", str(p))
    if s.startswith("+84"):
        s = "0" + s[3:]
    if not re.fullmatch(r"0\d{9,10}", s):
        raise ValueError("Số điện thoại phải có 10-11 chữ số và bắt đầu bằng 0")
    return s


def make_key(name, phone):
    return (base_key(name), norm_phone(phone))


class Contact:
    """Một liên hệ. Khóa = (tên không dấu, số điện thoại): trùng cả hai là khóa trùng."""

    def __init__(self, name, phone, group="Khác", note=""):
        self.name = " ".join(name.split())
        if not self.name:
            raise ValueError("Tên không được để trống")
        self.phone = norm_phone(phone)
        if group not in GROUPS:
            raise ValueError("Nhóm không hợp lệ: %s" % group)
        self.group, self.note = group, note
        self.key = (base_key(self.name), self.phone)

    def __repr__(self):
        return "Contact(%s, %s)" % (self.name, self.phone)


# MỤC 4 – độ phức tạp của hai thuật toán sắp xếp
#   merge_sort: T(n) = 2T(n/2) + O(n)  =>  O(n log n) mọi trường hợp, bộ nhớ phụ O(n), ổn định
#   quick_sort: chốt ngẫu nhiên  =>  kỳ vọng O(n log n), xấu nhất O(n^2) (xác suất rất nhỏ), bộ nhớ phụ O(log n)

# ---------------------------------------------------------------- hai thuật toán sắp xếp
def merge_sort(a, key=lambda c: c.key):
    """Sắp xếp trộn (đệ quy, ổn định). Trả về danh sách mới."""
    if len(a) <= 1:                                  # trường hợp cơ sở
        return list(a)
    mid = len(a) // 2
    left, right = merge_sort(a[:mid], key), merge_sort(a[mid:], key)
    out, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if key(right[j]) < key(left[i]):
            out.append(right[j]); j += 1
        else:
            out.append(left[i]); i += 1
    return out + left[i:] + right[j:]


def quick_sort(a, key=lambda c: c.key):
    """Sắp xếp nhanh, chốt chọn NGẪU NHIÊN (tránh O(n^2) khi dữ liệu đã sắp xếp). Trả về danh sách mới."""
    a = list(a)
    _qsort(a, 0, len(a) - 1, key)
    return a


def _qsort(a, lo, hi, key):
    while lo < hi:
        p = random.randint(lo, hi)
        a[p], a[hi] = a[hi], a[p]                    # đưa chốt về cuối
        pivot, i = key(a[hi]), lo
        for j in range(lo, hi):
            if key(a[j]) < pivot:
                a[i], a[j] = a[j], a[i]
                i += 1
        a[i], a[hi] = a[hi], a[i]
        if i - lo < hi - i:                          # đệ quy phần nhỏ, lặp phần lớn -> ngăn xếp nông
            _qsort(a, lo, i - 1, key); lo = i + 1
        else:
            _qsort(a, i + 1, hi, key); hi = i - 1


def dedupe_sorted(a):
    """Bỏ phần tử trùng khóa trong danh sách đã sắp xếp."""
    out = []
    for c in a:
        if not out or out[-1].key != c.key:
            out.append(c)
    return out


# ---------------------------------------------------------------- CSV và dữ liệu mẫu
def write_csv(path, contacts):
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["name", "phone", "group", "note"])
        for c in contacts:
            w.writerow([c.name, c.phone, c.group, c.note])


def read_csv(path):
    """Trả về (danh sách Contact, danh sách (số dòng, lỗi)). Dòng sai bị bỏ qua, không dừng chương trình."""
    out, errors = [], []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for no, row in enumerate(csv.reader(f), 1):
            if not row or not any(x.strip() for x in row) or (no == 1 and row[0].lower() == "name"):
                continue
            try:
                if len(row) < 2:
                    raise ValueError("thiếu cột")
                out.append(Contact(row[0], row[1], row[2] if len(row) > 2 else "Khác", row[3] if len(row) > 3 else ""))
            except ValueError as e:
                errors.append((no, str(e)))
    return out, errors


HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Vũ", "Đặng", "Bùi", "Đỗ", "Ngô", "Dương", "Lý"]
DEM = ["Văn", "Thị", "Hữu", "Minh", "Quốc", "Ngọc", "Thanh", "Đức"]
TEN = ["An", "Anh", "Bình", "Châu", "Cường", "Dũng", "Đạt", "Giang", "Hà", "Hải", "Hiếu", "Hoa", "Huy", "Hương",
       "Khoa", "Lan", "Linh", "Long", "Mai", "Minh", "Nam", "Nga", "Phong", "Phúc", "Quân", "Sơn", "Tâm", "Thảo",
       "Thành", "Trang", "Trung", "Tú", "Tuấn", "Vân", "Việt", "Vy", "Yến", "Dương", "Đông", "Lộc"]
PREFIX = ["032", "035", "038", "070", "077", "081", "085", "090", "091", "093", "096", "098"]


def generate(n, seed=2026, dup_phone=0.02):
    """Sinh n liên hệ giả với seed cố định (kết quả lặp lại được). ~2% liên hệ dùng chung số điện thoại."""
    rng = random.Random(seed)
    seen, phones, out = set(), [], []
    while len(out) < n:
        name = "%s %s %s" % (rng.choice(HO), rng.choice(DEM), rng.choice(TEN))
        phone = rng.choice(phones) if phones and rng.random() < dup_phone else rng.choice(PREFIX) + "%07d" % rng.randrange(10 ** 7)
        if (name, phone) in seen:
            continue
        seen.add((name, phone)); phones.append(phone)
        out.append(Contact(name, phone, rng.choice(GROUPS)))
    return out

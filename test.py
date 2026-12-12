"""Kiểm thử: python test.py  -> in bảng ca kiểm thử (mã, chức năng, kết quả đạt/không đạt)."""
import bisect
import os
import random
import tempfile

from bst import BST
from common import Contact, generate, merge_sort, quick_sort, read_csv, write_csv
from linked_list import LinkedList, RecentList
from service import STRUCTS, Service
from sorted_array import SortedArray

ALL = (SortedArray, LinkedList, BST)
CASES = []


def case(name):
    def deco(fn):
        CASES.append((name, fn))
        return fn
    return deco


def make(cls, pairs=(("Nguyễn Văn An", "0912345678"), ("Trần Thị Bình", "0987654321"), ("Đỗ Minh Cường", "0901234567"),
                     ("Lê Hoàng Dũng", "0933333333"), ("Nguyễn Văn An", "0900000001"))):
    b = cls()
    for n, p in pairs:
        b.add(Contact(n, p))
    return b


def raises(fn):
    try:
        fn()
    except ValueError:
        return True
    return False


def keys(lst):
    return [c.key for c in lst]


# ---------------------------------------------------------------- thêm, kiểm tra dữ liệu
@case("Thêm 5 liên hệ hợp lệ (cả 3 cấu trúc)")
def _(): return all(len(make(c)) == 5 for c in ALL)

@case("Thêm trùng khóa (tên, số) bị từ chối")
def _(): return all(make(c).add(Contact("nguyễn  văn an", "0912345678")) is False for c in ALL)

@case("Trùng tên khác số vẫn thêm được")
def _(): return all(len(make(c).find_by_name("Nguyễn Văn An")) == 2 for c in ALL)

@case("Chuẩn hóa số +84 912.345-679")
def _(): return Contact("A", "+84 912.345-679").phone == "0912345679"

@case("Số điện thoại sai định dạng -> ValueError")
def _(): return raises(lambda: Contact("A", "abc123")) and raises(lambda: Contact("A", "091234"))

@case("Tên rỗng -> ValueError")
def _(): return raises(lambda: Contact("   ", "0912345678"))

@case("Nhóm không hợp lệ -> ValueError")
def _(): return raises(lambda: Contact("A", "0912345678", "Người lạ"))


# ---------------------------------------------------------------- tìm kiếm
@case("Tìm theo tên: 2 kết quả, số nhỏ đứng trước")
def _(): return all([x.phone for x in make(c).find_by_name("Nguyễn Văn An")] == ["0900000001", "0912345678"] for c in ALL)

@case("Tìm theo tên không phân biệt dấu/hoa thường")
def _(): return all(len(make(c).find_by_name("NGUYEN van an")) == 2 for c in ALL)

@case("Tìm tên không tồn tại -> []")
def _(): return all(make(c).find_by_name("Không Có Ai") == [] for c in ALL)

@case("Tìm theo số (cả dạng +84)")
def _(): return all([x.name for x in make(c).find_by_phone("+84987654321")] == ["Trần Thị Bình"] for c in ALL)

@case("Liệt kê theo tiền tố 'ngu'")
def _(): return all(len(make(c).prefix("NGU")) == 2 for c in ALL)

@case("Tiền tố rỗng trả về tất cả")
def _(): return all(len(make(c).prefix("")) == 5 for c in ALL)

@case("Tiền tố 'đ' khớp Đỗ nhưng không khớp Dương")
def _():
    for c in ALL:
        b = make(c); b.add(Contact("Dương Văn Hải", "0911111110"))
        if [x.name for x in b.prefix("đỗ")] != ["Đỗ Minh Cường"] or len(b.prefix("d")) != 2:
            return False
    return True


# ---------------------------------------------------------------- xóa, thứ tự
@case("Xóa liên hệ tồn tại")
def _(): return all((lambda b: (b.remove("Lê Hoàng Dũng", "0933333333").name, len(b)))(make(c)) == ("Lê Hoàng Dũng", 4) for c in ALL)

@case("Xóa liên hệ không tồn tại / xóa khi rỗng -> None")
def _(): return all(make(c).remove("Ai Đó", "0900000000") is None and c().remove("A", "0912345678") is None for c in ALL)

@case("Danh sách in ra đúng thứ tự chữ cái tiếng Việt (D < Đ)")
def _():
    for c in ALL:
        b = c()
        for n in ("Em", "Đạt", "Dương", "An"):
            b.add(Contact(n, "0912345678"))
        if [x.name for x in b.items()] != ["An", "Dương", "Đạt", "Em"]:
            return False
    return True

@case("Cấu trúc rỗng: items() = []")
def _(): return all(c().items() == [] for c in ALL)

@case("BST: xóa gốc, lá, nút một con trên 300 nút, thứ tự vẫn đúng")
def _():
    cs = generate(300, 7); b = BST(); b.load(cs)
    for x in [b.root.data] + cs[:20]:
        b.remove(x.name, x.phone)
    got = b.items()
    return len(b) == len(got) and keys(got) == sorted(keys(got))

@case("Ba cấu trúc nạp 2.000 + 100 bản sao trùng cho cùng kết quả")
def _():
    d = generate(2000, 3); out = []
    for c in ALL:
        b = c(); b.load(d + d[:100]); out.append((len(b), keys(b.items())))
    return out[0][0] == 2000 and out[0] == out[1] == out[2]


# ---------------------------------------------------------------- sắp xếp, tìm nhị phân, đệ quy
@case("Sắp xếp trộn khớp sorted() trên 5.000 phần tử")
def _(): d = generate(5000, 11); return keys(merge_sort(d)) == sorted(keys(d))

@case("Sắp xếp nhanh đúng với đầu vào ngẫu nhiên / đã sắp xếp / đảo ngược")
def _():
    d = generate(4000, 12); s = merge_sort(d)
    return all(keys(quick_sort(x)) == keys(s) for x in (d, s, s[::-1]))

@case("Sắp xếp mảng rỗng và mảng 1 phần tử")
def _(): return merge_sort([]) == [] and quick_sort([]) == [] and len(quick_sort([Contact("A", "0912345678")])) == 1

@case("Tìm nhị phân tự viết khớp bisect (chỉ dùng để đối chứng)")
def _():
    b = SortedArray(); b.load(generate(2000, 14)); ks = keys(b.a)
    probes = keys(generate(300, 15)) + ks[:100]
    return all(b._lower_bound(k) == bisect.bisect_left(ks, k) for k in probes)

@case("BST suy biến 1.500 nút (nạp đã sắp xếp): duyệt đệ quy, tiền tố, chiều cao đúng")
def _():
    d = merge_sort(generate(1500, 16)); b = BST(); b.load(d)
    return b.height() == 1500 and b.items() == d and len(b.prefix("n")) == sum(1 for c in d if c.key[0].startswith("n"))

@case("BST nạp ngẫu nhiên 3.000 nút: chiều cao < 60")
def _(): b = BST(); b.load(generate(3000, 17)); return b.height() < 60

@case("Chiều cao BST rỗng = 0, một nút = 1")
def _(): b = BST(); h0 = b.height(); b.add(Contact("A", "0912345678")); return (h0, b.height()) == (0, 1)

@case("1.500 thao tác ngẫu nhiên: ba cấu trúc luôn cho cùng kết quả")
def _():
    rng, pool = random.Random(19), generate(300, 19)
    books = [c() for c in ALL]
    for _ in range(1500):
        c, r = rng.choice(pool), rng.random()
        if r < 0.45: res = [b.add(c) for b in books]
        elif r < 0.8: res = [(x.key if x else None) for x in (b.remove(c.name, c.phone) for b in books)]
        else: res = [keys(b.find_by_name(c.name)) for b in books]
        if not res[0] == res[1] == res[2]:
            return False
    return keys(books[0].items()) == keys(books[1].items()) == keys(books[2].items())


# ---------------------------------------------------------------- dịch vụ
@case("Liên hệ gần đây giữ đúng k phần tử, mới nhất ở đầu")
def _():
    r = RecentList(3); cs = generate(10, 20)
    for c in cs[:5]:
        r.touch(c)
    return [x.key for x in r.items()] == [c.key for c in (cs[4], cs[3], cs[2])]

@case("Liên hệ gần đây: tìm lại cùng người chỉ xuất hiện 1 lần")
def _():
    r = RecentList(5); cs = generate(5, 21)
    for c in (cs[0], cs[1], cs[0], cs[0]):
        r.touch(c)
    return len(r.items()) == 2 and r.items()[0] is cs[0]

@case("Hoàn tác xóa 3 lần; lần thứ 4 báo không còn")
def _():
    for lab in STRUCTS:
        s = Service(lab); cs = generate(100, 22); s.load(cs)
        for c in cs[:3]:
            s.delete(c.name, c.phone)
        if len(s.book) != 97 or not all(s.undo()[0] for _ in range(3)) or len(s.book) != 100 or s.undo()[0]:
            return False
    return True

@case("Hoàn tác bị từ chối khi khóa đã được dùng lại")
def _():
    s = Service(); s.add("An Test", "0912345670"); s.delete("An Test", "0912345670"); s.add("An Test", "0912345670")
    return s.undo()[0] is False and len(s.book) == 1

@case("Gộp trùng số: giữ tên đứng đầu, ghi chú chứa tên còn lại")
def _():
    for lab in STRUCTS:
        s = Service(lab)
        for n, p in (("Vũ Cẩn", "0911111111"), ("An Bình", "0911111111"), ("Mai Lan", "0911111111"), ("Hà Nam", "0922222222")):
            s.add(n, p)
        s.merge_duplicates()
        keeper = s.book.find_by_phone("0911111111")
        if len(s.book) != 2 or len(keeper) != 1 or keeper[0].name != "An Bình" or "Mai Lan" not in keeper[0].note:
            return False
    return True

@case("Gộp trùng số rồi hoàn tác: khôi phục đủ dữ liệu và ghi chú")
def _():
    s = Service(BST.label); cs = generate(500, 23); s.load(cs)
    before = sorted(keys(s.book.items()))
    s.merge_duplicates(); s.undo()
    return sorted(keys(s.book.items())) == before and all(c.note == "" for c in s.book.items())

@case("Đổi cấu trúc giữ nguyên dữ liệu, BST không suy biến")
def _():
    s = Service(); s.load(generate(3000, 25)); ref = keys(s.book.items())
    for lab in (LinkedList.label, BST.label, SortedArray.label):
        s.switch(lab)
        if keys(s.book.items()) != ref or (lab == BST.label and s.book.height() > 60):
            return False
    return True


# ---------------------------------------------------------------- CSV, dữ liệu mẫu
@case("Ghi rồi đọc lại CSV 500 liên hệ")
def _():
    cs = generate(500, 24)
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "x.csv"); write_csv(p, cs); back, errs = read_csv(p)
    return keys(back) == keys(cs) and errs == []

@case("CSV có dòng sai: bỏ qua và báo số dòng")
def _():
    text = "name,phone,group\nAn,0912345678,Bạn bè\nChỉ có tên\nCường,12345,Khác\nDũng,0912345680,Người lạ\nEm,0912345681,Gia đình\n"
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "bad.csv")
        with open(p, "w", encoding="utf-8") as f:
            f.write(text)
        back, errs = read_csv(p)
    return len(back) == 2 and [e[0] for e in errs] == [3, 4, 5]

@case("Sinh dữ liệu: cùng seed cho cùng kết quả, seed khác cho kết quả khác")
def _(): return keys(generate(1000, 2026)) == keys(generate(1000, 2026)) != keys(generate(1000, 2027))


if __name__ == "__main__":
    fails = 0
    for i, (name, fn) in enumerate(CASES, 1):
        try:
            ok = bool(fn())
        except Exception as e:                       # lỗi bất ngờ cũng tính là trượt
            ok, name = False, "%s [NGOẠI LỆ %s: %s]" % (name, type(e).__name__, e)
        fails += not ok
        print("TC%02d  %-6s %s" % (i, "ĐẠT" if ok else "TRƯỢT", name))
    print("\nTổng: %d ca, đạt %d, trượt %d" % (len(CASES), len(CASES) - fails, fails))
    raise SystemExit(1 if fails else 0)

"""Thực nghiệm so sánh ba cấu trúc: thời gian tìm/thêm/xóa theo n, chiều cao BST.
Chạy:  python benchmark.py          (n = 1.000, 2.000, 4.000 ... 64.000 và 100.000 – theo yêu cầu đề bài, mất 1–3 phút)
       python benchmark.py nhanh    (chỉ n = 1.000 ... 16.000, vài giây, để thử)
Nếu có matplotlib thì vẽ biểu đồ vào thư mục charts/ (cột nhóm, log-log, chiều cao BST)."""
import gc
import os
import random
import sys
import time

from bst import BST
from common import generate, merge_sort
from linked_list import LinkedList
from sorted_array import SortedArray

STRUCTS = [(SortedArray.label, SortedArray), (LinkedList.label, LinkedList), (BST.label, BST)]
OPS = ["Tìm theo tên", "Thêm", "Xóa"]


def _timed(fn):
    gc.collect(); gc.disable()
    t0 = time.perf_counter()
    fn()
    dt = time.perf_counter() - t0
    gc.enable()
    return dt


def run(ns, m=30, reps=5, seed=2026, progress=None):
    """Trả về res[thao tác][cấu trúc][n] = micro-giây cho MỘT thao tác (lấy giá trị nhỏ nhất của `reps` lần đo)."""
    res = {op: {lab: {} for lab, _ in STRUCTS} for op in OPS}
    for n in ns:
        data = generate(n + m, seed)
        base, extra = data[:n], data[n:]
        targets = random.Random(n).sample(base, m)            # cùng bộ liên hệ cho cả ba cấu trúc
        for lab, cls in STRUCTS:
            if progress:
                progress("%s, n=%d" % (lab, n))
            book = cls(); book.load(base)
            res["Tìm theo tên"][lab][n] = min(_timed(lambda: [book.find_by_name(c.name) for c in targets])
                                              for _ in range(reps)) / m * 1e6
            add_t, del_t = [], []
            for _ in range(reps):
                add_t.append(_timed(lambda: [book.add(c) for c in extra]))
                for c in extra:                                # trả cấu trúc về n phần tử (không tính giờ)
                    book.remove(c.name, c.phone)
                fresh = cls(); fresh.load(base)                # xóa: dựng cấu trúc mới mỗi lần để vị trí không bị lệch
                del_t.append(_timed(lambda: [fresh.remove(c.name, c.phone) for c in targets]))
            res["Thêm"][lab][n] = min(add_t) / m * 1e6
            res["Xóa"][lab][n] = min(del_t) / m * 1e6
    return res


def bst_height(ns_random, ns_sorted, seed=2026):
    """Chiều cao BST khi nạp ngẫu nhiên và khi nạp theo thứ tự chữ cái."""
    rand, srt = {}, {}
    for n in ns_random:
        b = BST(); b.load(generate(n, seed)); rand[n] = b.height()
    for n in ns_sorted:
        b = BST(); b.load(merge_sort(generate(n, seed))); srt[n] = b.height()
    return rand, srt


def print_table(res):
    ns = sorted(next(iter(res[OPS[0]].values())))
    for op in OPS:
        print("\n%s (µs/lần)" % op)
        print("%-20s" % "n" + "".join("%12d" % n for n in ns))
        for lab, _ in STRUCTS:
            print("%-20s" % lab + "".join("%12.2f" % res[op][lab][n] for n in ns))


def plot(res, rand, srt, folder=os.path.join(os.path.dirname(os.path.abspath(__file__)), "charts")):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("\nCHƯA VẼ ĐƯỢC BIỂU ĐỒ vì Python đang chạy chưa có matplotlib.")
        print("Python đang dùng:", sys.executable)
        print('Hãy cài bằng đúng Python này:  "%s" -m pip install matplotlib' % sys.executable)
        return
    os.makedirs(folder, exist_ok=True)
    colors = {"Mảng sắp xếp": "#2E86C1", "Danh sách móc nối": "#E67E22", "BST": "#27AE60"}
    ns = sorted(res[OPS[0]][STRUCTS[0][0]])
    for op, name in zip(OPS, ["tim_theo_ten", "them", "xoa"]):             # biểu đồ cột nhóm
        fig, ax = plt.subplots(figsize=(7, 4))
        for i, (lab, _) in enumerate(STRUCTS):
            ax.bar([k + (i - 1) * 0.27 for k in range(len(ns))], [res[op][lab][n] for n in ns], 0.27, label=lab, color=colors[lab])
        ax.set_yscale("log"); ax.set_xticks(range(len(ns))); ax.set_xticklabels(ns)
        ax.set_xlabel("Số liên hệ n"); ax.set_ylabel("Thời gian mỗi thao tác (µs, thang log)"); ax.set_title(op); ax.legend()
        fig.savefig("%s/%s.png" % (folder, name), dpi=150, bbox_inches="tight"); plt.close(fig)
    fig, ax = plt.subplots(figsize=(6, 4))                                  # log-log thời gian thêm
    for lab, _ in STRUCTS:
        ax.plot(ns, [res["Thêm"][lab][n] for n in ns], "o-", label=lab, color=colors[lab])
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlabel("n (log)"); ax.set_ylabel("Thời gian thêm (µs, log)")
    ax.set_title("Thời gian thêm theo n (log-log)"); ax.legend()
    fig.savefig(folder + "/them_loglog.png", dpi=150, bbox_inches="tight"); plt.close(fig)
    fig, ax = plt.subplots(figsize=(6, 4))                                  # chiều cao BST
    ax.plot(list(rand), list(rand.values()), "o-", color="#27AE60", label="Nạp ngẫu nhiên")
    ax.plot(list(srt), list(srt.values()), "s-", color="#C0392B", label="Nạp theo thứ tự chữ cái")
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlabel("n (log)"); ax.set_ylabel("Chiều cao BST (log)")
    ax.set_title("Chiều cao BST theo thứ tự nạp"); ax.legend()
    fig.savefig(folder + "/chieu_cao_bst.png", dpi=150, bbox_inches="tight"); plt.close(fig)
    print("\nĐã vẽ 5 biểu đồ vào thư mục:", folder)
    if sys.platform == "win32":
        os.startfile(folder)                     # tự mở thư mục chứa ảnh trên Windows


if __name__ == "__main__":
    quick = len(sys.argv) > 1 and sys.argv[1] == "nhanh"
    ns = [1000, 2000, 4000, 8000, 16000] if quick else [1000, 2000, 4000, 8000, 16000, 32000, 64000, 100000]
    print("Đo với n =", ns, "(mỗi điểm lặp 5 lần, lấy giá trị nhỏ nhất)")
    res = run(ns, progress=lambda s: print("  đo", s, file=sys.stderr))
    # BST nạp ngẫu nhiên đo đến 100.000; nạp theo thứ tự chữ cái tốn O(n^2) nên chỉ đo đến 8.000
    rand, srt = bst_height(ns, [250, 500, 1000, 2000, 4000, 8000])
    print_table(res)
    print("\nChiều cao BST nạp ngẫu nhiên:", rand)
    print("Chiều cao BST nạp theo chữ cái:", srt)
    plot(res, rand, srt)

"Giao diện tkinter. Chạy:  python app.py"
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from common import GROUPS, generate
from service import STRUCTS, Service

MODES = {"Tự nhận dạng (tên / số)": "auto", "Theo tên": "name", "Theo số điện thoại": "phone", "Theo tiền tố tên": "prefix"}
MAX_ROWS = 1000


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Danh bạ điện thoại")
        self.geometry("1050x640")
        self.svc = Service()
        self.svc.load(generate(1000))
        self.build()
        self.show_all("Đã nạp 1.000 liên hệ mẫu (seed 2026)")

    # ---------------------------------------------------------------- dựng giao diện
    def build(self):
        top = ttk.Frame(self, padding=6); top.pack(fill="x")
        ttk.Label(top, text="Cấu trúc:").pack(side="left")
        self.cb = ttk.Combobox(top, state="readonly", width=24, values=list(STRUCTS)); self.cb.set(self.svc.label)
        self.cb.pack(side="left", padx=4); self.cb.bind("<<ComboboxSelected>>", self.on_switch)
        self.sp_n = ttk.Spinbox(top, from_=1000, to=100000, increment=1000, width=8); self.sp_n.set(10000)
        ttk.Button(top, text="Sinh dữ liệu n =", command=self.on_generate).pack(side="left", padx=(14, 2))
        self.sp_n.pack(side="left")
        for text, cmd in (("Nạp CSV", self.on_import), ("Lưu CSV", self.on_export)):
            ttk.Button(top, text=text, command=cmd).pack(side="left", padx=3)
        self.lbl_count = ttk.Label(top, font=("TkDefaultFont", 10, "bold")); self.lbl_count.pack(side="right")

        sf = ttk.LabelFrame(self, text="Tìm kiếm", padding=6); sf.pack(fill="x", padx=6)
        self.ent_q = ttk.Entry(sf, width=30); self.ent_q.pack(side="left"); self.ent_q.bind("<Return>", lambda e: self.on_search())
        self.cb_mode = ttk.Combobox(sf, state="readonly", width=22, values=list(MODES)); self.cb_mode.current(0)
        self.cb_mode.pack(side="left", padx=6)
        ttk.Button(sf, text="Tìm", command=self.on_search).pack(side="left")
        ttk.Button(sf, text="Hiện toàn bộ (A–Z)", command=lambda: self.show_all("")).pack(side="left", padx=6)

        mid = ttk.Frame(self); mid.pack(fill="both", expand=True, padx=6, pady=6)
        cols = ("stt", "name", "phone", "group", "note")
        self.tree = ttk.Treeview(mid, columns=cols, show="headings", selectmode="browse")
        for c, t, w in zip(cols, ("STT", "Họ và tên", "Số điện thoại", "Nhóm", "Ghi chú"), (50, 220, 120, 100, 240)):
            self.tree.heading(c, text=t); self.tree.column(c, width=w, anchor="center" if c in ("stt", "phone") else "w")
        sb = ttk.Scrollbar(mid, command=self.tree.yview); self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True); sb.pack(side="left", fill="y")
        rf = ttk.LabelFrame(mid, text="Liên hệ gần đây (k)", padding=6); rf.pack(side="left", fill="y", padx=(8, 0))
        self.sp_k = ttk.Spinbox(rf, from_=1, to=30, width=5, command=self.on_k); self.sp_k.set(self.svc.recent.k); self.sp_k.pack()
        self.lst = tk.Listbox(rf, width=30, height=18); self.lst.pack(fill="y", expand=True, pady=4)

        ef = ttk.LabelFrame(self, text="Thêm / Xóa / Hoàn tác / Gộp", padding=6); ef.pack(fill="x", padx=6)
        ttk.Label(ef, text="Tên:").pack(side="left"); self.ent_name = ttk.Entry(ef, width=24); self.ent_name.pack(side="left", padx=3)
        ttk.Label(ef, text="SĐT:").pack(side="left"); self.ent_phone = ttk.Entry(ef, width=14); self.ent_phone.pack(side="left", padx=3)
        self.cb_group = ttk.Combobox(ef, state="readonly", width=11, values=GROUPS); self.cb_group.set("Khác"); self.cb_group.pack(side="left", padx=3)
        for text, cmd in (("Thêm", self.on_add), ("Xóa dòng chọn", self.on_delete), ("Hoàn tác", self.on_undo), ("Gộp trùng số", self.on_merge)):
            ttk.Button(ef, text=text, command=cmd).pack(side="left", padx=3)
        self.status = tk.StringVar()
        ttk.Label(self, textvariable=self.status, relief="sunken", anchor="w", padding=4).pack(fill="x", side="bottom")

    # ---------------------------------------------------------------- hiển thị
    def fill(self, contacts, note=""):
        self.tree.delete(*self.tree.get_children())
        for i, c in enumerate(contacts[:MAX_ROWS], 1):
            self.tree.insert("", "end", values=(i, c.name, c.phone, c.group, c.note))
        extra = " (hiển thị %d/%d dòng đầu)" % (MAX_ROWS, len(contacts)) if len(contacts) > MAX_ROWS else ""
        self.msg((note + " – " if note else "") + "%d liên hệ%s" % (len(contacts), extra))

    def show_all(self, note):
        self.refresh()
        self.fill(self.svc.book.items(), note)

    def refresh(self):
        self.lbl_count.config(text="%d liên hệ" % len(self.svc.book))
        self.lst.delete(0, "end")
        for c in self.svc.recent.items():
            self.lst.insert("end", "%s – %s" % (c.name, c.phone))

    def msg(self, text):
        self.status.set("[%s] %s" % (self.svc.label, text))

    # ---------------------------------------------------------------- sự kiện
    def on_switch(self, _=None):
        self.svc.switch(self.cb.get()); self.show_all("Đã đổi cấu trúc")

    def on_generate(self):
        try:
            n = int(self.sp_n.get())
            assert 1 <= n <= 100000
        except (ValueError, AssertionError):
            return messagebox.showerror("Sai dữ liệu", "n phải là số nguyên từ 1 đến 100000")
        self.svc.load(generate(n)); self.show_all("Đã sinh %d liên hệ (seed 2026)" % n)

    def on_import(self):
        path = filedialog.askopenfilename(filetypes=[("CSV", "*.csv")])
        if path:
            n, errors = self.svc.import_csv(path)
            self.show_all("Nạp %d liên hệ, %d dòng lỗi" % (n, len(errors)))
            if errors:
                messagebox.showwarning("Dòng sai định dạng", "\n".join("Dòng %d: %s" % e for e in errors[:15]))

    def on_export(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")])
        if path:
            self.svc.export_csv(path); self.msg("Đã lưu " + path)

    def on_search(self):
        ok, text, found = self.svc.search(self.ent_q.get(), MODES[self.cb_mode.get()])
        self.refresh(); self.fill(found if ok else [], text)

    def on_add(self):
        ok, text = self.svc.add(self.ent_name.get(), self.ent_phone.get(), self.cb_group.get())
        if ok:
            self.ent_name.delete(0, "end"); self.ent_phone.delete(0, "end")
        self.show_all(text)

    def on_delete(self):
        sel = self.tree.selection()
        if not sel:
            return messagebox.showinfo("Chưa chọn", "Hãy chọn một dòng trong bảng")
        name, phone = self.tree.item(sel[0], "values")[1:3]
        ok, text = self.svc.delete(name, "0" + str(phone).lstrip("0"))   # Treeview có thể làm mất số 0 đầu
        self.show_all(text)

    def on_undo(self):
        self.show_all(self.svc.undo()[1])

    def on_merge(self):
        self.show_all(self.svc.merge_duplicates()[1])

    def on_k(self):
        try:
            self.svc.recent.set_k(int(self.sp_k.get())); self.refresh()
        except ValueError:
            pass


if __name__ == "__main__":
    App().mainloop()

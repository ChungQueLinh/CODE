"""PHƯƠNG PHÁP 3 – CÂY NHỊ PHÂN TÌM KIẾM (BST, không tự cân bằng).
Thêm/xóa bằng vòng lặp; duyệt trung thứ tự, tìm theo tên và liệt kê theo tiền tố cài ĐỆ QUY."""
import sys
# MỤC 4 – PHÂN TÍCH ĐỘ PHỨC TẠP (n = số liên hệ, h = chiều cao cây, k = số kết quả)
#   Thao tác          Tốt nhất        Trung bình        Xấu nhất
#   Tìm theo tên      O(1 + k)        O(log n + k)      O(n)            (cây suy biến khi nạp theo thứ tự chữ cái: h = n)
#   Thêm              O(1)            O(log n)          O(n)
#   Xóa               O(1)            O(log n)          O(n)
#   Tìm theo số       O(n)            O(n)              O(n)            (duyệt hết cây)
#   In theo chữ cái   O(n)            O(n)              O(n)            (duyệt trung thứ tự đệ quy, T(n)=T(k)+T(n-k-1)+O(1))
#   Tiền tố           O(h + k)        O(log n + k)      O(n)
#   Bộ nhớ: O(n) – mỗi nút có dữ liệu + 2 con trỏ; đệ quy dùng O(h) ngăn xếp
from common import base_key, make_key, norm_phone, merge_sort

sys.setrecursionlimit(max(sys.getrecursionlimit(), 20000))   # BST suy biến sâu hàng nghìn mức vẫn duyệt được


class BNode:
    def __init__(self, data):
        self.data, self.left, self.right = data, None, None


class BST:
    label = "BST"

    def __init__(self):
        self.root, self.n = None, 0

    def __len__(self):
        return self.n

    def add(self, c):
        node = BNode(c)
        if self.root is None:
            self.root, self.n = node, 1
            return True
        cur = self.root
        while True:
            if c.key < cur.data.key:
                if cur.left is None:
                    cur.left = node; break
                cur = cur.left
            elif c.key > cur.data.key:
                if cur.right is None:
                    cur.right = node; break
                cur = cur.right
            else:
                return False                          # trùng khóa
        self.n += 1
        return True

    def remove(self, name, phone):
        key = make_key(name, phone)
        parent, cur = None, self.root
        while cur is not None and cur.data.key != key:
            parent, cur = cur, (cur.left if key < cur.data.key else cur.right)
        if cur is None:
            return None
        removed = cur.data
        if cur.left and cur.right:                    # 2 con: thay bằng nút kế vị (nhỏ nhất bên phải)
            sp, s = cur, cur.right
            while s.left:
                sp, s = s, s.left
            cur.data = s.data
            if sp is cur:
                sp.right = s.right
            else:
                sp.left = s.right
        else:                                         # lá hoặc 1 con
            child = cur.left or cur.right
            if parent is None:
                self.root = child
            elif parent.left is cur:
                parent.left = child
            else:
                parent.right = child
        self.n -= 1
        return removed

    # ---------------------------------------------------------------- các hàm đệ quy
    def find_by_name(self, name):
        out = []
        _find(self.root, base_key(name), out)
        return out

    def prefix(self, text):
        out = []
        _prefix(self.root, base_key(text), out)
        return out

    def items(self):
        out = []
        _inorder(self.root, out)
        return out

    def find_by_phone(self, phone):
        p, out, stack = norm_phone(phone), [], [self.root] if self.root else []
        while stack:                                  # BST sắp theo tên nên phải duyệt hết: O(n)
            node = stack.pop()
            if node.data.phone == p:
                out.append(node.data)
            stack += [x for x in (node.left, node.right) if x]
        return merge_sort(out)

    def height(self):
        best, stack = 0, [(self.root, 1)] if self.root else []
        while stack:
            node, d = stack.pop()
            best = max(best, d)
            stack += [(x, d + 1) for x in (node.left, node.right) if x]
        return best

    def load(self, contacts):
        """Thêm lần lượt theo đúng thứ tự đầu vào (thứ tự này quyết định chiều cao cây)."""
        for c in contacts:
            self.add(c)


def _inorder(node, out):
    """Trái -> nút -> phải. Cơ sở: nút rỗng."""
    if node is None:
        return
    _inorder(node.left, out)
    out.append(node.data)
    _inorder(node.right, out)


def _find(node, b, out):
    """Mọi nút có tên (không dấu) đúng bằng b, theo thứ tự tăng."""
    if node is None:
        return
    nb = node.data.key[0]
    if b <= nb:
        _find(node.left, b, out)
    if nb == b:
        out.append(node.data)
    if b >= nb:
        _find(node.right, b, out)


def _prefix(node, pb, out):
    """Mọi nút có tên bắt đầu bằng pb; cắt nhánh không thể khớp."""
    if node is None:
        return
    nb = node.data.key[0]
    if nb >= pb:
        _prefix(node.left, pb, out)
    if nb.startswith(pb):
        out.append(node.data)
    if nb < pb or nb.startswith(pb):
        _prefix(node.right, pb, out)

from PyQt5 import QtWidgets as qw
from PyQt5.QtCore import Qt
from db_helper import DB

class ItemDialog(qw.QDialog):
    def __init__(self, parent=None, name="", price=0.0, inventory=0):
        super().__init__(parent)
        self.setWindowTitle("과일 항목")
        form = qw.QFormLayout(self)

        self.ed_name = qw.QLineEdit(name)

        self.sp_price = qw.QDoubleSpinBox()
        self.sp_price.setDecimals(0)
        self.sp_price.setRange(0, 1_000_000)
        self.sp_price.setSingleStep(100)
        self.sp_price.setSuffix(" 원")
        self.sp_price.setValue(float(price))

        self.sp_inv = qw.QSpinBox()
        self.sp_inv.setRange(0, 10_000_000)
        self.sp_inv.setValue(int(inventory))

        form.addRow("이름", self.ed_name)
        form.addRow("가격", self.sp_price)
        form.addRow("수량", self.sp_inv)

        btns = qw.QDialogButtonBox(qw.QDialogButtonBox.Save | qw.QDialogButtonBox.Cancel)
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        form.addRow(btns)

    def values(self):
        # (name, price, inventory) 순서 유지
        return (self.ed_name.text().strip(),
                float(self.sp_price.value()),
                int(self.sp_inv.value()))

class InventoryWindow(qw.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("과일 재고 관리")
        self.db = DB()

        c = qw.QWidget(); self.setCentralWidget(c)
        v = qw.QVBoxLayout(c)

        # 상단: 검색 + 버튼
        top = qw.QHBoxLayout()
        self.ed_search = qw.QLineEdit()
        self.ed_search.setPlaceholderText("과일 이름 검색…")
        b_add = qw.QPushButton("추가")
        b_edit = qw.QPushButton("수정")
        b_del = qw.QPushButton("삭제")
        b_ref = qw.QPushButton("새로고침")
        top.addWidget(self.ed_search, 1)
        for b in (b_add, b_edit, b_del, b_ref):
            top.addWidget(b)
        v.addLayout(top)

        # 표
        self.tbl = qw.QTableWidget(0, 4)
        self.tbl.setHorizontalHeaderLabels(["ID", "이름", "가격", "수량"])
        self.tbl.setSelectionBehavior(qw.QAbstractItemView.SelectRows)
        self.tbl.setEditTriggers(qw.QAbstractItemView.NoEditTriggers)
        self.tbl.horizontalHeader().setStretchLastSection(True)
        v.addWidget(self.tbl)

        # 이벤트
        self.ed_search.textChanged.connect(self.load)
        b_ref.clicked.connect(self.load)
        b_add.clicked.connect(self.on_add)
        b_edit.clicked.connect(self.on_edit)
        b_del.clicked.connect(self.on_del)

        self.resize(500, 420)
        self.load()
        
        # ★ 창 기본 크기/최소 크기 설정
        self.setMinimumSize(400, 300)
        self.resize(100, 200)

    def current_row_id(self):
        r = self.tbl.currentRow()
        return None if r < 0 else int(self.tbl.item(r, 0).text())

    def load(self):
        try:
            rows = self.db.fetch_items(self.ed_search.text())
        except Exception as e:
            qw.QMessageBox.critical(self, "DB 오류", str(e)); return

        self.tbl.setRowCount(0)
        # rows: (id, name, price, inventory)
        for r, (iid, name, price, inv) in enumerate(rows):
            self.tbl.insertRow(r)
            self.tbl.setItem(r, 0, qw.QTableWidgetItem(str(iid)))          # ID
            self.tbl.setItem(r, 1, qw.QTableWidgetItem(name))              # 이름
            price_text = "" if price is None else str(int(float(price)))    # 가격
            self.tbl.setItem(r, 2, qw.QTableWidgetItem(price_text))
            self.tbl.setItem(r, 3, qw.QTableWidgetItem(str(inv)))          # 수량
        self.tbl.resizeColumnsToContents()

    def on_add(self):
        dlg = ItemDialog(self)
        if dlg.exec_() == qw.QDialog.Accepted:
            name, price, inv = dlg.values()
            if not name:
                qw.QMessageBox.warning(self, "알림", "이름은 필수입니다."); return
            try:
                self.db.insert_item(name, price, inv)
                self.load()
            except Exception as e:
                qw.QMessageBox.warning(self, "추가 실패", str(e))

    def on_edit(self):
        iid = self.current_row_id()
        if iid is None:
            qw.QMessageBox.information(self, "알림", "수정할 행을 선택하세요."); return
        r = self.tbl.currentRow()
        cur_name  = self.tbl.item(r, 1).text()
        cur_price = int(float(self.tbl.item(r, 2).text() or 0))
        cur_inv   = int(self.tbl.item(r, 3).text() or 0)

        dlg = ItemDialog(self, cur_name, cur_price, cur_inv)
        if dlg.exec_() == qw.QDialog.Accepted:
            name, price, inv = dlg.values()
            if not name:
                qw.QMessageBox.warning(self, "알림", "이름은 필수입니다."); return
            try:
                self.db.update_item(iid, name, price, inv)
                self.load()
            except Exception as e:
                qw.QMessageBox.warning(self, "수정 실패", str(e))

    def on_del(self):
        iid = self.current_row_id()
        if iid is None:
            qw.QMessageBox.information(self, "알림", "삭제할 행을 선택하세요."); return
        if qw.QMessageBox.question(
            self, "확인", "정말 삭제할까요?",
            qw.QMessageBox.Yes | qw.QMessageBox.No
        ) != qw.QMessageBox.Yes:
            return
        try:
            affected = self.db.delete_item(iid)
            if affected == 0:
                qw.QMessageBox.warning(self, "알림", "이미 삭제되었거나 존재하지 않습니다.")
            self.load()
        except Exception as e:
            qw.QMessageBox.warning(self, "삭제 실패", str(e))

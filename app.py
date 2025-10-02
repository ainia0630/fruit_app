# app.py
import sys
from PyQt5.QtWidgets import QApplication, QDialog
from inventory_gui import InventoryWindow
from login_dialog import LoginDialog

if __name__ == "__main__":
    app = QApplication(sys.argv)

    # 1) 로그인 먼저
    login = LoginDialog()
    if login.exec_() == QDialog.Accepted:
        # 2) 승인되면 재고관리창 띄우기
        w = InventoryWindow()
        # (원하면 고정 크기/초기 크기 지정)
        # w.setMinimumSize(720, 420)
        # w.resize(900, 560)
        w.show()
        sys.exit(app.exec_())
    else:
        # 로그인 취소/실패 → 종료
        sys.exit(0)

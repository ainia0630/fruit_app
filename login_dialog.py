# login_dialog.py
from PyQt5 import QtWidgets as qw
from PyQt5.QtCore import Qt
from db_helper import DB

class RegisterDialog(qw.QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("회원가입")
        form = qw.QFormLayout(self)

        self.ed_user = qw.QLineEdit()
        self.ed_user.setMaxLength(50)
        self.ed_user.setPlaceholderText("아이디")

        self.ed_pass = qw.QLineEdit()
        self.ed_pass.setEchoMode(qw.QLineEdit.Password)
        self.ed_pass.setMaxLength(100)
        self.ed_pass.setPlaceholderText("비밀번호")

        self.ed_pass2 = qw.QLineEdit()
        self.ed_pass2.setEchoMode(qw.QLineEdit.Password)
        self.ed_pass2.setMaxLength(100)
        self.ed_pass2.setPlaceholderText("비밀번호 확인")

        form.addRow("아이디", self.ed_user)
        form.addRow("비밀번호", self.ed_pass)
        form.addRow("비밀번호 확인", self.ed_pass2)

        btns = qw.QDialogButtonBox(qw.QDialogButtonBox.Save | qw.QDialogButtonBox.Cancel)
        btns.accepted.connect(self._try_register)
        btns.rejected.connect(self.reject)
        form.addRow(btns)

        self.db = DB()
        self._new_username = None

    def _try_register(self):
        u = self.ed_user.text().strip()
        p1 = self.ed_pass.text()
        p2 = self.ed_pass2.text()

        if not u or not p1 or not p2:
            qw.QMessageBox.warning(self, "알림", "모든 항목을 입력하세요.")
            return
        if p1 != p2:
            qw.QMessageBox.warning(self, "알림", "비밀번호가 일치하지 않습니다.")
            return
        if len(u) < 3:
            qw.QMessageBox.warning(self, "알림", "아이디는 3자 이상이어야 합니다.")
            return

        user_id = self.db.register_user(u, p1)
        if user_id > 0:
            self._new_username = u
            qw.QMessageBox.information(self, "완료", "회원가입이 완료되었습니다. 이제 로그인하세요.")
            self.accept()
        else:
            qw.QMessageBox.warning(self, "실패", "이미 존재하는 아이디입니다.")

    def new_username(self):
        return self._new_username


class LoginDialog(qw.QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("로그인")
        self.setModal(True)

        form = qw.QFormLayout(self)
        self.ed_user = qw.QLineEdit()
        self.ed_user.setPlaceholderText("아이디")
        self.ed_user.setMaxLength(50)

        self.ed_pass = qw.QLineEdit()
        self.ed_pass.setPlaceholderText("비밀번호")
        self.ed_pass.setEchoMode(qw.QLineEdit.Password)
        self.ed_pass.setMaxLength(100)

        form.addRow("아이디", self.ed_user)
        form.addRow("비밀번호", self.ed_pass)

        # 버튼: 로그인 / 취소 / 회원가입
        btns = qw.QDialogButtonBox()
        btn_login = btns.addButton("로그인", qw.QDialogButtonBox.AcceptRole)
        btn_cancel = btns.addButton("취소", qw.QDialogButtonBox.RejectRole)
        btn_signup = btns.addButton("회원가입", qw.QDialogButtonBox.ActionRole)

        btn_login.clicked.connect(self.try_login)
        btn_cancel.clicked.connect(self.reject)
        btn_signup.clicked.connect(self.open_signup)

        form.addRow(btns)

        # 엔터로 로그인
        self.ed_pass.returnPressed.connect(self.try_login)

        self.db = DB()

    def try_login(self):
        u = self.ed_user.text().strip()
        p = self.ed_pass.text()
        if not u or not p:
            qw.QMessageBox.warning(self, "알림", "아이디와 비밀번호를 입력하세요.")
            return
        try:
            if self.db.verify_user(u, p):
                self.accept()
            else:
                qw.QMessageBox.warning(self, "실패", "아이디 또는 비밀번호가 올바르지 않습니다.")
        except Exception as e:
            qw.QMessageBox.critical(self, "DB 오류", str(e))

    def open_signup(self):
        dlg = RegisterDialog(self)
        if dlg.exec_() == qw.QDialog.Accepted:
            # 가입 성공 시, 아이디를 자동 채워주고 비번 칸에 포커스
            u = dlg.new_username()
            if u:
                self.ed_user.setText(u)
                self.ed_pass.setFocus()


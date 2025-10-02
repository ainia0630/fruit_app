import pymysql
from pymysql.err import IntegrityError

DB_CONFIG = dict(
    host="localhost",
    user="root",
    password="Vnak09rkd!",  # ← 반드시 수정
    database="Fruits",            # ← Fruits (대소문자 동일)
    charset="utf8mb4",
    autocommit=True,
)

class DB:
    def __init__(self, **config):
        self.config = {**DB_CONFIG, **config}

    def connect(self):
        # DictCursor 없이도 컬럼 순서를 쿼리에서 고정해서 안전하게 처리
        return pymysql.connect(**self.config)

    # 목록 조회 (검색어 optional)
    def fetch_items(self, keyword: str = ""):
        # 반드시 이 순서로 반환: (id, name, price, inventory)
        sql = "SELECT id, name, price, inventory FROM items"
        params = []
        if keyword.strip():
            sql += " WHERE name LIKE %s"
            params.append(f"%{keyword.strip()}%")
        sql += " ORDER BY id ASC"
        with self.connect() as conn, conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    # 추가
    def insert_item(self, name: str, price: float, inventory: int):
        sql = "INSERT INTO items (name, price, inventory) VALUES (%s, %s, %s)"
        with self.connect() as conn, conn.cursor() as cur:
            cur.execute(sql, (name, float(price), int(inventory)))
            return cur.lastrowid

    # 수정
    def update_item(self, item_id: int, name: str, price: float, inventory: int):
        sql = "UPDATE items SET name=%s, price=%s, inventory=%s WHERE id=%s"
        with self.connect() as conn, conn.cursor() as cur:
            cur.execute(sql, (name, float(price), int(inventory), int(item_id)))
            return cur.rowcount

    # 삭제
    def delete_item(self, item_id: int):
        sql = "DELETE FROM items WHERE id=%s"
        with self.connect() as conn, conn.cursor() as cur:
            cur.execute(sql, (int(item_id),))
            return cur.rowcount
        
    # db_helper.py 내 DB 클래스에 추가
    def verify_user(self, username: str, password: str) -> bool:
    
        """
        users 테이블에서 (username, password) 일치 여부를 확인.
        테이블이 없으면 생성하고, 비어 있으면 기본 계정(admin/admin123)을 넣어 준다.
        """
        create_sql = """
        CREATE TABLE IF NOT EXISTS users (
        id INT AUTO_INCREMENT PRIMARY KEY,
        username VARCHAR(50) UNIQUE NOT NULL,
        password VARCHAR(100) NOT NULL
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """
        with self.connect() as conn, conn.cursor() as cur:
            # 보장: 테이블 존재
            cur.execute(create_sql)

            # 첫 실행 시 기본 계정 주입(이미 있으면 무시)
            cur.execute("SELECT COUNT(*) FROM users")
            (cnt,) = cur.fetchone()
            if cnt == 0:
                cur.execute(
                "INSERT INTO users (username, password) VALUES (%s, %s)",
                ("admin", "admin123")
                )
                conn.commit()

            # 검증
            cur.execute(
                "SELECT COUNT(*) FROM users WHERE username=%s AND password=%s",
                (username, password)
            )
            (ok,) = cur.fetchone()
            return ok == 1

    # 회원가입    
    def _ensure_users_table(self):
        create_sql = """
        CREATE TABLE IF NOT EXISTS users (
          id INT AUTO_INCREMENT PRIMARY KEY,
          username VARCHAR(50) UNIQUE NOT NULL,
          password VARCHAR(100) NOT NULL
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """
        with self.connect() as conn, conn.cursor() as cur:
            cur.execute(create_sql)
            conn.commit()

    def register_user(self, username: str, password: str) -> int:
        """성공 시 새로 생성된 사용자 id(>0) 반환, 중복이면 0 반환"""
        self._ensure_users_table()
        sql = "INSERT INTO users (username, password) VALUES (%s, %s)"
        with self.connect() as conn, conn.cursor() as cur:
            try:
                cur.execute(sql, (username, password))
                conn.commit()
                return cur.lastrowid  # >0 이면 성공
            except IntegrityError:
                return 0

    def verify_user(self, username: str, password: str) -> bool:
        """아이디/비번 일치하면 True"""
        self._ensure_users_table()
        sql = "SELECT COUNT(*) FROM users WHERE username=%s AND password=%s"
        with self.connect() as conn, conn.cursor() as cur:
            cur.execute(sql, (username, password))
            (cnt,) = cur.fetchone()
            return cnt == 1

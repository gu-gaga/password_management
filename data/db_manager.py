import sqlite3
import os

class DBManager:
    def __init__(self, db_path="data.db"):
        """初始化：连接数据库并确保表已创建"""
        self.connect = sqlite3.connect(db_path,check_same_thread=False)
        self.cursor = self.connect.cursor()
        self.setup_database()

    def setup_database(self):
        """创建项目所需的两张表"""
        # 1. 存放网页密码的表
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS passwords (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                website TEXT NOT NULL,
                username TEXT NOT NULL,
                password_encrypted TEXT NOT NULL
            )
        ''')

        # 2. 存放系统配置参数的表（比如唯一的 Salt）
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS parameter (
                key TEXT PRIMARY KEY,
                value BLOB NOT NULL
            )
        ''')
        self.connect.commit()

    def get_or_create_salt(self):
        """获取唯一的盐值，如果没有则生成并存入"""
        self.cursor.execute("SELECT value FROM parameter WHERE key = 'system_salt'")
        result = self.cursor.fetchone()

        if result:
            return result[0]  # 返回已有的盐
        else:
            # 第一次运行，生成 16 字节随机盐
            new_salt = os.urandom(16)
            self.cursor.execute(
                "INSERT INTO parameter (key, value) VALUES (?, ?)",
                ('system_salt', new_salt)
            )
            self.connect.commit()
            return new_salt

    def save_data(self, website, username, encrypted_password):
        """将加密后的数据写入数据库"""
        self.cursor.execute(
            "INSERT INTO passwords (website, username, password_encrypted) VALUES (?, ?, ?)",
            (website, username, encrypted_password)
        )
        self.connect.commit()

    def list_data(self):
        """获取所有存储的密码记录"""
        self.cursor.execute("SELECT id, website, username, password_encrypted FROM passwords")
        return self.cursor.fetchall()

    def delete_data(self, entry_id):
        """根据 ID 删除指定的密码记录"""
        # 使用 ? 占位符防止 SQL 注入，这是后端开发岗的基本修养
        self.cursor.execute("DELETE FROM passwords WHERE id = ?", (entry_id,))
        self.connect.commit()
        # 检查是否有行被删除（rowcount 可以告诉你是否真的删掉了东西）
        return self.cursor.rowcount > 0

    def update_data(self, real_id, new_encrypted_password):
        """根据 ID 更新加密后的密码内容"""
        try:
            self.cursor.execute(
                "UPDATE passwords SET password_encrypted = ? WHERE id = ?",
                (new_encrypted_password, real_id)
            )
            self.connect.commit()
            return self.cursor.rowcount > 0
        except Exception as e:
            print(f"数据库更新错误: {e}")
            return False

    def get_auth_tag(self):
        """获取加密的认证标签"""
        self.cursor.execute("SELECT value FROM parameter WHERE key = 'auth_tag'")
        result = self.cursor.fetchone()
        return result[0] if result else None

    def save_auth_tag(self, encrypted_tag):
        """保存加密的认证标签（仅在第一次设置密码时调用）"""
        self.cursor.execute(
            "INSERT INTO parameter (key, value) VALUES (?, ?)",
            ('auth_tag', encrypted_tag)
        )
        self.connect.commit()

    def close(self):
        """关闭数据库连接"""
        self.connect.close()
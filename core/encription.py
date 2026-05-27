import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


class CryptoEngine:
    def __init__(self, master_password: str, salt: bytes):
        """
        初始化加密引擎
        :param master_password: 用户输入的主密码（字符串）
        :param salt: 从数据库读取的唯一盐值（字节流）
        """
        # 1. 核心步骤：通过主密码和盐值，派生出真正的 32 字节密钥
        self.derived_key = self.produce_derive_key(master_password, salt)

        # 2. 创建 Fernet 对象，它是我们后续加解密的“工具箱”
        self.cipher = Fernet(self.derived_key)

    def produce_derive_key(self, password: str, salt: bytes) -> bytes:
        """
        内部逻辑：执行 PBKDF2 算法（迭代 10 万次）
        """
        # 定义加密规则
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),  # 使用 SHA256 哈希函数
            length=32,  # 生成 32 字节（256位）的长密钥
            salt=salt,  # 加入盐值，防止彩虹表攻击
            iterations=100000,  # 迭代 100,000 次，让破解变得极慢
        )

        # 执行计算并进行 Base64 编码（Fernet 要求的固定格式）
        raw_key = kdf.derive(password.encode())
        return base64.urlsafe_b64encode(raw_key)

    def encrypt_password(self, plain_password: str) -> str:
        """
        将明文密码变为乱码
        """
        # 将字符串转为字节，加密后，再转回字符串存入数据库
        encrypted_bytes = self.cipher.encrypt(plain_password.encode())
        return encrypted_bytes.decode()

    def decrypt_password(self, encrypted_password: str) -> str:
        """
        将乱码还原为明文密码
        """
        # 将数据库读出的乱码转为字节，解密后，还原为人类可读的字符串
        decrypted_bytes = self.cipher.decrypt(encrypted_password.encode())
        return decrypted_bytes.decode()
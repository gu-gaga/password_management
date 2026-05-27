from flask import Flask, request, jsonify
from flask_cors import CORS  # 处理跨域，允许浏览器插件访问
from data.db_manager import DBManager
from core.encription import CryptoEngine

# 1. 初始化 Flask 应用
app = Flask(__name__)
# 允许所有来源的跨域请求，否则浏览器会拦截插件发往本地 Python 的请求
CORS(app,resources={r"/*": {"origins": "*"}})

# 2. 全局数据库和加密引擎变量（初始化为 None）
db = DBManager()
engine = None

@app.route('/login', methods=['POST'])
def login():
    """
    登录接口：验证主密码并初始化加密引擎
    """
    global engine
    # 获取插件传来的 JSON 数据
    data = request.json
    master_password = data.get('password')

    if not master_password:
        return jsonify({"status": "error", "message": "请输入密码"}), 400

    try:
        salt = db.get_or_create_salt()
        auth_tag = db.get_auth_tag()

        # 初始化引擎（这里会计算 PBKDF2 10万次）
        temp_engine = CryptoEngine(master_password, salt)

        # 校验主密码
        if auth_tag is None:
            # 首次设置
            tag = temp_engine.encrypt_password("VERIFY_ME")
            db.save_auth_tag(tag)
            engine = temp_engine
            return jsonify({"status": "success", "message": "首次启动，主密码设置成功"})
        else:
            # 非首次，尝试解密锚点
            decrypted = temp_engine.decrypt_password(auth_tag)
            if decrypted == "VERIFY_ME":
                engine = temp_engine  # 校验通过，正式保存引擎到内存
                return jsonify({"status": "success", "message": "登录成功"})
            else:
                return jsonify({"status": "error", "message": "主密码错误"}), 401
    except Exception as e:
        return jsonify({"status": "error", "message": "验证失败"}), 401


@app.route('/get_password/<int:item_id>', methods=['GET'])
def get_decrypted_password(item_id):
    # 鉴权：确保主密码已解锁 (engine 不为空)
    if engine is None:
        return jsonify({"message": "请先登录系统"}), 403

    # 查数据用, 用 db.list_data() 遍历一下
    try:
        # 获取原始数据
        raw_data = db.list_data()

        match = None
        for item in raw_data:
            # 兼容性处理：如果 item 是元组，转成字典或者直接用索引
            # 假设你的数据库列顺序是：0:ID, 1:Website, 2:Username, 3:Password
            curr_id = item['id'] if isinstance(item, dict) else item[0]

            if curr_id == item_id:
                match = item
                break

        if match:
            # 获取加密串（如果是元组则取索引3，如果是字典取键名）
            enc_pwd = match['password_encrypted'] if isinstance(match, dict) else match[3]
            decrypted_pwd = engine.decrypt_password(enc_pwd)
            return jsonify({"password": decrypted_pwd}), 200

        return jsonify({"message": "未找到记录"}), 404

    except Exception as e:
        print(f"后端报错: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/list', methods=['GET'])
def list_passwords():
    """
    获取解密后的密码列表接口
    """
    global engine
    if engine is None:
        return jsonify({"status": "error", "message": "请先登录"}), 403

    try:
        records = db.list_data()
        results = []
        for rec in records:
            # rec: (id, website, username, encrypted_pwd)
            decrypted_pwd = engine.decrypt_password(rec[3])
            results.append({
                "id": rec[0],
                "website": rec[1],
                "username": rec[2],
                "password": decrypted_pwd
            })
        return jsonify({"status": "success", "data": results})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route('/add', methods=['POST'])
def add_password():
    global engine
    if engine is None:
        return jsonify({"status": "error", "message": "请先登录"}), 403

    data = request.json
    website = data.get('website')
    username = data.get('username')
    password = data.get('password')

    try:
        # 加密并存入
        encrypted_pwd = engine.encrypt_password(password)
        db.save_data(website, username, encrypted_pwd)
        return jsonify({"status": "success", "message": "存储成功"}), 201
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


# <int:target_id> 告诉 Flask，URL 里的这个位置是一个整数，并存入变量 target_id
@app.route('/delete/<int:target_id>', methods=['DELETE'])
def delete_password(target_id):
    global engine
    if engine is None:
        return jsonify({"status": "error", "message": "请先登录"}), 403

    if db.delete_data(target_id):
        return jsonify({"status": "success", "message": f"ID为{target_id}的记录已删除"})
    return jsonify({"status": "error", "message": "删除失败"}), 400


@app.route('/update/<int:target_id>', methods=['PUT'])
def update_password(target_id):
    global engine
    if engine is None:
        return jsonify({"status": "error", "message": "请先登录"}), 403

    data = request.json
    new_password = data.get('password')

    if not new_password:
        return jsonify({"status": "error", "message": "新密码不能为空"}), 400

    try:
        new_encrypted_pwd = engine.encrypt_password(new_password)
        if db.update_data(target_id, new_encrypted_pwd):
            return jsonify({"status": "success","message": f"ID 为 {target_id} 的密码已更新"})
        else:
            return jsonify({"status": "error", "message": "未找到该记录"}), 404

    except Exception as e:
        # 500 Server Error：数据库挂了或加密算法报错
        return jsonify({"status": "error", "message": f"服务器内部错误: {str(e)}"}), 500

if __name__ == '__main__':
    # 启动 Web 服务器，运行在 5000 端口
    print("Python 密码管理后端已启动：http://127.0.0.1:5000")
    app.run(host='127.0.0.1', port=5000, debug=False)
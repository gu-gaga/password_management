🔐 Password Manager - 仿谷歌密码管理器
一个本地优先、零信任架构的密码管理器，支持自动填充、自动抓取与加密保管三大核心功能。用户只需记忆一个主密码，即可在所有网站上无缝使用。

一、核心特性
1. 本地优先：所有敏感数据加密存储在本地 SQLite 数据库中，云端零信任
2. 单主密码解锁：一个主密码解锁所有网站账户
3. 浏览器插件：支持网页密码抓取与自动填充
4. RESTful API：基于 Flask 提供标准 CRUD 接口
5. 企业级加密：PBKDF2 + Fernet 双引擎，防彩虹表、防篡改
6. 零知识验证：不存储主密码，仅存储验证标签

二、加密与安全设计
1. 密钥派生：PBKDF2
（1）每用户独立 16 字节随机盐
（2）10 万次 HMAC‑SHA256 迭代
（3）派生 32 字节高强度密钥
2. 对称加密：Fernet
（1）基于 AES‑128 与 HMAC‑SHA256 的认证加密
（2）自动检测数据篡改：密文改动即解密失败
3. 主密码零知识验证
（1）不存储主密码的明文或哈希值
（2）存储 Fernet(主密码派生密钥, "VERIFY_ME") 作为验证标签
（3）登录时若能解密匹配，则验证通过

三、数据库设计（SQLite）
1. passwords表：存储网页账户与密码（密文字段为 Fernet Base64 输出）
  字段	    说明
  id	      主键
  url	      网站地址
  username	网站用户名
  password	Fernet加密后的密码
  note	    备注（可选）
2. parameter表：存储系统参数
  字段	      说明
  salt	      每用户独立随机盐（Base64）
  verify_tag	主密码验证标签（Fernet 密文）
✅ 所有数据库操作均使用参数化查询（? 占位符），防御 SQL 注入

四、 API 接口
  方法	  端点	        功能
  POST	  /login	      主密码验证，建立会话
  GET	    /list	        获取所有密码条目（自动解密）
  POST	  /add	        新增密码条目（自动加密）
  PUT	    /update/<id>	更新指定密码
  DELETE	/delete/<id>	删除记录

五、快速使用
1. 克隆项目
  git clone https://github.com/你的用户名/password-manager.git
  cd password-manager
2. 安装依赖
  pip install -r requirements.txt
3. 初始化数据库
  python init_db.py
4. 启动后端
  python api.py
  （服务默认运行在 http://127.0.0.1:5000）
5. 加载浏览器插件
  打开 Chrome/Edge 扩展管理页面
  开启“开发者模式”
  加载 front_end 文件夹作为未打包扩展

六、技术亮点
1. 工程化全链路闭环
  项目覆盖“浏览器插件 → Flask 后端 → 加密引擎 → SQLite”四层，是一个真正可运行的完整成品。
2. 安全性纵深防御
  层级	 防御手段
  加密层	 PBKDF2（防彩虹表）+ Fernet（防篡改）+ 独立盐值
  验证层	 零知识锚定验证（不存主密码）
  传输层	 只允许本地访问（127.0.0.1）
  存储层	 参数化查询防注入 + 全密文存储
3. 跨浏览器兼容
  插件支持 Chrome / Edge 等 Chromium 内核浏览器。

七、对比：Bitwarden / LastPass
特性	    本方案	           Bitwarden / LastPass
加密逻辑	  PBKDF2 + Fernet	 相同
存储位置	  本地 SQLite	     云端
断网可用	  ✅完全可用	     ❌需联网
跨设备同步	❌暂不支持	     ✅支持
零信任模型	✅本地零信任      依赖云端安全

八、后期优化方向
1. 云端部署：加密解密仍在本地完成，保留端到端加密
2. Docker 容器化：一键部署
3. Chrome 商店上架：用户直接安装插件
4. 升级数据库：MySQL/PostgreSQL，支持多用户
5. 管理员角色：控制密码复杂度、格式策略等

九、常见问题
  Q：忘记主密码怎么办？
  A：无法找回，请务必牢记主密码。这是零知识验证机制的设计特性。
  
  Q：数据库文件在哪？
  A：默认在项目根目录下的 data.db，你可以手动备份该文件。
  
  Q：插件无法连接后端？
  A：请确保后端已启动在 5000 端口，且插件配置的后端地址为 http://127.0.0.1:5000。

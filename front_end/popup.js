// 定义后端的基础地址
const API_BASE = "http://127.0.0.1:5000";

// --- 页面加载后的初始化 ---
document.addEventListener('DOMContentLoaded', () => {
    // 绑定登录按钮点击事件
    document.getElementById('login-btn').addEventListener('click', login);
    // 绑定添加按钮点击事件
    document.getElementById('add-btn').addEventListener('click', addRecord);
});

// --- 1. 登录逻辑 (对应 POST /login) ---
async function login() {
    const password = document.getElementById('master-pwd').value;

    try {
        const response = await fetch(`${API_BASE}/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ password: password })
        });

        const result = await response.json();

        if (response.status === 200) {
            // 登录成功：切换界面状态
            document.getElementById('login-section').classList.add('hidden');
            document.getElementById('vault-section').classList.remove('hidden');
            // 紧接着去加载列表
            loadList();
        } else {
            alert("登录失败：" + result.message);
        }
    } catch (error) {
        alert("无法连接到后端服务器，请检查 Python 是否运行");
    }
}

// --- 2. 获取列表并渲染 (对应 GET /list) ---
async function loadList() {
    const response = await fetch(`${API_BASE}/list`);
    const result = await response.json();

    if (response.status === 200) {
        const listContainer = document.getElementById('pwd-list');
        listContainer.innerHTML = ''; // 清空旧列表

        result.data.forEach(item => {
            // 为每条记录创建一个卡片
            const card = document.createElement('div');
            card.className = 'card';
            card.innerHTML = `
                <strong>${item.website}</strong><br>
                用户: ${item.username} | 密码: <span class="pwd">${item.password}</span>
                <span class="btn-del" data-id="${item.id}">[删除]</span>
                <span class="btn-update" data-id="${item.id}">[改密]</span>
            `;
            listContainer.appendChild(card);
        });

        // 绑定删除和修改的点击事件（事件委托八股知识点）
        bindActionButtons();
    }
}

// --- 3. 添加记录 (对应 POST /add) ---
async function addRecord() {
    const website = document.getElementById('new-web').value;
    const username = document.getElementById('new-user').value;
    const password = document.getElementById('new-pwd').value;

    const response = await fetch(`${API_BASE}/add`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ website, username, password })
    });

    const result = await response.json();
    if (response.status === 201) {
        alert("添加成功！");
        loadList(); // 刷新列表
    }
}

// --- 4. 删除逻辑 (对应 DELETE /delete/id) ---
async function deleteRecord(id) {
    if (!confirm("确定要删除吗？")) return;

    const response = await fetch(`${API_BASE}/delete/${id}`, {
        method: 'DELETE'
    });

    if (response.status === 200) {
        loadList(); // 刷新列表
    }
}

// 绑定删除和修改按钮的辅助函数
function bindActionButtons() {
    document.querySelectorAll('.btn-del').forEach(btn => {
        btn.onclick = () => deleteRecord(btn.dataset.id);
    });

    document.querySelectorAll('.btn-update').forEach(btn => {
        btn.onclick = () => {
            const newPwd = prompt("请输入新密码："); // 弹出简单输入框
            if (newPwd) {
                updatePassword(btn.dataset.id, newPwd);
            }
        };
    });
}

// 改密逻辑：对接 PUT 接口
async function updatePassword(id, newPwd) {
    try {
        const response = await fetch(`${API_BASE}/update/${id}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ password: newPwd })
        });

        const result = await response.json();

        if (response.ok) {
            alert("修改成功！");
            loadList(); // 重新加载列表，看到新数据
        } else {
            alert("修改失败：" + result.message);
        }
    } catch (error) {
        console.error("改密请求出错:", error);
    }
}
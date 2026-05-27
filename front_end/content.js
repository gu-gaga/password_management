/**
 * 核心黑科技：模拟真实输入
 * 作用：不仅改值，还触发 input/change 事件，骗过 React/Vue 框架
 */
function setInputValue(element, value) {
    if (!element) return;
    element.value = value;
    // 触发一系列事件，确保网页 JS 框架能检测到值变化
    element.dispatchEvent(new Event('input', { bubbles: true }));
    element.dispatchEvent(new Event('change', { bubbles: true }));
    element.dispatchEvent(new Event('blur', { bubbles: true }));
}

/**
 * 自动填充逻辑：将匹配到的数据写入页面
 */
async function fillDataToPage(match) {
    const pwdField = document.querySelector('input[type="password"]');
    const userField = document.querySelector('input[type="text"], input[type="email"], input[name*="user"], input[id*="user"]');

    if (userField && pwdField) {
        console.log("智驭管家：正在填充账号...");
        setInputValue(userField, match.username);

        try {
            // 从后端获取解密后的明文密码
            const pwdResp = await fetch(`http://127.0.0.1:5000/get_password/${match.id}`);
            if (pwdResp.ok) {
                const pwdData = await pwdResp.json();
                setInputValue(pwdField, pwdData.password);
                console.log("智驭管家：自动填充完成");
            }
        } catch (e) {
            console.error("获取明文密码失败:", e);
        }
    }
}

/**
 * 自动填充主入口
 */
async function autoFill() {
    const currentHost = window.location.hostname;
    try {
        const response = await fetch(`http://127.0.0.1:5000/list`);

        if (!response.ok) {
            console.warn("智驭管家：未登录或后端异常，跳过自动填充。");
            return;
        }

        const result = await response.json();

        // 【关键修复】：根据你的后端结构，从 result.data 中提取数组
        const allData = result.data;

        if (!Array.isArray(allData)) {
            console.error("智驭管家：后端返回格式不符合预期", result);
            return;
        }

        // 匹配当前域名的记录
        const match = allData.find(item => currentHost.includes(item.website));

        if (match) {
            console.log("智驭管家：发现匹配记录，准备填充...");
            fillDataToPage(match);
        }
    } catch (e) {
        console.error("智驭管家自动填充出错:", e);
    }
}

// 页面加载完成后 500ms 执行填充
window.addEventListener('load', () => setTimeout(autoFill, 500));

/**
 * 自动抓取逻辑：识别登录并比对数据库
 */
async function autoCapture() {
    const passwords = document.querySelectorAll('input[type="password"]');

    for (const pwdField of passwords) {
        if (pwdField.value.length > 0) {
            const parentForm = pwdField.closest('form') || pwdField.parentElement;
            const userField = parentForm.querySelector('input[type="text"], input[type="email"], input[name*="user"], input[id*="user"]');

            if (userField && userField.value) {
                const currentData = {
                    website: window.location.hostname,
                    username: userField.value,
                    password: pwdField.value
                };

                try {
                    const response = await fetch(`http://127.0.0.1:5000/list`);
                    const result = await response.json();
                    const allData = result.data; // 【同步修复】

                    if (!Array.isArray(allData)) return;

                    // 寻找是否存在相同的 网址 + 用户名
                    const existingEntry = allData.find(item =>
                        item.website.includes(currentData.website) &&
                        item.username === currentData.username
                    );

                    if (existingEntry) {
                        const pwdResp = await fetch(`http://127.0.0.1:5000/get_password/${existingEntry.id}`);
                        const pwdData = await pwdResp.json();

                        if (pwdData.password === currentData.password) {
                            console.log("智驭管家：记录已存在且一致，不再弹窗。");
                            return;
                        } else {
                            if (confirm(`智驭管家提醒：\n检测到 ${currentData.username} 的密码已变更，是否更新数据库中的记录？`)) {
                                updateToBackend(existingEntry.id, currentData.password);
                            }
                            return;
                        }
                    }

                    // 新账号保存
                    const msg = `智驭管家检测到登录：\n\n网址：${currentData.website}\n用户名：${currentData.username}\n密码：${currentData.password}\n\n是否保存？`;
                    if (confirm(msg)) {
                        saveToBackend(currentData);
                    }

                } catch (err) {
                    console.error("比对过程中出错:", err);
                }
            }
        }
    }
}

/**
 * 后端交互：更新与保存
 */
async function updateToBackend(id, newPassword) {
    try {
        const resp = await fetch(`http://127.0.0.1:5000/update/${id}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ password: newPassword })
        });
        if (resp.ok) {
            alert("密码更新成功！");
        }
    } catch (err) {
        console.error("更新失败:", err);
    }
}

async function saveToBackend(data) {
    try {
        const resp = await fetch('http://127.0.0.1:5000/add', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        if (resp.ok) alert("保存成功！");
    } catch (err) {
        console.error("发送失败:", err);
    }
}

/**
 * 事件监听
 */
document.addEventListener('click', (e) => {
    const text = e.target.innerText || e.target.value || "";
    // 增加对“注册”和常见登录词的匹配
    const isLoginBtn = /登录|注册|Register|Login|提交|确定|Sign in/.test(text);
    if (isLoginBtn) setTimeout(autoCapture, 300);
}, true);

document.addEventListener('submit', () => setTimeout(autoCapture, 100));
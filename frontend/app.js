const API_BASE = "http://127.0.0.1:8000";

const input = document.getElementById("expression");
const button = document.getElementById("calculate-btn");
const resultDiv = document.getElementById("result");
const historyList = document.getElementById("history-list");
const clearHistoryBtn = document.getElementById("clear-history-btn");


/* ---------- 历史记录渲染 ---------- */

async function loadHistory() {
    try {
        const response = await fetch(`${API_BASE}/api/history`);
        if (!response.ok) return;
        const data = await response.json();
        renderHistory(data.items);
    } catch (err) {
        // 历史加载失败不打扰用户，控制台留个记录即可
        console.warn("加载历史失败：", err);
    }
}

function renderHistory(items) {
    historyList.innerHTML = "";

    if (!items || items.length === 0) {
        const li = document.createElement("li");
        li.className = "empty";
        li.textContent = "暂无历史记录";
        historyList.appendChild(li);
        return;
    }

    for (const item of items) {
        const li = document.createElement("li");

        const exprSpan = document.createElement("span");
        exprSpan.className = "item-expression";
        exprSpan.textContent = item.expression;

        const resultSpan = document.createElement("span");
        resultSpan.className = "item-result";
        resultSpan.textContent = "= " + item.result;

        li.appendChild(exprSpan);
        li.appendChild(resultSpan);

        // 点击历史项，把表达式填回输入框
        li.addEventListener("click", () => {
            input.value = item.expression;
            input.focus();
        });

        historyList.appendChild(li);
    }
}


/* ---------- 计算 ---------- */

button.addEventListener("click", async () => {
    const expression = input.value.trim();
    resultDiv.classList.remove("error");

    if (!expression) {
        resultDiv.textContent = "请输入表达式";
        resultDiv.classList.add("error");
        return;
    }

    resultDiv.textContent = "计算中…";

    try {
        const response = await fetch(`${API_BASE}/api/calculate`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ expression }),
        });

        const data = await response.json();

        if (!response.ok) {
            resultDiv.textContent = "错误：" + (data.detail || "请求失败");
            resultDiv.classList.add("error");
            return;
        }

        resultDiv.textContent = "结果：" + data.result;
        await loadHistory();
    } catch (err) {
        resultDiv.textContent = "网络错误：" + err.message;
        resultDiv.classList.add("error");
    }
});


/* ---------- 清空历史 ---------- */

clearHistoryBtn.addEventListener("click", async () => {
    try {
        const response = await fetch(`${API_BASE}/api/history`, {
            method: "DELETE",
        });

        if (!response.ok) {
            alert("清空失败，请稍后重试");
            return;
        }

        await loadHistory();
    } catch (err) {
        alert("网络错误：" + err.message);
    }
});


/* ---------- 页面加载时先拉一次历史 ---------- */

loadHistory();
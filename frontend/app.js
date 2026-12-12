const API_BASE = "http://127.0.0.1:8000";

const display = document.getElementById("expression-display");
const resultDiv = document.getElementById("result");
const keypad = document.querySelector(".keypad");
const historyList = document.getElementById("history-list");
const clearHistoryBtn = document.getElementById("clear-history-btn");

/* 当前表达式，用字符串管理，所有输入都改这个变量 */
let expression = "";

/* ---------- 显示同步 ---------- */

function updateDisplay() {
    display.textContent = expression || "0";
}

function setResult(text, type) {
    resultDiv.textContent = text;
    resultDiv.classList.remove("error", "success");
    if (type) resultDiv.classList.add(type);
}

/* ---------- 基础操作 ---------- */

function insertChar(char) {
    expression += char;
    updateDisplay();
}

function backspace() {
    expression = expression.slice(0, -1);
    updateDisplay();
}

function clearAll() {
    expression = "";
    updateDisplay();
    setResult("等待计算");
}

/* ---------- 计算 ---------- */

async function calculate() {
    const expr = expression.trim();
    if (!expr) {
        setResult("请输入表达式", "error");
        return;
    }

    setResult("计算中…");

    try {
        const response = await fetch(`${API_BASE}/api/calculate`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ expression: expr }),
        });

        const data = await response.json();

        if (!response.ok) {
            setResult("错误：" + (data.detail || "请求失败"), "error");
            return;
        }

        setResult("= " + data.result, "success");
        expression = String(data.result);
        updateDisplay();
        await loadHistory();
    } catch (err) {
        setResult("网络错误：" + err.message, "error");
    }
}

/* ---------- 历史记录 ---------- */

async function loadHistory() {
    try {
        const response = await fetch(`${API_BASE}/api/history`);
        if (!response.ok) return;
        const data = await response.json();
        renderHistory(data.items);
    } catch (err) {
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

        li.addEventListener("click", () => {
            expression = item.expression;
            updateDisplay();
            setResult("已载入历史表达式");
        });

        historyList.appendChild(li);
    }
}

async function clearHistory() {
    try {
        const response = await fetch(`${API_BASE}/api/history`, { method: "DELETE" });
        if (!response.ok) {
            alert("清空失败，请稍后重试");
            return;
        }
        await loadHistory();
    } catch (err) {
        alert("网络错误：" + err.message);
    }
}

/* ---------- 按钮点击（事件委托） ---------- */

keypad.addEventListener("click", (event) => {
    const btn = event.target.closest("button.key");
    if (!btn) return;

    const value = btn.dataset.value;
    const action = btn.dataset.action;

    if (value !== undefined) {
        insertChar(value);
    } else if (action === "clear") {
        clearAll();
    } else if (action === "backspace") {
        backspace();
    } else if (action === "calculate") {
        calculate();
    }
});

/* ---------- 键盘输入 ---------- */

const KEY_TO_ACTION = {
    Enter: "calculate",
    "=": "calculate",
    Backspace: "backspace",
    Escape: "clear",
};

document.addEventListener("keydown", (event) => {
    const key = event.key;

    if (/^[0-9.()]$/.test(key) || ["+", "-", "*", "/"].includes(key)) {
        insertChar(key);
        flashKey(key);
        event.preventDefault();
        return;
    }

    const action = KEY_TO_ACTION[key];
    if (!action) return;

    if (action === "calculate") calculate();
    else if (action === "backspace") backspace();
    else if (action === "clear") clearAll();

    flashKey(key);
    event.preventDefault();
});

/* 键盘触发时，给对应按钮加短暂高亮 */
function flashKey(key) {
    let selector = null;

    if (key === "Enter" || key === "=") selector = '[data-action="calculate"]';
    else if (key === "Backspace") selector = '[data-action="backspace"]';
    else if (key === "Escape") selector = '[data-action="clear"]';
    else selector = `[data-value="${key}"]`;

    const btn = keypad.querySelector(selector);
    if (!btn) return;

    btn.classList.add("key-active");
    setTimeout(() => btn.classList.remove("key-active"), 120);
}

/* ---------- 清空历史按钮 ---------- */

clearHistoryBtn.addEventListener("click", clearHistory);

/* ---------- 初始化 ---------- */

updateDisplay();
loadHistory();
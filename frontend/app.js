/*
const：声明一个不能重新赋值的变量。API_BASE 绑定到那个字符串后，不能再 API_BASE = "别的"，否则报错。
let：声明一个可以重新赋值的变量。expression 后面会不断被改（expression += "7"、expression = ""），所以用 let。
------拿到页面元素--------------------
document：浏览器提供的全局对象，代表整个页面。
getElementById("xxx")：按 id 找元素。对应 HTML 里的 id="expression-display"。
querySelector(".keypad")：按 CSS 选择器找元素。.keypad 就是选 class="keypad" 的元素。
querySelector 只返回第一个匹配的；要找所有匹配的用 querySelectorAll。
*/

const API_BASE = "http://127.0.0.1:8000";

const display = document.getElementById("expression-display");
const resultDiv = document.getElementById("result");
const keypad = document.querySelector(".keypad");
const historyList = document.getElementById("history-list");
const clearHistoryBtn = document.getElementById("clear-history-btn");

/* 当前表达式，用字符串管理，所有输入都改这个变量 */
let expression = "";

/* ---------- 显示同步 ---------- */
/*
function 函数名(参数) { ... } 是标准写法。
调用：updateDisplay()。
函数体里可以访问外层的 display 和 expression（因为它们在同一个文件、外层作用域）。
JS 里 ""（空字符串）是假值，所以 "" || "0" 返回 "0"；"7+3" || "0" 返回 "7+3"。
这行的意思是“如果 expression 为空，就显示 0，否则显示 expression”。这是 JS 里处理“空值兜底”的惯用写法。
*/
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
    //async 表示“这个函数里有等待操作”，await 表示“在这里等一个异步操作完成，等待时让出 CPU”。
    //fetch 发网络请求需要等，所以 calculate 是 async，fetch 前面加 await。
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
        //() => { ... } 是箭头函数，是 function() { ... } 的简写。() 里放参数，=> 后面是函数体。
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
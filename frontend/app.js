const input = document.getElementById("expression");
const button = document.getElementById("calculate-btn");
const resultDiv = document.getElementById("result");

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
        const response = await fetch("http://127.0.0.1:8000/api/calculate", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({ expression: expression }),
        });

        const data = await response.json();

        if (!response.ok) {
            resultDiv.textContent = "错误：" + (data.detail || "请求失败");
            resultDiv.classList.add("error");
            return;
        }

        resultDiv.textContent = "结果：" + data.result;
    } catch (err) {
        resultDiv.textContent = "网络错误：" + err.message;
        resultDiv.classList.add("error");
    }
});
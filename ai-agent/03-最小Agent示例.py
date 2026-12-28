"""
最小 Agent 示例：不用任何框架，纯标准库，离线可跑。

这里用一个"假模型"模拟大模型的决策，让你先看清 Agent 循环的结构。
接真实模型时，只需要把 fake_llm() 换成真正的 API 调用（见 04-工具调用与RAG.md）。

运行：python3 03-最小Agent示例.py
"""
import json


# ---------- 工具：Agent 的手脚 ----------
def calculator(expression: str) -> str:
    """计算数学表达式。注意：真实项目里不要直接用 eval，这里仅为演示。"""
    allowed = set("0123456789+-*/(). ")
    if not set(expression) <= allowed:
        return "错误：表达式包含不允许的字符"
    try:
        return str(eval(expression))
    except Exception as e:
        return f"错误：{e}"


def get_weather(city: str) -> str:
    """模拟查天气（真实项目换成 HTTP 请求）。"""
    fake_data = {"南京": "晴，7°C", "北京": "多云，-2°C", "上海": "小雨，9°C"}
    return fake_data.get(city, f"没有 {city} 的数据")


TOOLS = {
    "calculator": calculator,
    "get_weather": get_weather,
}

# 工具说明书：真实场景下这份描述会发给大模型，模型靠它决定调哪个工具
TOOL_DESCRIPTIONS = """
可用工具：
- calculator(expression): 计算数学表达式，如 "3* (4+5)"
- get_weather(city): 查询城市天气
回复格式：要么 {"tool": "工具名", "arguments": {...}}，要么 {"final": "最终答案"}
"""


# ---------- 假模型：模拟大模型的"思考" ----------
def fake_llm(messages: list) -> dict:
    """
    真实场景：把 messages 发给大模型 API，解析它返回的 JSON。
    这里用规则模拟：看对话进行到哪一步了。
    """
    last_user = [m for m in messages if m["role"] == "user"][-1]["content"]
    tool_results = [m for m in messages if m["role"] == "tool"]

    if "天气" in last_user and not tool_results:
        return {"tool": "get_weather", "arguments": {"city": "南京"}}
    if "算" in last_user and not tool_results:
        return {"tool": "calculator", "arguments": {"expression": "128 * 46 + 7"}}
    if tool_results:
        return {"final": f"查到了：{tool_results[-1]['content']}"}
    return {"final": "我暂时只能查天气和算数，试试问我南京天气或让我算个数。"}


# ---------- Agent 主循环：核心就这十几行 ----------
def run_agent(question: str, max_steps: int = 5) -> str:
    messages = [
        {"role": "system", "content": "你是一个助手。" + TOOL_DESCRIPTIONS},
        {"role": "user", "content": question},
    ]
    for step in range(max_steps):
        decision = fake_llm(messages)          # 1. 模型思考，决定下一步
        print(f"[第{step + 1}步] 模型决定：{json.dumps(decision, ensure_ascii=False)}")

        if "final" in decision:                 # 2a. 模型认为任务完成
            return decision["final"]

        tool_name = decision["tool"]            # 2b. 模型想调工具 → 我们来执行
        if tool_name not in TOOLS:
            result = f"错误：没有名为 {tool_name} 的工具"
        else:
            result = TOOLS[tool_name](**decision["arguments"])
        print(f"        工具 {tool_name} 返回：{result}")

        # 3. 把工具结果喂回对话，进入下一轮思考
        messages.append({"role": "tool", "content": result})

    return "达到最大步数，任务未完成（防止无限循环的保险丝）"


if __name__ == "__main__":
    for q in ["南京今天天气怎么样？", "帮我算一下 128 乘 46 加 7", "你好"]:
        print(f"\n问题：{q}")
        print(f"回答：{run_agent(q)}")

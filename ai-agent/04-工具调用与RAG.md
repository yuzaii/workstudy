# 接真实大模型 + RAG 入门

## 把假模型换成真 API

大多数大模型服务兼容 OpenAI 格式的接口。核心就一个 HTTP 请求：

```python
import json, urllib.request

def call_llm(messages, api_url, api_key, model):
    body = json.dumps({"model": model, "messages": messages}).encode()
    req = urllib.request.Request(
        api_url,
        data=body,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
    )
    with urllib.request.urlopen(req) as resp:
        data = json.loads(resp.read())
    return data["choices"][0]["message"]["content"]
```

把 `03-最小Agent示例.py` 里的 `fake_llm` 换成：调用上面这个函数 → 把返回文本 `json.loads` 解析成 dict。解析失败时把错误喂回模型让它重答，这是 Agent 开发的日常。

> 公司内网如果有自己的模型服务，问清楚接口地址和格式，替换 `api_url` / `model` 即可，循环结构不用改。

## 原生 Tool Calling

主流模型都支持在请求里直接声明 tools，模型返回结构化的 `tool_calls`，比自己解析 JSON 可靠得多。原理和示例一样，只是格式由 API 规范好。手写一遍 JSON 版再用原生版，你就知道框架在帮你干什么了。

## RAG 最小实现思路

不用一上来就上向量数据库，先理解流程：

1. **切块**：把文档按段落或固定字数切开（每块 300~800 字，块间留一点重叠）
2. **向量化**：调用 embedding 接口把每块转成向量（一串浮点数）
3. **存储**：先用一个列表 + JSON 文件就够练手，量大了再换 FAISS / Chroma / pgvector
4. **检索**：问题转向量，和所有块算余弦相似度，取最像的 top-k
5. **生成**：把检索到的块拼进 prompt：「根据以下资料回答：…… 问题：……」

评估 RAG 效果就看两件事：检索到的块对不对（召回），模型有没有老实基于资料回答（忠实度）。

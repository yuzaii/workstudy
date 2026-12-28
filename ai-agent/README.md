# AI Agent 开发学习包

目标：从零理解 Agent 的工作原理，并能自己写一个能调工具、能查资料的小 Agent。

## 学习顺序

1. `01-路线图.md` — 整体地图和 4 周计划，先看这个
2. `02-核心概念.md` — LLM、Prompt、Tool Calling、ReAct、记忆、RAG、规划
3. `03-最小Agent示例.py` — 不依赖任何框架的最小 Agent 循环（纯 Python 标准库，离线可跑）
4. `04-工具调用与RAG.md` — 把示例接上真实大模型 API 的方法
5. `05-框架对比.md` — LangGraph / AutoGen / CrewAI / OpenAI Agents SDK 怎么选
6. `06-练习题.md` — 动手练习，做完基本就入门了

## 前置要求

- Python 基础（函数、类、字典、JSON）
- 知道 HTTP 请求长什么样
- 有一个大模型 API 的 key（公司内网如果有自己的模型服务，把示例里的接口地址换掉即可）

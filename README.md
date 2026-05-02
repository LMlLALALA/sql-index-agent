# 智能数据库索引与SQL优化Agent (MVP)

## 简介
本Agent自动采集慢SQL，分析数据库Schema，利用本地LLM（通过Ollama）进行长链推理，生成索引建议，并在影子数据库中验证效果。

## 依赖安装
```bash
pip install -r requirements.txt
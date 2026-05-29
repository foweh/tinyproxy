# tinyproxy

50 行 Python 的通用 AI API 代理。零依赖，一个文件，兼容所有模型。

## 为什么需要它？

Claude Code / Codex / Cursor 等 AI 编程工具**只支持特定 API 格式**。换个模型（比如 DeepSeek）就各种报错：

- `messages[1].role: unknown variant "system"`
- `thinking block format mismatch`
- `streaming protocol error`

tinyproxy 在中间做一层转换，让你无缝切换任意模型。

## 它能干什么？

| 输入 | 输出 |
|---|---|
| Claude Code (Anthropic 格式) | DeepSeek / OpenAI / 任意兼容 API |
| Codex (OpenAI 格式) | DeepSeek / 其他模型 |
| 任何发 `/v1/messages` 或 `/v1/chat/completions` 的客户端 | 任何接收同样格式的 API |

## 怎么用？

### 安装

不需要安装。下载 `tinyproxy.py`，Python 自带就能跑。

### 启动

```bash
# 默认代理到 DeepSeek
python tinyproxy.py

# 代理到其他 API
TINYPROXY_UPSTREAM=https://api.openai.com/v1 python tinyproxy.py

# 指定端口
python tinyproxy.py 8080
```

### 配置客户端

把客户端的 `BASE_URL` 指向 `http://127.0.0.1:8765`。

**Claude Code：**

```json
{
  "env": {
    "ANTHROPIC_BASE_URL": "http://127.0.0.1:8765"
  }
}
```

**Codex：**

```json
{
  "env": {
    "OPENAI_BASE_URL": "http://127.0.0.1:8765"
  }
}
```

**OpenAI Python SDK：**

```python
from openai import OpenAI
client = OpenAI(base_url="http://127.0.0.1:8765")
```

## 支持哪些上游？

所有兼容 OpenAI / Anthropic API 的服务：

| 上游 | 设置方式 |
|---|---|
| DeepSeek | 默认（无需设置） |
| OpenAI | `TINYPROXY_UPSTREAM=https://api.openai.com/v1` |
| Anthropic | `TINYPROXY_UPSTREAM=https://api.anthropic.com` |
| Ollama (本地) | `TINYPROXY_UPSTREAM=http://localhost:11434/v1` |
| 任何 OpenAI 兼容 API | 同上 |

## 是怎么回事？

```
客户端 → http://127.0.0.1:8765 (tinyproxy) → 上游 API
             ↑
         system 消息格式修复
         透传其他所有内容
```

源码 50 行，只做一件事：把 `messages[].role: "system"` 提到 Antropic 的顶层 `system` 参数。其他全部原样转发，包括 streaming。

## 为什么只要 50 行？

- Python 标准库自带 HTTP 服务器和 HTTP 客户端
- 不需要 flask、requests、aiohttp
- 不需要任何 `pip install`
- 所有 AI API 都是 HTTP REST，代理就是中间人转发

## 相关项目

- [win-dev-setup](https://github.com/foweh/win-dev-setup) - Windows 开发环境一键装机
- [claude-code-auto-yes](https://github.com/foweh/claude-code-auto-yes) - Claude Code 自动跳过确认

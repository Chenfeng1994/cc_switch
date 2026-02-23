# Claude Switch

Claude LLM API 切换工具，用于快速切换 Claude Code 使用的 LLM API 配置。

## 功能

- 通过命令行快速切换不同的 LLM API 配置
- 交互式添加、删除配置
- 支持自定义配置文件路径
- 自动备份原配置文件
- 敏感信息保护（不在日志中显示 token）

## 安装

### 方式一：直接使用可执行文件（推荐）

下载 `bin/claude-switch` 文件，放置到 PATH 路径中：

```bash
# 下载后添加执行权限
chmod +x claude-switch

# 移动到 PATH 路径（如 ~/.local/bin）
mv claude-switch ~/.local/bin/
```

### 方式二：使用 uv

```bash
# 创建虚拟环境并安装
uv venv && source .venv/bin/activate
uv pip install -e .
```

### 方式三：使用 pip

```bash
# 创建虚拟环境
python3 -m venv .venv && source .venv/bin/activate

# 安装
pip install -e .
```

## 使用方法

### 初始化

首次使用前，需要初始化配置目录：

```bash
claude-switch init
```

这会在 `~/.claude_switch/` 目录下创建 `models.json` 配置文件。

### 切换配置

```bash
# 切换到指定配置
claude-switch --llm minimax

# 列出所有可用配置
claude-switch --llm

# 使用自定义配置文件
claude-switch --llm minimax --config /path/to/models.json
```

### 管理配置

```bash
# 交互式添加新配置
claude-switch add

# 直接指定参数添加
claude-switch add --name zhipu --url https://open.bigmodel.cn/api/anthropic --api_key xxx --model glm-4

# 删除配置
claude-switch delete --name zhipu
```

### 查看帮助

```bash
claude-switch --help
```

## 配置文件

配置文件默认路径：`~/.claude_switch/models.json`

### 格式示例

```json
{
  "minimax": {
    "ANTHROPIC_BASE_URL": "https://api.minimaxi.com/anthropic",
    "ANTHROPIC_AUTH_TOKEN": "your-api-key",
    "ANTHROPIC_MODEL": "MiniMax-M2.5",
    "ANTHROPIC_SMALL_FAST_MODEL": "MiniMax-M2.5",
    "ANTHROPIC_DEFAULT_SONNET_MODEL": "MiniMax-M2.5",
    "ANTHROPIC_DEFAULT_OPUS_MODEL": "MiniMax-M2.5",
    "ANTHROPIC_DEFAULT_HAIKU_MODEL": "MiniMax-M2.5",
    "API_TIMEOUT_MS": "3000000",
    "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1"
  },
  "anthropic": {
    "ANTHROPIC_BASE_URL": "https://api.anthropic.com",
    "ANTHROPIC_AUTH_TOKEN": "sk-ant-xxx",
    "ANTHROPIC_MODEL": "claude-sonnet-4-20250514"
  }
}
```

### 支持的环境变量

| 变量名 | 说明 |
|--------|------|
| `ANTHROPIC_BASE_URL` | API 基础地址 |
| `ANTHROPIC_AUTH_TOKEN` | API 认证密钥 |
| `ANTHROPIC_MODEL` | 默认模型 |
| `ANTHROPIC_SMALL_FAST_MODEL` | 小型快速模型 |
| `ANTHROPIC_DEFAULT_SONNET_MODEL` | Sonnet 模型 |
| `ANTHROPIC_DEFAULT_OPUS_MODEL` | Opus 模型 |
| `ANTHROPIC_DEFAULT_HAIKU_MODEL` | Haiku 模型 |
| `API_TIMEOUT_MS` | API 超时时间（毫秒） |
| `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` | 禁用非必要流量 |

## 工作原理

1. 从 `~/.claude_switch/models.json` 读取配置
2. 将选中配置的环境变量写入 `~/.claude/settings.json` 的 `env` 字段
3. 操作前自动备份原文件为 `.bak`

## 打包为可执行文件

```bash
pip install pyinstaller
pyinstaller claude-switch.spec
# 输出: dist/claude-switch
```

## 注意事项

- 首次使用请执行 `claude-switch init` 初始化配置目录
- 敏感信息（含 TOKEN、PASSWORD、SECRET、KEY 的字段）不会在控制台输出
- 切换后需重启 Claude Code 生效

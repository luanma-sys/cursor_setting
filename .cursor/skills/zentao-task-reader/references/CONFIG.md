# 禅道配置说明

## 配置提取方式

### 方式 1: 从用户输入提取

用户在对话中提供配置信息，Agent 需要提取：

**输入格式示例：**
```
禅道地址：https://zentao.example.com
账号：admin
密码：password123
任务ID：12345
```

**提取规则：**
- `base_url`：从"禅道地址"、"base_url"、"URL"等关键词提取
- `account`：从"账号"、"account"、"用户名"等关键词提取
- `password`：从"密码"、"password"等关键词提取
- `task_id`：从"任务ID"、"task_id"、"任务编号"等关键词提取

### 方式 2: 从配置文件读取

创建配置文件 `AI_GENERAL/zentao_config.json`：

```json
{
  "base_url": "https://zentao.example.com",
  "account": "your_account",
  "password": "your_password"
}
```

**读取方式：**
```python
import json
import os

config_path = "AI_GENERAL/zentao_config.json"
if os.path.exists(config_path):
    with open(config_path, "r", encoding="utf-8") as f:
        config = json.load(f)
    base_url = config["base_url"]
    account = config["account"]
    password = config["password"]
```

### 方式 3: 从环境变量读取

```python
import os

base_url = os.getenv("ZENTAO_BASE_URL")
account = os.getenv("ZENTAO_ACCOUNT")
password = os.getenv("ZENTAO_PASSWORD")
```

## 安全建议

- **不要将配置文件提交到版本控制**
- 在 `.gitignore` 中添加：`AI_GENERAL/zentao_config.json`
- 使用环境变量管理敏感信息
- 配置文件权限设置为仅当前用户可读

## 配置验证

在使用配置前，应验证必填字段：

```python
required_fields = ["base_url", "account", "password"]
for field in required_fields:
    if not config.get(field):
        raise ValueError(f"缺少必填配置项: {field}")
```


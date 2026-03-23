# 禅道任务读取器使用说明

## 概述

该技能用于读取禅道系统中的任务需求，提取任务详情、描述、状态等信息。

## 依赖

```bash
pip install requests
```

## 配置方式

### 方式 1: 命令行参数

```bash
python scripts/read_task.py \
  --base-url https://zentao.example.com \
  --account your_account \
  --password your_password \
  --task-id 12345
```

### 方式 2: 在 Python 代码中调用

```python
from scripts.zentao import zentao

# 配置禅道基础 URL
zentao.configure("https://zentao.example.com")

# 获取 Token（需要账号密码）
token = zentao.token("your_account", "your_password")

# 读取任务详情
task_detail = zentao.get_detail(12345)

print(f"任务标题: {task_detail.get('name')}")
print(f"任务描述: {task_detail.get('desc')}")
```

## API 说明

### zentao.configure(base_url, token=None)

配置禅道系统的基础 URL。

**参数：**
- `base_url` (str): 禅道系统的基础 URL，如 `https://zentao.example.com`
- `token` (str, 可选): 已有的 Token（如已获取）

**示例：**
```python
zentao.configure("https://zentao.example.com")
```

### zentao.token(account, password)

获取认证 Token。

**参数：**
- `account` (str): 登录账号
- `password` (str): 登录密码

**返回：**
- `str`: Token 字符串

**异常：**
- `ValueError`: 参数为空或请求失败

**示例：**
```python
token = zentao.token("admin", "password123")
```

### zentao.get_detail(task_id)

获取任务详情。

**参数：**
- `task_id` (int): 任务 ID

**返回：**
- `Dict[str, Any]`: 任务详情字典

**异常：**
- `ValueError`: 参数无效或请求失败

**示例：**
```python
task = zentao.get_detail(12345)
```

## 任务详情字段

返回的任务详情通常包含以下字段：

- `id`: 任务 ID
- `name`: 任务标题
- `desc`: 任务描述
- `status`: 任务状态
- `pri`: 优先级
- `type`: 任务类型
- `assignedTo`: 负责人
- `openedBy`: 创建人
- `openedDate`: 创建时间
- `lastEditedDate`: 最后编辑时间
- 其他字段根据禅道版本可能有所不同

## 配置管理

### 从环境变量读取

```python
import os
from scripts.zentao import zentao

base_url = os.getenv("ZENTAO_BASE_URL")
account = os.getenv("ZENTAO_ACCOUNT")
password = os.getenv("ZENTAO_PASSWORD")

if base_url and account and password:
    zentao.configure(base_url)
    zentao.token(account, password)
```

### 从配置文件读取

建议将账号密码保存在配置文件中（不要提交到版本控制）：

```python
import json
from scripts.zentao import zentao

with open("AI_GENERAL/zentao_config.json", "r", encoding="utf-8") as f:
    config = json.load(f)

zentao.configure(config["base_url"])
zentao.token(config["account"], config["password"])
```

## 错误处理

所有方法在出错时会抛出 `ValueError` 异常，包含详细的错误信息：

```python
try:
    task = zentao.get_detail(12345)
except ValueError as e:
    print(f"读取任务失败: {e}")
```

## 注意事项

- Token 会缓存在内存中，配置一次后可直接使用 `get_detail()`
- 账号密码应妥善保管，不要硬编码在代码中
- 建议使用环境变量或配置文件管理敏感信息
- 网络请求超时时间设置为 30 秒


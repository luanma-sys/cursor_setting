---
name: zentao-task-reader
description: 读取禅道任务需求，提取任务详情和相关信息
---

# 禅道任务读取器

读取禅道系统中的任务需求，提取任务详情、描述、状态等信息。

## 使用时机

- 用户需要查看或分析禅道任务详情
- 需要提取任务需求用于开发或测试
- 需要批量处理禅道任务信息

## 必填参数

1. **禅道配置信息**
   - `base_url`：禅道系统的基础 URL（如 `https://zentao.example.com`）
   - `account`：登录账号
   - `password`：登录密码

2. **任务 ID**
   - `task_id`：要读取的任务 ID（整数）

## 配置提取

Agent 需要从用户输入或配置文件中提取账号密码配置：

- **从用户输入提取**：识别"禅道地址"、"账号"、"密码"等关键词
- **从配置文件读取**：`AI_GENERAL/zentao_config.json`（如存在）
- **从环境变量读取**：`ZENTAO_BASE_URL`、`ZENTAO_ACCOUNT`、`ZENTAO_PASSWORD`

详见 `references/CONFIG.md` 了解详细的配置提取方法。

## 执行步骤

1. 配置禅道基础 URL：调用 `zentao.configure(base_url)`
2. 获取 Token：调用 `zentao.token(account, password)`
3. 读取任务详情：调用 `zentao.get_detail(task_id)`
4. 提取并返回任务信息

## 输出格式

返回任务详情字典，包含：
- 任务 ID、标题、描述
- 状态、优先级、类型
- 负责人、创建时间、更新时间
- 其他任务相关字段

## 详细说明

详见 `references/README.md` 了解完整的 API 说明、配置方法和使用示例。


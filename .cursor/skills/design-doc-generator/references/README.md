# 设计文档生成器使用说明

## 概述

该技能用于根据需求内容生成符合公司标准的技术设计文档。支持自动分析需求、项目匹配验证和智能决定是否生成 UML 图表。

## 依赖

无需额外依赖，仅使用 Python 标准库。

## 需求分析功能

脚本会自动分析需求内容，提取以下信息：

1. **项目名识别**：从需求描述中提取项目名称
   - 支持格式：`项目：xxx`、`项目名：xxx`、`xxx项目` 等
2. **代码需求判断**：识别是否有代码开发需求
   - 关键词：开发、编码、脚本、系统、API、接口等
3. **UML 生成决策**：
   - 无项目名 + 无代码需求 → 不生成 UML
   - 无项目名 + 有代码需求 → 生成 UML
   - 有项目名 → 验证通过后生成 UML

## 项目匹配验证

当需求中包含项目名时，脚本会验证项目是否匹配：

1. **文件夹名匹配**：比较当前文件夹名和需求中的项目名（忽略大小写、连字符等）
2. **Git 仓库匹配**：查找 `.git` 目录（当前、上级、上上级），从 Git 配置提取项目名
3. **验证失败**：如不匹配，脚本会终止并输出错误提示，要求用户切换到正确的项目目录

## 使用方法

### 方式 1: 从禅道任务生成

```python
from scripts.generate_doc import generate_document, extract_requirements_from_zentao

# 假设已从 zentao-task-reader 获取任务详情
task_detail = {
    "id": 12345,
    "name": "用户登录功能优化",
    "desc": "优化用户登录流程，支持多种登录方式",
    "status": "进行中",
    "pri": "高",
    "assignedTo": "张三"
}

# 提取需求
requirements = extract_requirements_from_zentao(task_detail)
task_name = task_detail.get("name", "未命名任务")

# 生成文档（会创建以任务名-时间戳命名的文件夹）
folder_path, filepath = generate_document(requirements, task_name)
print(f"文档已生成: {filepath}")
```

### 方式 2: 从需求字典生成

```python
from scripts.generate_doc import generate_document

requirements = {
    "title": "用户登录功能优化",
    "description": "优化用户登录流程，支持多种登录方式",
    "task_id": "12345"
}

task_name = "用户登录功能优化"
folder_path, filepath = generate_document(requirements, task_name, output_path="doc/design")
```

### 方式 3: 命令行调用

```bash
# 从 JSON 文件读取需求
python scripts/generate_doc.py \
  --requirements requirements.json \
  --task-name "功能名称" \
  --output doc/design

# 从标准输入读取
echo '{"title":"功能名称","description":"需求描述"}' | \
  python scripts/generate_doc.py --task-name "功能名称"
```

## 文件夹命名规则

生成的文档保存在以"任务名-时间戳"命名的文件夹中：

- **格式**：`{任务名}-{时间戳}`
- **时间戳格式**：`YYYYMMDD_HHMMSS`
- **示例**：`用户登录功能优化-20240211_173000`

文件夹内保存 `design.md` 文件。

## 文档结构

生成的设计文档包含以下章节：

1. **Background & Motivation** - 背景与动机
2. **Goals & Non-Goals** - 目标与非目标
3. **High-Level Design** - 高层设计
4. **Detailed Design** - 详细设计
5. **Alternatives Considered** - 考虑的替代方案
6. **Risks & Mitigations** - 风险与缓解措施
7. **Timeline** - 时间线

## 输出路径规则

优先级（从高到低）：
1. 用户指定路径（`--output` 参数）
2. 全局 rule 指定的文件夹（当前为 `AI_GENERAL/`）
3. 当前文件夹的 `doc/design/` 目录
4. 默认：`AI_GENERAL/design/`

最终保存位置：`{基础路径}/{任务名}-{时间戳}/design.md`

## 模板说明

- 当前使用内置模板结构生成文档
- `assets/template.md` 文件已创建但**暂未启用**
- 未来版本可能支持使用自定义模板

## 注意事项

- 所有文件使用 UTF-8 编码
- 任务名中的特殊字符会被清理为安全字符
- 自动创建输出目录和文件夹（如不存在）


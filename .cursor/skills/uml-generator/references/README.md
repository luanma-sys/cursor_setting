# UML 图表生成器使用说明

## 概述

该技能用于生成各种 UML 图表（PlantUML 格式），支持架构图、时序图、数据流图等。

## 依赖

无需额外依赖，仅使用 Python 标准库。如需渲染图片，需要配置 PlantUML 服务。

## 支持的图表类型

### 1. 架构图 (architecture)

**输入格式：**
```json
{
  "type": "architecture",
  "title": "系统架构",
  "components": ["前端", "API网关", "业务服务", "数据库"]
}
```

### 2. 时序图 (sequence)

**输入格式：**
```json
{
  "type": "sequence",
  "title": "用户登录流程",
  "participants": ["用户", "前端", "后端", "数据库"],
  "interactions": [
    ["用户", "前端", "输入账号密码"],
    ["前端", "后端", "发送登录请求"],
    ["后端", "数据库", "验证用户信息"],
    ["数据库", "后端", "返回验证结果"],
    ["后端", "前端", "返回登录结果"],
    ["前端", "用户", "显示登录状态"]
  ]
}
```

### 3. 数据流图 (dataflow)

**输入格式：**
```json
{
  "type": "dataflow",
  "title": "数据处理流程",
  "processes": ["数据源", "ETL处理", "数据仓库", "报表系统"],
  "data_flows": [
    ["数据源", "ETL处理", "原始数据"],
    ["ETL处理", "数据仓库", "清洗后数据"],
    ["数据仓库", "报表系统", "分析数据"]
  ]
}
```

## 使用方法

### 命令行调用

```bash
# 架构图
python scripts/generate_uml.py --type architecture \
  --input '{"components":["前端","后端","数据库"]}' \
  --output AI_GENERAL/uml

# 时序图
python scripts/generate_uml.py --type sequence \
  --input input.json \
  --title "用户登录流程"
```

### Python 代码调用

```python
from scripts.generate_uml import (
    generate_architecture_diagram,
    generate_sequence_diagram,
    save_puml
)

# 生成架构图
puml = generate_architecture_diagram(
    ["前端", "API", "数据库"],
    "系统架构"
)

# 保存文件
filepath = save_puml(puml, "AI_GENERAL/uml", "architecture.puml")
```

## 输出格式

生成 PlantUML 格式的 `.puml` 文件，可以使用以下方式渲染：

1. **在线工具**：https://www.plantuml.com/plantuml
2. **VS Code 插件**：PlantUML
3. **命令行工具**：PlantUML JAR

## 输出路径

- 默认：`AI_GENERAL/uml/`
- 可通过 `--output` 参数指定

## 注意事项

- 所有文件使用 UTF-8 编码
- PlantUML 代码可直接嵌入 Markdown 文档（如支持）
- 文件名格式：`{type}_{timestamp}.puml`


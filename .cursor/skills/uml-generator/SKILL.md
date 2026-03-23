---
name: uml-generator
description: 生成 UML 图表（架构图、时序图、数据流图等），支持 PlantUML 格式
---

# UML 图表生成器

生成各种 UML 图表，用于设计文档中的架构、时序、数据流等可视化说明。

## 使用时机

- 设计文档需要架构图、时序图、数据流图等
- 用户提及"UML"、"架构图"、"时序图"等
- 需要可视化系统设计

## 必填参数

1. **图表类型**
   - `architecture`：架构图
   - `sequence`：时序图
   - `dataflow`：数据流图
   - `class`：类图
   - `state`：状态图

2. **图表内容**
   - 组件/参与者列表
   - 交互流程或关系描述
   - 图表标题

## 执行步骤

1. 根据图表类型选择 PlantUML 模板
2. 解析输入内容，生成 PlantUML 代码
3. 可选：渲染为图片（如配置了 PlantUML 服务）
4. 返回 PlantUML 代码和/或图片路径

## 输出格式

- PlantUML 代码（`.puml` 文件）
- 可选：渲染后的图片（`.png` 或 `.svg`）

## 详细说明

详见 `references/README.md` 了解完整的图表类型、语法和使用示例。


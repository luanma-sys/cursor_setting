---
name: gs-build-xlsx-generator
description: 将已生成的 GS 搭服字符串列表写入 Excel (.xlsx) 文件，方便导入或归档
---

# GS 搭服 XLSX 生成

将已生成的 GS 搭服字符串列表写入 Excel (.xlsx) 文件。

## 使用时机

- 当用户已有一批搭服字符串，并希望导出为 xlsx
- 命令 `/generate-gs-build-xlsx` 生成字符串后自动调用

## 输入格式

一组已生成好的字符串列表，每行格式：
```
行ID 内网IP 外网IP 端口 数量 代码1 代码2 区域 日期 时间 标识符
```

## 执行步骤

1. 从标准输入读取搭服字符串
2. 按空格拆分每行，解析为 11 个字段
3. 运行脚本生成 Excel：`python scripts/generate_xlsx.py < input_strings.txt`
4. 输出文件名、路径和行数

## 输出

- 文件名：`generated_gs_<时间戳>.xlsx`
- 位置：项目根目录
- 列头：行ID、内网IP、外网IP、端口、数量、代码1、代码2、区域、日期、时间、标识符

## 详细说明

详见 `references/README.md` 了解完整的使用方法和参数说明。

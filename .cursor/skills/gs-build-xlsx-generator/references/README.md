# GS 搭服 XLSX 生成器

## 概述

该脚本负责将已生成的 GS 搭服字符串列表写入 Excel (.xlsx) 文件。

## 依赖

```bash
pip install pandas openpyxl
```

## 使用方法

### 方法 1: 从标准输入读取

```bash
# 从文件读取
python scripts/generate_xlsx.py < input_strings.txt

# 从管道读取
echo "10042 10.0.16.139 idle-zk-zf10-gs1.hotgamehl.com 9544 1 100000 90001 42区 2035-01-01 00:05 S42-" | python scripts/generate_xlsx.py
```

### 方法 2: 在 Python 代码中调用

```python
from generate_xlsx import parse_string_line, create_dataframe, write_to_xlsx

# 解析字符串
strings = [
    "10042 10.0.16.139 idle-zk-zf10-gs1.hotgamehl.com 9544 1 100000 90001 42区 2035-01-01 00:05 S42-",
    "10043 10.0.16.139 idle-zk-zf10-gs1.hotgamehl.com 9545 1 100001 90002 43区 2035-01-01 00:05 S43-"
]

# 解析所有行
rows = [parse_string_line(s) for s in strings if parse_string_line(s)]

# 创建 DataFrame
df = create_dataframe(rows)

# 写入文件
filename, filepath = write_to_xlsx(df)
print(f"生成文件: {filename}")
```

## 输入格式

每行字符串格式：
```
行ID 内网IP 外网IP 端口 数量 代码1 代码2 区域 日期 时间 标识符
```

示例：
```
10042 10.0.16.139 idle-zk-zf10-gs1.hotgamehl.com 9544 1 100000 90001 42区 2035-01-01 00:05 S42-
```

## 输出

- 文件名格式：`generated_gs_YYYYMMDD_HHMMSS.xlsx`
- 输出位置：当前工作目录
- 输出信息：
  - 文件名
  - 完整路径
  - 总行数
  - JSON 格式结果（供程序调用）

## 注意事项

- 如果某行字段不足 11 个，会用空字符串补齐
- 数字列不会被强制转换为科学计数法
- 脚本会自动创建输出目录（如果不存在）


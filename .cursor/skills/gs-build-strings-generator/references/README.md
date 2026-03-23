# GS 搭服字符串生成器

## 概述

该脚本负责根据服务器基础信息生成符合项目规则的 GS 搭服字符串。

## 依赖

无需额外依赖，仅使用 Python 标准库。

## 使用方法

### 方法 1: 从标准输入读取

```bash
# 从文件读取
python scripts/generate_strings.py < input.txt

# 从管道读取
echo "id 从 10042 开始
idle-zk-zf10-gs1.hotgamehl.com  10.0.16.139  3  9543" | python scripts/generate_strings.py
```

### 方法 2: 命令行参数

```bash
# 指定起始 ID 和服务器信息
python scripts/generate_strings.py \
  --start-id 10042 \
  --servers "idle-zk-zf10-gs1.hotgamehl.com" "10.0.16.139" "3" "9543" \
             "idle-zk-zf10-gs2.hotgamehl.com" "10.0.16.134" "5" "9538"
```

### 方法 3: 从文件读取

```bash
python scripts/generate_strings.py --input input.txt
```

## 输入格式

### 文本格式

```
id 从 10042 开始

idle-zk-zf10-gs1.hotgamehl.com  10.0.16.139  3  9543
idle-zk-zf10-gs2.hotgamehl.com  10.0.16.134  5  9538
```

每行服务器信息格式：`域名 内网IP 需要搭几台 起始端口`

### 起始 ID 格式

支持以下格式：
- `id 从 10042 开始`
- `起始id: 10042`
- `start id: 10042`
- 或直接提供 5 位以上的数字

## 命令行参数

| 参数 | 简写 | 说明 | 默认值 |
|------|------|------|--------|
| `--start-id` | `-s` | 起始 ID | 从输入解析 |
| `--servers` | `-S` | 服务器信息（每4个参数一组） | 从输入解析 |
| `--group-size` | `-g` | 组员个数 | 4 |
| `--round-robin` | `-r` | 使用轮询模式 | False |
| `--date` | `-d` | 日期 | 2035-01-01 |
| `--time` | `-t` | 时间 | 00:05 |
| `--input` | `-i` | 输入文件路径 | 标准输入 |

## 输出格式

每行一个搭服字符串，格式：
```
行ID 内网IP 外网域名 端口 数量 pkgroup1 pkgroup2 区号区 日期 时间 标识符
```

示例：
```
10042 10.0.16.139 idle-zk-zf10-gs1.hotgamehl.com 9544 1 10011 100001 42区 2035-01-01 00:05 S42-
10043 10.0.16.139 idle-zk-zf10-gs1.hotgamehl.com 9545 1 10011 100001 43区 2035-01-01 00:05 S43-
```

## 计算规则

### ID 结构
- ID 的前两位是 `group`（组号）
- ID 的后三位是服务器的 `id`（服务器编号）
- 例如：`10042`
  - `group = 10`
  - `服务器id = 42`

### pkgroup 计算

**pkgroup2**：固定格式
```
pkgroup2 = group * 10000 + 1
```
例如：group=10，则 pkgroup2 = `100001`

**pkgroup1**：根据组id计算
```
组id = floor((服务器id - 1) / 组员个数) + 1
pkgroup1 = group * 10000 + 组id
```
逻辑：pkgroup1 初始为 group*10000+1，每 group_size 个 server_id 进一
例如：group=10，组员个数=4
- 服务器id 1,2,3,4 -> 组id = floor((1-1)/4) + 1 = 1 -> pkgroup1 = `10001`
- 服务器id 5,6,7,8 -> 组id = floor((5-1)/4) + 1 = 2 -> pkgroup1 = `10002`
- 服务器id 42 -> 组id = floor((42-1)/4) + 1 = 11 -> pkgroup1 = `10011`

### 区号计算
```
区号 = 行ID % 1000
```
例如：行ID=10042，区号 = 10042 % 1000 = 42

## 生成模式

### 顺序模式（默认）
每台服务器依次生成完所有记录，再处理下一台服务器。

示例：
- 服务器1：生成3条（ID: 10042-10044）
- 服务器2：生成5条（ID: 10045-10049）

### 轮询模式（--round-robin）
多台服务器交替生成记录。

示例：
- 服务器1：ID 10042
- 服务器2：ID 10043
- 服务器1：ID 10044
- 服务器2：ID 10045
- ...

## 在 Python 代码中调用

```python
from generate_strings import (
    ServerInfo, generate_strings_sequential, 
    generate_strings_round_robin, extract_group_and_server_id
)

# 创建服务器信息
servers = [
    ServerInfo("idle-zk-zf10-gs1.hotgamehl.com", "10.0.16.139", 3, 9543),
    ServerInfo("idle-zk-zf10-gs2.hotgamehl.com", "10.0.16.134", 5, 9538)
]

# 生成字符串（顺序模式）
strings = generate_strings_sequential(10042, servers)

# 或轮询模式
strings = generate_strings_round_robin(10042, servers)

for s in strings:
    print(s)
```

## 注意事项

- 起始 ID 必须是至少 5 位数字
- 端口从 `起始端口 + 1` 开始递增
- 数量固定为 1（除非修改代码）
- 日期和时间有默认值，可通过参数修改
- 输出到标准输出，统计信息输出到标准错误


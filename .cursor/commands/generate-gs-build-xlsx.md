# 生成 GS 搭服 XLSX 文件

## 目的

根据当前对话中用户提供的 GS 搭服信息（域名、内网 IP、已有数量、端口等），自动生成搭服字符串，并导出为 xlsx 文件。

## 使用方式

在聊天输入框中输入：`/generate-gs-build-xlsx` 后面直接粘贴要生成的服务器信息。

### 输入格式

**必填信息：**

1. **服务器起始 ID**
   - 格式：`id 从 10042 开始` 或直接给出起始 ID（如 `10042`） group 10
   - 格式：`id 从 9042 开始` 或直接给出起始 ID（如 `9042`）group 9
   - 格式：`id 从 09042 开始` 或直接给出起始 ID（如 `09042`）group 9(去掉多余的0)
   - ID 结构：前两位是 `group`，后三位是服务器 `id`

2. **搭服服务器信息**（每行格式：`域名 内网IP 需要搭几台 起始端口`）
   - 域名：服务器标识或域名
   - 内网 IP：内网 IP 地址
   - 需要搭几台：需要生成的搭服数量（如 `3`、`5`）
   - 起始端口：起始端口号（如 `9538`、`9543`）

**可选信息：**

3. **pkgroup 规则**（如未指定，使用默认规则）
   - **组员个数**：默认 `4`，用于计算 pkgroup1
     - 格式：`组员个数: 4` 或 `group-size: 4`
   - **pkgroup2**：固定格式为 `group` 拼接 `0001`（无需指定）
   - **pkgroup1**：格式为 `group` 拼接 `{组id}`，组id = floor((服务器id - 1) / 组员个数) + 1
     - 逻辑：pkgroup1 初始为 group*10000+1，每 group_size 个 server_id 进一
     - 例如：server_id 1,2,3,4 -> group_id=1; server_id 5,6,7,8 -> group_id=2

**示例输入：**
```
id 从 10042 开始

idle-zk-zf10-gs1.hotgamehl.com  10.0.16.139  3  9543
idle-zk-zf10-gs2.hotgamehl.com  10.0.16.134  5  9538
```

**带 pkgroup 规则示例：**
```
id 从 10042 开始
组员个数: 4

idle-zk-zf10-gs1.hotgamehl.com  10.0.16.139  3  9543
idle-zk-zf10-gs2.hotgamehl.com  10.0.16.134  5  9538
```

## 行为要求（给 Agent）

1. **解析输入**
   - **必填参数检查**：在未获得完整必填参数之前不得执行任何操作
   - 从用户消息中解析：
     - **服务器起始 ID**（必填）：格式 `id 从 10042 开始` 或直接 `10042`
     - **搭服服务器信息**（必填，每行）：
       - 域名（如 `idle-zk-zf10-gs1.hotgamehl.com`）
       - 内网 IP（如 `10.0.16.139`）
       - 需要搭几台（如 `3`、`5`）
       - 起始端口（如 `9543`、`9538`）
   - **pkgroup 规则**（可选）：
     - 一组个数（默认 `4`）：格式 `组员个数: 4` 或 `group-size: 4`
   - 如果缺少必填参数，输出清晰的参数列表和示例，不执行任何操作

2. **生成搭服字符串**
   - 调用 `gs-build-strings-generator` 技能生成搭服字符串
   - 解析 pkgroup 规则（如用户指定组员个数，使用 `--group-size` 参数）
   - **为避免在 Windows PowerShell 中通过管道传递中文时出现乱码，必须在 Python 内部完成整条流水线：**
     - 运行组合脚本：  
       `python .cursor/skills/gs-build-xlsx-generator/scripts/generate_from_input.py [--group-size N] [-r] --input input.txt`  
       或将用户原始输入通过标准输入传给该脚本
   - 该脚本会在内部调用 `generate_strings.py` 生成搭服字符串，并直接传给 xlsx 生成逻辑，避免 Shell 编码问题
   - 搭服字符串格式：`行ID 内网IP 外网域名 端口 数量 pkgroup1 pkgroup2 区号区 日期 时间 标识符`

3. **导出 XLSX**
   - 由 `generate_from_input.py` 组合脚本内部调用 `gs-build-xlsx-generator` 技能完成导出，无需再在 Shell 中手动拼接管道
   - 输出文件：`AI_GENERAL/generated_gs_<时间戳>.xlsx`（必须保存在 `AI_GENERAL/` 目录）
   - 列头：行ID、内网IP、外网IP、端口、数量、代码1、代码2、区域、日期、时间、标识符

4. **结果说明**
   - 在聊天中先输出生成的字符串预览（前几行），供用户快速校对。
   - 再说明 xlsx 已生成以及保存在 `AI_GENERAL/` 目录。


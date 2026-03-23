#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GS 搭服字符串生成脚本

根据服务器基础信息生成符合项目规则的 GS 搭服字符串。

使用方法：
    python scripts/generate_strings.py < input.txt
    或
    python scripts/generate_strings.py --start-id 10042 --servers "domain1 10.0.16.139 3 9543"
"""

import sys
import re
import argparse
import math
from typing import List, Dict, Tuple, Optional


class ServerInfo:
    """服务器信息"""
    def __init__(self, domain: str, ip: str, count: int, start_port: int):
        self.domain = domain
        self.ip = ip
        self.count = count
        self.start_port = start_port


def parse_start_id(text: str) -> Optional[int]:
    """
    解析起始 ID
    
    Args:
        text: 包含起始 ID 的文本
    
    Returns:
        起始 ID，如果未找到返回 None
    """
    # 匹配 "id 从 10042 开始" 或 "10042" 或 "起始id: 10042" 等格式
    # 支持带前导0的ID（如 09178）
    patterns = [
        r'id\s*从\s*(\d+)\s*开始',
        r'起始\s*id[：:]\s*(\d+)',
        r'start[_\s]*id[：:]\s*(\d+)',
        r'\b(\d{4,})\b',  # 匹配4位以上的数字（包括前导0）
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            id_str = match.group(1)
            # 如果ID长度不足5位，补0到5位（保持前导0）
            if len(id_str) < 5:
                id_str = id_str.zfill(5)
            return int(id_str)
    
    return None


def parse_server_line(line: str) -> Optional[ServerInfo]:
    """
    解析服务器信息行
    
    格式：域名 内网IP 需要搭几台 起始端口
    
    Args:
        line: 服务器信息行
    
    Returns:
        ServerInfo 对象，如果解析失败返回 None
    """
    line = line.strip()
    if not line or line.startswith('#'):
        return None
    
    # 按空格或制表符分割
    parts = re.split(r'\s+', line)
    
    if len(parts) < 4:
        return None
    
    try:
        domain = parts[0]
        ip = parts[1]
        count = int(parts[2])
        start_port = int(parts[3])
        
        return ServerInfo(domain, ip, count, start_port)
    except (ValueError, IndexError):
        return None


def extract_group_and_server_id(start_id: int) -> Tuple[int, int]:
    """
    从起始 ID 提取 group 和服务器 id
    
    Args:
        start_id: 起始 ID（如 10042 或 9178，会自动补0到5位）
    
    Returns:
        (group, server_id) 元组
    """
    id_str = str(start_id)
    # 如果ID长度不足5位，自动补0到5位
    if len(id_str) < 5:
        id_str = id_str.zfill(5)
    
    # 前两位是 group
    group = int(id_str[:2])
    # 后三位是服务器 id
    server_id = int(id_str[-3:])
    
    return group, server_id


def calculate_pkgroup1(group: int, server_id: int, group_size: int = 4) -> int:
    """
    计算 pkgroup1
    
    公式：pkgroup1 = group * 10000 + (floor((server_id - 1) / group_size) + 1)
    
    逻辑：pkgroup1 初始为 group*10000+1，每 group_size 个 server_id 进一
    例如：server_id 1,2,3,4 -> group_id=1; server_id 5,6,7,8 -> group_id=2
    
    Args:
        group: 组号
        server_id: 服务器 id
        group_size: 组员个数（默认4）
    
    Returns:
        pkgroup1 值
    """
    group_id = math.floor((server_id - 1) / group_size) + 1
    return group * 10000 + group_id


def calculate_pkgroup2(group: int) -> int:
    """
    计算 pkgroup2
    
    公式：pkgroup2 = group * 10000 + 1
    
    Args:
        group: 组号
    
    Returns:
        pkgroup2 值
    """
    return group * 10000 + 1


def calculate_zone_id(row_id: int) -> int:
    """
    计算区号
    
    公式：区号 = row_id % 1000
    
    Args:
        row_id: 行ID
    
    Returns:
        区号
    """
    return row_id % 1000


def generate_string(
    row_id: int,
    server: ServerInfo,
    port: int,
    group: int,
    group_size: int = 4,
    date: str = "2035-01-01",
    time: str = "00:05"
) -> str:
    """
    生成单条搭服字符串
    
    格式：行ID 内网IP 外网域名 端口 数量 pkgroup1 pkgroup2 区号区 日期 时间 标识符
    
    Args:
        row_id: 行ID
        server: 服务器信息
        port: 端口号
        group: 组号
        group_size: 组员个数
        date: 日期（默认 2035-01-01）
        time: 时间（默认 00:05）
    
    Returns:
        搭服字符串
    """
    server_id = row_id % 1000
    pkgroup1 = calculate_pkgroup1(group, server_id, group_size)
    pkgroup2 = calculate_pkgroup2(group)
    zone_id = calculate_zone_id(row_id)
    
    # 格式：行ID 内网IP 外网域名 端口 数量 pkgroup1 pkgroup2 区号区 日期 时间 标识符
    return f"{row_id} {server.ip} {server.domain} {port} 1 {pkgroup1} {pkgroup2} {zone_id}区 {date} {time} S{zone_id}-"


def generate_strings_sequential(
    start_id: int,
    servers: List[ServerInfo],
    group_size: int = 4,
    date: str = "2035-01-01",
    time: str = "00:05"
) -> List[str]:
    """
    按顺序生成搭服字符串（每台服务器依次生成完所有记录）
    
    Args:
        start_id: 起始 ID
        servers: 服务器列表
        group_size: 组员个数
        date: 日期
        time: 时间
    
    Returns:
        搭服字符串列表
    """
    group, _ = extract_group_and_server_id(start_id)
    strings = []
    current_id = start_id
    
    for server in servers:
        current_port = server.start_port + 1
        
        for _ in range(server.count):
            string = generate_string(
                current_id, server, current_port, group, group_size, date, time
            )
            strings.append(string)
            current_id += 1
            current_port += 1
    
    return strings


def generate_strings_round_robin(
    start_id: int,
    servers: List[ServerInfo],
    group_size: int = 4,
    date: str = "2035-01-01",
    time: str = "00:05"
) -> List[str]:
    """
    按轮询方式生成搭服字符串（多台服务器交替生成）
    
    按照服务器顺序轮询（gs1->gs2->gs3->...），当某个服务器的数量耗光时，
    从循环链中移除，继续轮询剩余的服务器。
    
    Args:
        start_id: 起始 ID
        servers: 服务器列表
        group_size: 组员个数
        date: 日期
        time: 时间
    
    Returns:
        搭服字符串列表
    """
    group, _ = extract_group_and_server_id(start_id)
    strings = []
    current_id = start_id
    
    # 计算总记录数
    total_count = sum(server.count for server in servers)
    
    # 为每台服务器维护当前端口和剩余数量
    server_states = [
        {
            'server': server,
            'port': server.start_port + 1,
            'remaining': server.count
        }
        for server in servers
    ]
    
    # 轮询生成：当某个服务器的数量耗光时，从循环链中移除
    while total_count > 0 and server_states:
        # 使用列表副本进行迭代，以便在迭代过程中安全地移除元素
        i = 0
        while i < len(server_states):
            state = server_states[i]
            if state['remaining'] > 0:
                string = generate_string(
                    current_id, state['server'], state['port'], 
                    group, group_size, date, time
                )
                strings.append(string)
                current_id += 1
                state['port'] += 1
                state['remaining'] -= 1
                total_count -= 1
                
                # 如果该服务器的数量已耗光，从循环链中移除
                if state['remaining'] == 0:
                    server_states.pop(i)
                    # 不移增 i，因为下一个元素已经移到了当前位置
                    continue
            
            i += 1
    
    return strings


def parse_input_from_text(text: str) -> Tuple[Optional[int], List[ServerInfo]]:
    """
    从文本中解析起始 ID 和服务器信息
    
    Args:
        text: 输入文本
    
    Returns:
        (起始ID, 服务器列表) 元组
    """
    lines = text.strip().split('\n')
    start_id = None
    servers = []
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        # 尝试解析起始 ID
        if start_id is None:
            parsed_id = parse_start_id(line)
            if parsed_id:
                start_id = parsed_id
                continue
        
        # 尝试解析服务器信息
        server = parse_server_line(line)
        if server:
            servers.append(server)
    
    return start_id, servers


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="生成 GS 搭服字符串",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        '--start-id', '-s',
        type=int,
        help='起始 ID（如 10042）'
    )
    parser.add_argument(
        '--servers', '-S',
        type=str,
        nargs='+',
        help='服务器信息（格式：域名 IP 数量 端口）'
    )
    parser.add_argument(
        '--group-size', '-g',
        type=int,
        default=4,
        help='组员个数（默认：4）'
    )
    parser.add_argument(
        '--round-robin', '-r',
        action='store_true',
        help='使用轮询模式（多台服务器交替生成）'
    )
    parser.add_argument(
        '--date', '-d',
        type=str,
        default='2035-01-01',
        help='日期（默认：2035-01-01）'
    )
    parser.add_argument(
        '--time', '-t',
        type=str,
        default='00:05',
        help='时间（默认：00:05）'
    )
    parser.add_argument(
        '--input', '-i',
        type=str,
        help='输入文件路径（默认：从标准输入读取）'
    )
    
    args = parser.parse_args()
    
    try:
        # 读取输入
        if args.input:
            with open(args.input, 'r', encoding='utf-8') as f:
                input_text = f.read()
        else:
            input_text = sys.stdin.read()
        
        # 解析输入
        if args.start_id and args.servers:
            # 从命令行参数解析
            start_id = args.start_id
            servers = []
            # 每4个参数为一组服务器信息
            for i in range(0, len(args.servers), 4):
                if i + 3 < len(args.servers):
                    server = ServerInfo(
                        args.servers[i],
                        args.servers[i+1],
                        int(args.servers[i+2]),
                        int(args.servers[i+3])
                    )
                    servers.append(server)
        else:
            # 从文本解析
            start_id, servers = parse_input_from_text(input_text)
        
        if start_id is None:
            print("错误：未找到起始 ID", file=sys.stderr)
            print("提示：请在输入中包含 'id 从 10042 开始' 或直接提供起始 ID", file=sys.stderr)
            sys.exit(1)
        
        if not servers:
            print("错误：未找到服务器信息", file=sys.stderr)
            print("提示：每行格式应为：域名 内网IP 需要搭几台 起始端口", file=sys.stderr)
            sys.exit(1)
        
        # 验证 group 和 server_id
        group, server_id = extract_group_and_server_id(start_id)
        print(f"解析结果：", file=sys.stderr)
        print(f"  起始 ID: {start_id}", file=sys.stderr)
        print(f"  group: {group}", file=sys.stderr)
        print(f"  服务器 id: {server_id}", file=sys.stderr)
        print(f"  服务器数量: {len(servers)}", file=sys.stderr)
        print(f"  总记录数: {sum(s.count for s in servers)}", file=sys.stderr)
        
        # 生成字符串
        if args.round_robin:
            strings = generate_strings_round_robin(
                start_id, servers, args.group_size, args.date, args.time
            )
        else:
            strings = generate_strings_sequential(
                start_id, servers, args.group_size, args.date, args.time
            )
        
        # 输出结果
        for s in strings:
            print(s)
        
        # 输出统计信息（到 stderr）
        print(f"\n生成完成：共 {len(strings)} 条记录", file=sys.stderr)
        
        # 输出 JSON 格式结果（供程序调用）
        import json
        result = {
            "success": True,
            "start_id": start_id,
            "group": group,
            "server_id": server_id,
            "total_records": len(strings),
            "servers": [
                {
                    "domain": s.domain,
                    "ip": s.ip,
                    "count": s.count,
                    "start_port": s.start_port
                }
                for s in servers
            ]
        }
        print(f"\nJSON_RESULT:{json.dumps(result, ensure_ascii=False)}", file=sys.stderr)
        
    except Exception as e:
        print(f"❌ 错误: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()


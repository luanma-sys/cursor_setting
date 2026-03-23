#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GS 搭服 XLSX 生成脚本

将已生成的 GS 搭服字符串列表写入 Excel (.xlsx) 文件。

使用方法：
    python scripts/generate_xlsx.py < input_strings.txt
    或
    echo "10042 10.0.16.139 idle-zk-zf10-gs1.hotgamehl.com 9544 1 100000 90001 42区 2035-01-01 00:05 S42-" | python scripts/generate_xlsx.py
"""

import sys
import os
from datetime import datetime
from typing import List, Optional, Tuple

try:
    import pandas as pd
except ImportError:
    print("错误：需要安装 pandas 库。运行: pip install pandas openpyxl")
    sys.exit(1)


# 列定义
COLUMNS = ["行ID", "内网IP", "外网IP", "端口", "数量", "代码1", "代码2", "区域", "日期", "时间", "标识符"]


def parse_string_line(line: str) -> List[str]:
    """
    解析单行搭服字符串
    
    Args:
        line: 格式如 "10042 10.0.16.139 idle-zk-zf10-gs1.hotgamehl.com 9544 1 100000 90001 42区 2035-01-01 00:05 S42-"
    
    Returns:
        包含11个字段的列表，不足的用空字符串补齐
    """
    # 去除首尾空白
    line = line.strip()
    if not line:
        return None
    
    # 按空格拆分
    parts = line.split()
    
    # 补齐到11个字段
    while len(parts) < 11:
        parts.append("")
    
    # 只取前11个字段
    return parts[:11]


def read_strings_from_input() -> List[List[str]]:
    """
    从标准输入读取搭服字符串列表
    
    Returns:
        解析后的数据行列表
    """
    rows = []
    for line in sys.stdin:
        parsed = parse_string_line(line)
        if parsed:
            rows.append(parsed)
    return rows


def create_dataframe(rows: List[List[str]]) -> pd.DataFrame:
    """
    创建 DataFrame
    
    Args:
        rows: 数据行列表
    
    Returns:
        pandas DataFrame
    """
    if not rows:
        raise ValueError("没有可用的数据行")
    
    df = pd.DataFrame(rows, columns=COLUMNS)
    
    # 确保数字列不被转为科学计数法（使用字符串类型）
    # 但保留原始数据，让 Excel 自己判断格式
    return df


def generate_filename() -> str:
    """
    生成带时间戳的文件名
    
    Returns:
        文件名，格式如 generated_gs_20260210_144850.xlsx
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"generated_gs_{timestamp}.xlsx"


def write_to_xlsx(df: pd.DataFrame, output_dir: Optional[str] = None) -> Tuple[str, str]:
    """
    将 DataFrame 写入 xlsx 文件
    
    Args:
        df: pandas DataFrame
        output_dir: 输出目录，默认为 AI_GENERAL 目录
    
    Returns:
        (文件名, 完整路径) 元组
    """
    if output_dir is None:
        # 默认保存到项目根目录的 AI_GENERAL 目录
        project_root = os.getcwd()
        output_dir = os.path.join(project_root, "AI_GENERAL")
    
    filename = generate_filename()
    filepath = os.path.join(output_dir, filename)
    
    # 确保目录存在
    os.makedirs(output_dir, exist_ok=True)
    
    # 写入 Excel
    try:
        df.to_excel(filepath, index=False, engine='openpyxl')
    except Exception as e:
        raise RuntimeError(f"写入 Excel 文件失败: {e}")
    
    return filename, os.path.abspath(filepath)


def main():
    """主函数"""
    try:
        # 从标准输入读取数据
        print("正在读取搭服字符串...", file=sys.stderr)
        rows = read_strings_from_input()
        
        if not rows:
            print("错误：没有读取到任何数据", file=sys.stderr)
            sys.exit(1)
        
        # 创建 DataFrame
        print(f"正在处理 {len(rows)} 行数据...", file=sys.stderr)
        df = create_dataframe(rows)
        
        # 写入 xlsx
        filename, filepath = write_to_xlsx(df)
        
        # 输出结果
        print(f"成功生成文件: {filename}")
        print(f"文件路径: {filepath}")
        print(f"总行数: {len(df)}")
        
        # 返回 JSON 格式的结果（供程序调用）
        import json
        result = {
            "success": True,
            "filename": filename,
            "filepath": filepath,
            "rows": len(df)
        }
        print(f"\nJSON_RESULT:{json.dumps(result, ensure_ascii=False)}")
        
    except Exception as e:
        print(f"错误: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()


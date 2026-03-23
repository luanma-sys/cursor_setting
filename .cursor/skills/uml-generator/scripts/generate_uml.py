#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
UML 图表生成脚本

生成 PlantUML 格式的 UML 图表。
"""
import sys
import os
import json
import argparse
from typing import Dict, Any, Optional
from datetime import datetime


def generate_architecture_diagram(components: list, title: str = "系统架构") -> str:
    """
    生成架构图 PlantUML 代码
    
    Args:
        components: 组件列表
        title: 图表标题
    
    Returns:
        PlantUML 代码
    """
    puml = f"""@startuml {title.replace(' ', '_')}
title {title}

"""
    for component in components:
        puml += f'component "{component}"\n'
    
    puml += "\n@enduml"
    return puml


def generate_sequence_diagram(participants: list, interactions: list, title: str = "时序图") -> str:
    """
    生成时序图 PlantUML 代码
    
    Args:
        participants: 参与者列表
        interactions: 交互列表，格式：[("A", "B", "消息"), ...]
        title: 图表标题
    
    Returns:
        PlantUML 代码
    """
    puml = f"""@startuml {title.replace(' ', '_')}
title {title}

"""
    for participant in participants:
        puml += f'participant "{participant}"\n'
    
    puml += "\n"
    for from_p, to_p, message in interactions:
        puml += f'"{from_p}" -> "{to_p}": {message}\n'
    
    puml += "\n@enduml"
    return puml


def generate_dataflow_diagram(processes: list, data_flows: list, title: str = "数据流图") -> str:
    """
    生成数据流图 PlantUML 代码
    
    Args:
        processes: 处理节点列表
        data_flows: 数据流列表，格式：[("A", "B", "数据"), ...]
        title: 图表标题
    
    Returns:
        PlantUML 代码
    """
    puml = f"""@startuml {title.replace(' ', '_')}
title {title}

"""
    for process in processes:
        puml += f'database "{process}"\n'
    
    puml += "\n"
    for from_p, to_p, data in data_flows:
        puml += f'"{from_p}" --> "{to_p}": {data}\n'
    
    puml += "\n@enduml"
    return puml


def save_puml(content: str, output_path: str, filename: Optional[str] = None) -> str:
    """
    保存 PlantUML 代码到文件
    
    Args:
        content: PlantUML 代码
        output_path: 输出目录
        filename: 文件名（可选）
    
    Returns:
        文件路径
    """
    os.makedirs(output_path, exist_ok=True)
    
    if not filename:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"diagram_{timestamp}.puml"
    
    filepath = os.path.join(output_path, filename)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return os.path.abspath(filepath)


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="生成 UML 图表（PlantUML 格式）",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        '--type', '-t',
        choices=['architecture', 'sequence', 'dataflow', 'class', 'state'],
        required=True,
        help='图表类型'
    )
    parser.add_argument(
        '--input', '-i',
        type=str,
        help='输入 JSON 文件路径或 JSON 字符串'
    )
    parser.add_argument(
        '--output', '-o',
        type=str,
        help='输出目录（默认：AI_GENERAL/uml/）'
    )
    parser.add_argument(
        '--title',
        type=str,
        help='图表标题'
    )
    
    args = parser.parse_args()
    
    try:
        # 解析输入
        if args.input:
            if os.path.exists(args.input):
                with open(args.input, 'r', encoding='utf-8') as f:
                    data = json.load(f)
            else:
                data = json.loads(args.input)
        else:
            input_str = sys.stdin.read()
            if not input_str.strip():
                print("错误：未提供输入数据", file=sys.stderr)
                sys.exit(1)
            data = json.loads(input_str)
        
        # 确定输出路径
        if args.output:
            output_dir = args.output
        else:
            project_root = os.getcwd()
            output_dir = os.path.join(project_root, "AI_GENERAL", "uml")
        
        title = args.title or data.get("title", "UML 图表")
        
        # 根据类型生成图表
        if args.type == 'architecture':
            components = data.get("components", [])
            puml_content = generate_architecture_diagram(components, title)
        elif args.type == 'sequence':
            participants = data.get("participants", [])
            interactions = data.get("interactions", [])
            puml_content = generate_sequence_diagram(participants, interactions, title)
        elif args.type == 'dataflow':
            processes = data.get("processes", [])
            data_flows = data.get("data_flows", [])
            puml_content = generate_dataflow_diagram(processes, data_flows, title)
        else:
            print(f"错误：暂不支持图表类型 {args.type}", file=sys.stderr)
            sys.exit(1)
        
        # 保存文件
        filename = f"{args.type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.puml"
        filepath = save_puml(puml_content, output_dir, filename)
        
        # 输出结果
        result = {
            "success": True,
            "filepath": filepath,
            "filename": filename,
            "type": args.type,
            "title": title
        }
        
        print(f"UML 图表已生成: {filepath}")
        print(f"\nJSON_RESULT:{json.dumps(result, ensure_ascii=False)}")
        
    except Exception as e:
        error_result = {
            "success": False,
            "error": str(e)
        }
        print(f"错误: {e}", file=sys.stderr)
        print(f"\nJSON_RESULT:{json.dumps(error_result, ensure_ascii=False)}")
        sys.exit(1)


if __name__ == "__main__":
    main()


#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
读取禅道任务需求的命令行工具
"""
import sys
import json
import argparse
import os

# 添加当前目录到路径，以便导入 zentao 模块
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zentao import zentao


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="读取禅道任务需求",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        '--base-url', '-u',
        type=str,
        required=True,
        help='禅道系统基础 URL（如 https://zentao.example.com）'
    )
    parser.add_argument(
        '--account', '-a',
        type=str,
        required=True,
        help='登录账号'
    )
    parser.add_argument(
        '--password', '-p',
        type=str,
        required=True,
        help='登录密码'
    )
    parser.add_argument(
        '--task-id', '-t',
        type=int,
        required=True,
        help='任务 ID'
    )
    parser.add_argument(
        '--output', '-o',
        type=str,
        help='输出文件路径（默认：标准输出）'
    )
    
    args = parser.parse_args()
    
    try:
        # 配置禅道
        zentao.configure(args.base_url)
        
        # 获取 Token
        token = zentao.token(args.account, args.password)
        print(f"Token 获取成功", file=sys.stderr)
        
        # 读取任务详情
        task_detail = zentao.get_detail(args.task_id)
        
        # 输出结果
        result = {
            "success": True,
            "task_id": args.task_id,
            "task_detail": task_detail
        }
        
        output_json = json.dumps(result, ensure_ascii=False, indent=2)
        
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(output_json)
            print(f"结果已保存到: {args.output}", file=sys.stderr)
        else:
            print(output_json)
        
    except Exception as e:
        error_result = {
            "success": False,
            "error": str(e)
        }
        print(json.dumps(error_result, ensure_ascii=False), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()


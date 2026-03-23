#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
组合脚本：从原始搭服输入文本直接生成 GS 搭服 Excel。

目的：
- 复用 `generate_strings.py` 和 `generate_xlsx.py` 的核心能力
- 避免在 Shell 管道中传递包含中文的文本时出现编码乱码（尤其是 Windows PowerShell）
"""

import argparse
import json
import os
import sys
from typing import List


def _ensure_import_paths() -> None:
    """
    将 gs-build-strings-generator 和当前目录加入 sys.path，便于导入。
    """
    current_dir = os.path.dirname(os.path.abspath(__file__))
    skills_root = os.path.abspath(os.path.join(current_dir, "..", ".."))

    strings_scripts_dir = os.path.join(
        skills_root, "gs-build-strings-generator", "scripts"
    )

    for path in [current_dir, strings_scripts_dir]:
        if path not in sys.path:
            sys.path.append(path)


_ensure_import_paths()

from generate_strings import (  # type: ignore  # noqa: E402
    generate_strings_round_robin,
    generate_strings_sequential,
    parse_input_from_text,
)
from generate_xlsx import (  # type: ignore  # noqa: E402
    create_dataframe,
    parse_string_line,
    write_to_xlsx,
)


def _read_input_text(input_path: str | None) -> str:
    """
    读取原始输入文本（UTF-8）。
    """
    if input_path:
        with open(input_path, "r", encoding="utf-8") as f:
            return f.read()
    return sys.stdin.read()


def _strings_to_rows(strings: List[str]) -> List[List[str]]:
    """
    将搭服字符串列表转为用于写入 Excel 的二维数组。
    """
    rows: List[List[str]] = []
    for line in strings:
        parsed = parse_string_line(line)
        if parsed:
            rows.append(parsed)
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "从原始搭服输入文本直接生成 GS 搭服 Excel，"
            "内部调用 generate_strings.py 和 generate_xlsx.py，避免编码乱码。"
        )
    )
    parser.add_argument(
        "--input",
        "-i",
        type=str,
        help="输入文件路径（UTF-8 编码，若不提供则从标准输入读取）",
    )
    parser.add_argument(
        "--group-size",
        "-g",
        type=int,
        default=4,
        help="pkgroup 组员个数（默认：4）",
    )
    parser.add_argument(
        "--round-robin",
        "-r",
        action="store_true",
        default=True,
        help="使用轮询模式（多台服务器交替生成，默认启用）",
    )
    parser.add_argument(
        "--sequential",
        "-s",
        action="store_true",
        help="使用顺序模式（每台服务器依次生成完所有记录）",
    )

    args = parser.parse_args()

    try:
        # 读取并解析输入
        input_text = _read_input_text(args.input)
        start_id, servers = parse_input_from_text(input_text)

        if start_id is None:
            print("错误：未找到起始 ID（例如：id 从 10042 开始）", file=sys.stderr)
            sys.exit(1)

        if not servers:
            print(
                "错误：未找到服务器信息，行格式应为：域名 内网IP 需要搭几台 起始端口",
                file=sys.stderr,
            )
            sys.exit(1)

        # 生成搭服字符串（完全在 Python 内部进行，避免 Shell 编码问题）
        # 默认使用轮询模式，除非用户明确指定使用顺序模式
        if args.sequential:
            strings = generate_strings_sequential(
                start_id=start_id,
                servers=servers,
                group_size=args.group_size,
            )
        else:
            strings = generate_strings_round_robin(
                start_id=start_id,
                servers=servers,
                group_size=args.group_size,
            )

        if not strings:
            print("错误：未生成任何搭服字符串", file=sys.stderr)
            sys.exit(1)

        # 预览前几行（供聊天里展示）
        preview_count = min(3, len(strings))
        for line in strings[:preview_count]:
            print(line)

        # 转为 DataFrame 并写入 Excel
        rows = _strings_to_rows(strings)
        if not rows:
            print("错误：生成的字符串无法解析为有效行", file=sys.stderr)
            sys.exit(1)

        df = create_dataframe(rows)
        filename, filepath = write_to_xlsx(df)

        # 输出结果信息（文本）
        print(f"\n成功生成文件: {filename}")
        print(f"文件路径: {filepath}")
        print(f"总行数: {len(df)}")

        # 输出 JSON 结果，便于其他工具解析
        result = {
            "success": True,
            "start_id": start_id,
            "total_records": len(strings),
            "filename": filename,
            "filepath": filepath,
            "rows": len(df),
        }
        print(f"\nJSON_RESULT:{json.dumps(result, ensure_ascii=False)}")

    except Exception as exc:  # pragma: no cover - 防御性日志
        print(f"错误：{exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()



#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
设计文档生成脚本

根据需求内容生成技术设计文档。
"""
import sys
import os
import json
import re
import argparse
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional, Tuple


def sanitize_filename(name: str) -> str:
    """
    清理文件名，移除不安全字符
    
    Args:
        name: 原始名称
    
    Returns:
        清理后的安全文件名
    """
    # 保留中文、字母、数字、连字符、下划线、空格
    # 将其他字符替换为下划线
    safe_name = re.sub(r'[^\w\s\u4e00-\u9fff-]', '_', name)
    # 移除首尾空格和下划线
    safe_name = safe_name.strip(' _')
    # 将连续空格和下划线替换为单个下划线
    safe_name = re.sub(r'[\s_]+', '_', safe_name)
    return safe_name


def extract_requirements_from_zentao(task_detail: Dict[str, Any]) -> Dict[str, str]:
    """
    从禅道任务详情中提取需求信息
    
    Args:
        task_detail: 禅道任务详情字典
    
    Returns:
        包含需求信息的字典
    """
    return {
        "title": task_detail.get("name", ""),
        "description": task_detail.get("desc", ""),
        "task_id": str(task_detail.get("id", "")),
        "status": task_detail.get("status", ""),
        "priority": task_detail.get("pri", ""),
        "assigned_to": task_detail.get("assignedTo", ""),
    }


def extract_task_name_from_markdown(filepath: str) -> str:
    """
    从 markdown 文件路径提取任务名（去掉扩展名）
    
    Args:
        filepath: markdown 文件路径
    
    Returns:
        任务名
    """
    filename = os.path.basename(filepath)
    # 去掉扩展名
    name = os.path.splitext(filename)[0]
    return name


def analyze_requirements(requirements: Dict[str, str]) -> Dict[str, Any]:
    """
    分析需求内容，提取项目名和代码需求
    
    Args:
        requirements: 需求信息字典
    
    Returns:
        分析结果字典，包含：
        - has_project_name: 是否有项目名
        - project_name: 项目名（如有）
        - has_code_requirement: 是否有代码需求
        - needs_uml: 是否需要生成 UML
    """
    description = requirements.get("description", "").lower()
    title = requirements.get("title", "").lower()
    full_text = f"{title} {description}"
    
    # 提取项目名（常见模式）
    project_patterns = [
        r'项目[：:]\s*([^\s，,。\n]+)',
        r'项目名[称]?[：:]\s*([^\s，,。\n]+)',
        r'([a-zA-Z0-9_-]+)\s*项目',
        r'项目\s*([a-zA-Z0-9_-]+)',
    ]
    
    project_name = None
    for pattern in project_patterns:
        match = re.search(pattern, full_text, re.IGNORECASE)
        if match:
            project_name = match.group(1).strip()
            break
    
    # 判断是否有代码需求
    code_keywords = [
        '开发', '编码', '代码', '脚本', '系统', '功能实现',
        'api', '接口', '模块', '组件', '程序', '软件',
        '架构', '设计模式', '数据库', '前端', '后端'
    ]
    
    has_code_requirement = any(keyword in full_text for keyword in code_keywords)
    
    # 判断是否需要 UML
    needs_uml = False
    if project_name:
        # 有项目名，需要验证匹配，验证通过后生成 UML
        needs_uml = True
    elif has_code_requirement:
        # 没有项目名但有代码需求（脚本或小系统），需要 UML
        needs_uml = True
    
    return {
        "has_project_name": project_name is not None,
        "project_name": project_name,
        "has_code_requirement": has_code_requirement,
        "needs_uml": needs_uml
    }


def normalize_name(name: str) -> str:
    """
    标准化名称，用于比较（忽略大小写、连字符、下划线等）
    
    Args:
        name: 原始名称
    
    Returns:
        标准化后的名称
    """
    if not name:
        return ""
    # 转小写，移除连字符、下划线、空格
    normalized = re.sub(r'[-_\s]', '', name.lower())
    return normalized


def find_git_root(start_path: str = None) -> Optional[str]:
    """
    查找 Git 仓库根目录（在当前目录、上级或上上级）
    
    Args:
        start_path: 起始路径（默认当前目录）
    
    Returns:
        Git 根目录路径，如未找到返回 None
    """
    if start_path is None:
        start_path = os.getcwd()
    
    current = os.path.abspath(start_path)
    
    # 检查当前目录、上级、上上级
    for _ in range(3):
        git_dir = os.path.join(current, '.git')
        if os.path.exists(git_dir):
            return current
        parent = os.path.dirname(current)
        if parent == current:  # 已到根目录
            break
        current = parent
    
    return None


def get_project_name_from_git(git_root: str) -> Optional[str]:
    """
    从 Git 配置中获取项目名
    
    Args:
        git_root: Git 根目录
    
    Returns:
        项目名（如能找到）
    """
    # 方法1: 从 .git/config 读取 remote.origin.url
    config_path = os.path.join(git_root, '.git', 'config')
    if os.path.exists(config_path):
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                content = f.read()
                # 查找 remote.origin.url
                match = re.search(r'\[remote\s+"origin"\]\s+url\s*=\s*(.+)', content)
                if match:
                    url = match.group(1).strip()
                    # 从 URL 提取项目名
                    # 例如: https://github.com/user/repo.git -> repo
                    # 或: git@github.com:user/repo.git -> repo
                    repo_match = re.search(r'[:/]([^/]+?)(?:\.git)?/?$', url)
                    if repo_match:
                        return repo_match.group(1)
        except Exception:
            pass
    
    # 方法2: 使用文件夹名作为项目名
    return os.path.basename(git_root)


def verify_project_match(project_name: str) -> Tuple[bool, Optional[str]]:
    """
    验证需求中的项目名是否与当前文件夹匹配
    
    Args:
        project_name: 需求中的项目名
    
    Returns:
        (是否匹配, 当前项目名或错误信息) 元组
    """
    if not project_name:
        return True, None  # 没有项目名，无需验证
    
    current_dir = os.getcwd()
    current_dir_name = os.path.basename(current_dir)
    
    # 方法1: 比较文件夹名
    normalized_required = normalize_name(project_name)
    normalized_current = normalize_name(current_dir_name)
    
    if normalized_required == normalized_current:
        return True, current_dir_name
    
    # 方法2: 查找 Git 根目录
    git_root = find_git_root()
    if git_root:
        git_project_name = get_project_name_from_git(git_root)
        if git_project_name:
            normalized_git = normalize_name(git_project_name)
            if normalized_required == normalized_git:
                return True, git_project_name
    
    # 不匹配
    return False, current_dir_name


def generate_document_sections(requirements: Dict[str, str]) -> Dict[str, str]:
    """
    生成文档各章节内容
    
    Args:
        requirements: 需求信息字典
    
    Returns:
        各章节内容字典
    """
    title = requirements.get("title", "未命名功能")
    description = requirements.get("description", "")
    task_id = requirements.get("task_id", "")
    
    sections = {
        "background": f"""## Background & Motivation

{description}

**任务ID**: {task_id}
**状态**: {requirements.get('status', '')}
**优先级**: {requirements.get('priority', '')}
**负责人**: {requirements.get('assigned_to', '')}
""",
        "goals": """## Goals & Non-Goals

### Goals
- [待补充]

### Non-Goals
- [待补充]
""",
        "high_level": """## High-Level Design

### 架构概述
[待补充架构设计说明]

### 核心组件
- [待补充组件列表]
""",
        "detailed": """## Detailed Design

### 数据模型
[待补充数据模型设计]

### API 设计
[待补充 API 接口设计]

### 业务流程
[待补充业务流程说明]
""",
        "alternatives": """## Alternatives Considered

### 方案对比
[待补充替代方案分析]
""",
        "risks": """## Risks & Mitigations

### 潜在风险
- [待补充风险点]

### 缓解措施
- [待补充缓解方案]
""",
        "timeline": """## Timeline

### 开发计划
- [待补充时间线]
"""
    }
    
    return sections


def determine_base_path(specified_path: Optional[str] = None) -> str:
    """
    确定输出基础路径（按优先级规则）
    
    优先级：
    1. 用户指定路径
    2. 全局 rule 指定的文件夹（当前为 AI_GENERAL/）
    3. 当前文件夹的 doc/design/
    4. 默认：AI_GENERAL/design/
    
    Args:
        specified_path: 用户指定的路径
    
    Returns:
        输出基础目录路径
    """
    if specified_path:
        return os.path.abspath(specified_path)
    
    # 检查当前目录是否有 doc/design/
    current_dir = os.getcwd()
    doc_design = os.path.join(current_dir, "doc", "design")
    if os.path.exists(os.path.dirname(doc_design)):
        return doc_design
    
    # 默认：AI_GENERAL/design/
    project_root = os.getcwd()
    return os.path.join(project_root, "AI_GENERAL", "design")


def generate_document(
    requirements: Dict[str, str],
    task_name: str,
    base_path: Optional[str] = None
) -> Tuple[str, str]:
    """
    生成完整的设计文档
    
    Args:
        requirements: 需求信息字典
        task_name: 任务名（用于文件夹命名）
        base_path: 输出基础路径（可选）
    
    Returns:
        (文件夹路径, 文件路径) 元组
    """
    sections = generate_document_sections(requirements)
    title = requirements.get("title", "未命名功能")
    task_id = requirements.get("task_id", "")
    
    # 生成文档内容
    doc_content = f"""# {title}

> 本文档由设计文档生成器自动生成
> 生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

{sections['background']}

{sections['goals']}

{sections['high_level']}

{sections['detailed']}

{sections['alternatives']}

{sections['risks']}

{sections['timeline']}
"""
    
    # 确定基础路径
    base_dir = determine_base_path(base_path)
    os.makedirs(base_dir, exist_ok=True)
    
    # 生成文件夹名：任务名-时间戳
    safe_task_name = sanitize_filename(task_name)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    folder_name = f"{safe_task_name}-{timestamp}"
    folder_path = os.path.join(base_dir, folder_name)
    
    # 创建文件夹
    os.makedirs(folder_path, exist_ok=True)
    
    # 保存文档文件
    filename = "design.md"
    filepath = os.path.join(folder_path, filename)
    
    # 保存文件（UTF-8编码）
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(doc_content)
    
    return os.path.abspath(folder_path), os.path.abspath(filepath)


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="生成技术设计文档",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        '--requirements', '-r',
        type=str,
        help='需求内容 JSON 字符串或文件路径'
    )
    parser.add_argument(
        '--output', '-o',
        type=str,
        help='输出基础路径（可选）'
    )
    parser.add_argument(
        '--task-detail',
        type=str,
        help='禅道任务详情 JSON 字符串或文件路径（如从 zentao-task-reader 获取）'
    )
    parser.add_argument(
        '--task-name',
        type=str,
        required=True,
        help='任务名（用于文件夹命名）'
    )
    parser.add_argument(
        '--markdown-path',
        type=str,
        help='Markdown 文件路径（用于提取任务名）'
    )
    parser.add_argument(
        '--skip-verification',
        action='store_true',
        help='跳过项目匹配验证（用于测试）'
    )
    
    args = parser.parse_args()
    
    try:
        # 确定任务名
        task_name = args.task_name
        if args.markdown_path:
            # 如果提供了 markdown 路径，使用文件名作为任务名
            task_name = extract_task_name_from_markdown(args.markdown_path)
        
        # 解析需求内容
        if args.task_detail:
            # 从禅道任务详情提取
            if os.path.exists(args.task_detail):
                with open(args.task_detail, 'r', encoding='utf-8') as f:
                    task_detail = json.load(f)
            else:
                task_detail = json.loads(args.task_detail)
            
            requirements = extract_requirements_from_zentao(task_detail)
            # 如果未指定任务名，使用任务标题
            if not args.task_name and not args.markdown_path:
                task_name = requirements.get("title", "未命名任务")
        elif args.requirements:
            # 从需求 JSON 提取
            if os.path.exists(args.requirements):
                with open(args.requirements, 'r', encoding='utf-8') as f:
                    requirements = json.load(f)
            else:
                requirements = json.loads(args.requirements)
        else:
            # 从标准输入读取
            input_data = sys.stdin.read()
            if not input_data.strip():
                print("错误：未提供需求内容", file=sys.stderr)
                sys.exit(1)
            requirements = json.loads(input_data)
        
        # 分析需求
        analysis = analyze_requirements(requirements)
        
        # 项目匹配验证（如果有项目名且未跳过验证）
        if analysis["has_project_name"] and not args.skip_verification:
            is_match, current_project = verify_project_match(analysis["project_name"])
            if not is_match:
                error_msg = (
                    f"错误：需求中的项目名与当前文件夹不匹配\n"
                    f"需求项目名：{analysis['project_name']}\n"
                    f"当前文件夹：{current_project}\n"
                    f"请切换到正确的项目目录后重试"
                )
                print(error_msg, file=sys.stderr)
                error_result = {
                    "success": False,
                    "error": "项目名不匹配",
                    "required_project": analysis["project_name"],
                    "current_project": current_project
                }
                print(f"\nJSON_RESULT:{json.dumps(error_result, ensure_ascii=False)}")
                sys.exit(1)
        
        # 生成文档
        folder_path, filepath = generate_document(requirements, task_name, args.output)
        
        # 输出结果
        result = {
            "success": True,
            "folder_path": folder_path,
            "filepath": filepath,
            "filename": os.path.basename(filepath),
            "folder_name": os.path.basename(folder_path),
            "title": requirements.get("title", ""),
            "needs_uml": analysis["needs_uml"],
            "has_project_name": analysis["has_project_name"],
            "project_name": analysis.get("project_name")
        }
        
        print(f"设计文档已生成")
        print(f"文件夹: {folder_path}")
        print(f"文件: {filepath}")
        if analysis["needs_uml"]:
            print(f"注意：需要生成 UML 图表")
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


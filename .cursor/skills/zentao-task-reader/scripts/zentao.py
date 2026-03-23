#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
禅道 API 操作类
提供静态接口用于操作禅道系统
"""
import requests
from typing import Optional, Dict, Any

# 基础配置
_base_url: Optional[str] = None
_token: Optional[str] = None


class zentao:
    """禅道主静态类"""
    
    @staticmethod
    def configure(base_url: str, token: Optional[str] = None):
        """配置禅道基础URL和Token"""
        global _base_url, _token
        if not base_url or not base_url.strip():
            raise ValueError("base_url 不能为空")
        _base_url = base_url.rstrip('/')
        _token = token
    
    @staticmethod
    def token(account: str, password: str) -> str:
        """获取Token"""
        if not account or not account.strip():
            raise ValueError("account 不能为空")
        if not password or not password.strip():
            raise ValueError("password 不能为空")
        
        if not _base_url:
            raise ValueError("请先调用 zentao.configure() 配置基础URL")
        
        url = f"{_base_url}/api.php/v1/tokens"
        data = {"account": account, "password": password}
        headers = {'Content-Type': 'application/json'}
        
        try:
            response = requests.post(url, json=data, headers=headers, timeout=30)
            
            if response.status_code >= 400:
                error_msg = f"HTTP {response.status_code}"
                try:
                    error_data = response.json()
                    if isinstance(error_data, dict):
                        error_msg = error_data.get('error') or error_data.get('message', error_msg)
                except (ValueError, requests.exceptions.JSONDecodeError):
                    if response.text:
                        error_msg = response.text[:200]
                raise ValueError(f"获取Token失败: {error_msg}")
            
            if not response.text or not response.text.strip():
                raise ValueError("服务器返回空响应")
            
            result = response.json()
            token_value = result.get('token')
            if not token_value:
                raise ValueError(f"响应中未找到token字段: {result}")
            
            global _token
            _token = token_value
            return token_value
            
        except ValueError:
            raise
        except requests.exceptions.RequestException as e:
            raise ValueError(f"网络请求失败: {str(e)}")
    
    @staticmethod
    def get_detail(task_id: int) -> Dict[str, Any]:
        """获取任务详情"""
        if task_id is None:
            raise ValueError("task_id 不能为None")
        
        if not _base_url:
            raise ValueError("请先调用 zentao.configure() 配置基础URL")
        
        url = f"{_base_url}/api.php/v1/tasks/{task_id}"
        headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json',
        }
        if _token:
            headers['Token'] = _token
        
        try:
            response = requests.get(url, headers=headers, timeout=30)
            
            if response.status_code >= 400:
                error_msg = f"HTTP {response.status_code}"
                try:
                    error_data = response.json()
                    if isinstance(error_data, dict):
                        error_msg = error_data.get('error') or error_data.get('message', error_msg)
                except (ValueError, requests.exceptions.JSONDecodeError):
                    if response.text:
                        error_msg = response.text[:200]
                raise ValueError(f"请求失败: {error_msg}")
            
            if not response.text or not response.text.strip():
                raise ValueError("服务器返回空响应")
            
            return response.json()
            
        except ValueError:
            raise
        except requests.exceptions.RequestException as e:
            raise ValueError(f"网络请求失败: {str(e)}")


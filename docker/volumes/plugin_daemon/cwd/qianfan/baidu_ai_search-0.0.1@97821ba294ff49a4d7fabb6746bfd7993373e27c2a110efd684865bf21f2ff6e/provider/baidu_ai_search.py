"""Baidu AI搜索工具提供者模块"""
from typing import Any, Dict
import logging
from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError


class BaiduWebSearchProvider(ToolProvider):
    """Baidu AI搜索工具提供者类"""
    
    def __init__(self, *args, **kwargs):
        """初始化搜索工具提供者"""
        super().__init__(*args, **kwargs)

    def _validate_credentials(self, credentials: Dict[str, Any]) -> None:
        """简化后的凭证验证（仅检查API Key存在性）"""
        api_key = credentials.get("api_key", "").strip()
        if not api_key:
            raise ToolProviderCredentialValidationError("API Key is required")




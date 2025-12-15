"""智能搜索工具模块"""
from collections.abc import Generator
from typing import Any
import requests
import logging
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

logger = logging.getLogger(__name__)

class SmartSearchTool(Tool):
    """智能搜索工具类"""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.api_url = "https://qianfan.baidubce.com/v2/ai_search/chat/completions"
        
        # 从runtime获取credentials
        runtime = kwargs.get('runtime')
        self.credentials = runtime.credentials if runtime and hasattr(runtime, 'credentials') else {}
        
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        query = tool_parameters.get("query", "")
        if not query:
            yield self.create_text_message("搜索查询不能为空")
            return
            
        try:
            api_key = self.credentials.get("api_key")
            if not api_key:
                yield self.create_text_message("未配置有效的API Key")
                return
                
            response = self._call_smart_search(query, api_key, tool_parameters)
            yield self._process_response(response)
            
        except Exception as e:
            logger.error(f"智能搜索失败: {str(e)}", exc_info=True)
            yield self.create_text_message(f"智能搜索服务暂时不可用: {str(e)}")

    def _call_smart_search(self, query: str, api_key: str, tool_parameters: dict) -> dict:
        """调用智能搜索生成API"""
        # 清理API Key中的空格和多余的Bearer前缀
        clean_api_key = api_key.replace("Bearer", "").strip()
        clean_api_key = clean_api_key.strip()
        headers = {
            "Content-Type": "application/json",
            "X-Appbuilder-Authorization": f"Bearer {clean_api_key}",  # 使用示例中的正确头
            "X-Appbuilder-From": "dify"
        }

        payload = {
            "messages": [{
                "content": query,
                "role": "user"
            }],
            "model": tool_parameters.get("model", "ERNIE-Bot"),
            "instruction": tool_parameters.get("instruction", ""),
            "temperature": tool_parameters.get("temperature", 0.8),
            "top_p": tool_parameters.get("top_p", 0.8),
            "resource_type_filter": tool_parameters.get("resource_type_filter", [{"type": "web", "top_k": 5}])
        }
        
        response = requests.post(
            "https://qianfan.baidubce.com/v2/ai_search/chat/completions",
            headers=headers,
            json=payload,
        )
        response.raise_for_status()
        return response.json()

    def _process_response(self, response: dict) -> ToolInvokeMessage:
        # 直接返回原始响应数据，不进行任何格式转换
        if not response:
            return self.create_text_message("响应为空")
            
        # 直接返回原始响应结构
        return self.create_json_message(response)
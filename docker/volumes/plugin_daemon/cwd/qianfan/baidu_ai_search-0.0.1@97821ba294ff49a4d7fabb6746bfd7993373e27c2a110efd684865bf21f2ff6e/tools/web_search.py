"""百度网页搜索工具模块"""
from collections.abc import Generator
from typing import Any, Optional, Dict
import requests
import logging

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

logger = logging.getLogger(__name__)

class BaiduWebSearchTool(Tool):
    """百度网页搜索工具类"""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.api_url = "https://qianfan.baidubce.com/v2/ai_search/web_search"
        
        # 正确获取credentials：从runtime对象中获取
        runtime = kwargs.get('runtime')
        if runtime and hasattr(runtime, 'credentials'):
            self.credentials = runtime.credentials
        else:
            self.credentials = {}
        
        
    def _invoke(self, tool_parameters: Dict[str, Any]) -> Generator[ToolInvokeMessage]:
        query = tool_parameters.get("query", "")
        search_mode = tool_parameters.get("search_mode", "baidu_search_v2")  # 支持不同搜索引擎版本
        top_k = tool_parameters.get("top_k", 10)  # 默认返回10条结果
        
        if not query:
            yield self.create_text_message("搜索查询不能为空")
            return
            
        try:
            api_key = self.credentials.get("api_key")
            if not api_key:
                yield self.create_text_message("未配置有效的API Key")
                return
                
            response = self._call_baidu_search(query, api_key, search_mode, top_k)
            yield self._process_response(response)
            
        except requests.exceptions.RequestException as e:
            logger.error(f"百度搜索API请求失败: {str(e)}")
            yield self.create_text_message(f"网络请求失败: {str(e)}")
        except Exception as e:
            logger.error(f"百度搜索处理失败: {str(e)}", exc_info=True)
            yield self.create_text_message(f"搜索服务暂时不可用: {str(e)}")

    def _call_baidu_search(self, query: str, api_key: str, search_mode: str, top_k: int) -> dict:
        """调用百度搜索API（支持资源类型过滤）"""
        # 清理API Key中的空格和多余的Bearer前缀
        clean_api_key = api_key.replace("Bearer", "").strip()
        clean_api_key = clean_api_key.strip()
        headers = {
            "Content-Type": "application/json",
            "X-Appbuilder-Authorization": f"Bearer {clean_api_key}",  # 使用示例中的正确头
            "X-Appbuilder-From": "dify"
        }
        
        # 设置资源类型过滤器
        resource_type_filter = [{"type": "web", "top_k": top_k}]
        
        payload = {
            "messages": [
                {
                    "content": query,
                    "role": "user"
                }
            ],
            "search_source": "baidu_search_v2",  # 固定使用V2版本
            "resource_type_filter": resource_type_filter
        }
        
        response = requests.post(
            self.api_url,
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

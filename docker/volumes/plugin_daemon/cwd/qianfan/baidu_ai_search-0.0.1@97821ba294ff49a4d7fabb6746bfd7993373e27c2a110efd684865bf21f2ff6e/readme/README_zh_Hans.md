# 百度AI搜索

## 概述

百度AI搜索插件为Dify平台提供强大的搜索能力，支持基础搜索和智能搜索生成两种模式。

## 快速开始

### 获取API Key

1. 访问[百度千帆平台](https://console.bce.baidu.com/qianfan/ais/console/apiKey)
2. 注册或登录您的账号
3. 创建API Key
4. 在Dify工具配置中添加您的API Key

## 功能说明

### 百度搜索

**功能概述**  
可根据用户输入query，搜索全网实时信息，并返回摘要、网址等信息。

**参数说明**

| 参数 | 类型 | 必填 | 描述 |
|------|------|------|------|
| `query` | string | 是 | 搜索查询关键词或短语，用于指定需要搜索的内容。支持自然语言查询，可以包含多个关键词。Agent应该根据用户意图构建合适的查询语句，确保搜索结果的准确性和相关性 |
| `resource_type_filter` | array | 否 | 指定搜索资源的类型和每种类型返回的结果数量。默认配置为[{"type": "web","top_k": 10}]，表示只返回网页类型的搜索结果，且最多返回10条 |

**示例代码**
```python
# 基础搜索
result = tools.baidu_web_search(query="北京有哪些旅游景区")

# 自定义资源过滤
result = tools.baidu_web_search(
    query="北京有哪些旅游景区",
    resource_type_filter=[{"type": "web", "top_k": 5}]
)
```

### 智能搜索生成

**功能概述**  
可根据用户输入query搜索全网实时信息后，并进行智能总结回答。

**参数说明**

| 参数 | 类型 | 必填 | 描述                                                                               |
|------|------|------|----------------------------------------------------------------------------------|
| `query` | string | 是 | 搜索查询关键词或短语，用于指定需要搜索的内容。支持自然语言查询，可以包含多个关键词。Agent应该根据用户意图构建合适的查询语句，确保搜索结果的准确性和相关性  |
| `model` | string | 否 | 指定使用LLM模型进行搜索结果总结。空字符串时为百度基础搜索，直接返回原始结果；如"ERNIE-3.5-8K"时，使用对应大模型进行智能总结，模型文档：[百度千帆模型列表](https://cloud.baidu.com/doc/qianfan/s/rmh4stp0j)     |
| `instruction` | string | 否 | 用于控制搜索结果输出风格和格式的指令参数。如：结果排序方式、内容过滤条件、输出格式等。当未指定时，将使用默认的搜索结果展示方式                  |
| `temperature` | float | 否 | 控制模型输出随机性的采样参数，取值范围为(0, 1]。默认值为1e-10。该参数仅在model参数指定了LLM模型时生效                     |
| `top_p` | float | 否 | 控制模型输出多样性的核采样参数，默认值为1e-10。该参数仅在model参数指定了LLM模型时生效                                |
| `resource_type_filter` | array | 否 | 指定搜索资源的类型和每种类型返回的结果数量。默认配置为[{"type": "web","top_k": 10}]，表示只返回网页类型的搜索结果，且最多返回10条 |

**示例代码**
```python
# 基础智能搜索
result = tools.smart_search(query="北京有哪些旅游景区")

# 智能搜索生成
result = tools.smart_search(
    query="北京有哪些旅游景区",
    model="ERNIE-3.5-8K",
    instruction="请以列表形式总结关键点，按时间倒序排列",
    temperature=0.7,
    top_p=0.9,
    resource_type_filter=[{"type": "web", "top_k": 10}]
)
```

## 支持与反馈

如有任何问题或建议，请联系开发者或参考[百度千帆官方文档](https://cloud.baidu.com/doc/AppBuilder/s/amaxd2det)。
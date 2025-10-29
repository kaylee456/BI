import json
import os
from typing import List, Any, Optional, Dict

from litellm import acompletion
from genie_tool.util.log_util import timer, AsyncTimer  # 修正了 Timer 导入的大小写问题
from genie_tool.util.sensitive_detection import SensitiveWordsReplace


def _as_float(v, name: str) -> Optional[float]:
    """将输入转换为float类型，失败则返回None"""
    if v is None:
        return None
    try:
        return float(v)
    except Exception:
        # 非法值则丢弃，不传给下游
        return None


def _valid_01(v: Optional[float], zero_open: bool = True) -> Optional[float]:
    """校验值是否在[0,1]或(0,1]范围内"""
    if v is None:
        return None
    if zero_open:
        return v if (0.0 < v <= 1.0) else None
    else:
        return v if (0.0 <= v <= 1.0) else None


def _prune_sampling_params(model: str, temperature, top_p) -> Dict[str, Any]:
    """
    仅在取到合法值时才返回采样参数
    对DeepSeek模型做保守兼容处理（若值非法/可疑则不传）
    """
    out: Dict[str, Any] = {}

    # 统一转换为float并校验
    t = _as_float(temperature, "temperature")
    p = _as_float(top_p, "top_p")

    # temperature（一般允许[0,2]，仅合法时传入）
    if t is not None and 0.0 <= t <= 2.0:
        out["temperature"] = t

    # top_p（DeepSeek要求(0,1.0]，严格校验）
    p = _valid_01(p, zero_open=True)
    if p is not None:
        # 对deepseek模型做白名单处理，减少400错误
        if model.startswith("deepseek/") or "deepseek" in model:
            out["top_p"] = p
        else:
            out["top_p"] = p

    return out


@timer(key="enter")  # 修正了装饰器的大小写问题
async def ask_llm(
    messages: str | List[Any],
    model: str,
    temperature: float = None,
    top_p: float = None,  # 默认为None，除非显式传入
    stream: bool = False,
    # 自定义参数
    only_content: bool = False,
    extra_headers: Optional[dict] = None,** kwargs,
):
    """
    异步调用LLM模型的接口
    
    参数:
        messages: 输入消息，可为字符串或消息列表
        model: 模型名称
        temperature: 温度参数
        top_p: 核采样参数
        stream: 是否流式返回
        only_content: 是否只返回内容部分
        extra_headers: 额外请求头
        **kwargs: 其他额外参数
        
    返回:
        异步生成器，返回模型响应
    """
    # 1) 规范化messages格式
    if isinstance(messages, str):
        messages = [{"role": "user", "content": messages}]

    # 2) 敏感词替换（根据环境变量控制）
    if os.getenv("SENSITIVE_WORD_REPLACE", "false").lower() == "true":
        for message in messages:
            content = message.get("content")
            if isinstance(content, str):
                message["content"] = SensitiveWordsReplace.replace(content)
            else:
                # 非字符串内容先序列化再替换敏感词，再反序列化
                message["content"] = json.loads(
                    SensitiveWordsReplace.replace(json.dumps(content, ensure_ascii=False))
                )

    # 3) 裁剪采样参数（只保留合法值）
    sampling_params = _prune_sampling_params(model, temperature, top_p)

    # 4) 构造请求参数
    req_kwargs = dict(
        messages=messages,
        model=model,
        stream=stream,
        extra_headers=extra_headers,** kwargs,
    )
    req_kwargs.update(sampling_params)

    # 5) 调用模型接口
    response = await acompletion(**req_kwargs)

    # 6) 处理响应并返回
    async with AsyncTimer(key=f"exec ask_llm"):
        if stream:
            async for chunk in response:
                if only_content:
                    # 只返回内容部分
                    if (chunk.choices 
                        and chunk.choices[0]
                        and getattr(chunk.choices[0], "delta", None)
                        and getattr(chunk.choices[0].delta, "content", None)):
                        yield chunk.choices[0].delta.content
                else:
                    yield chunk
        else:
            # 非流式返回
            yield response.choices[0].message.content if only_content else response


if __name__ == "__main__":  # 修正了入口判断的语法错误
    pass
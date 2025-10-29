#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试OpenAI API密钥配置
"""
import os
from dotenv import load_dotenv

# 加载.env文件
load_dotenv()

print("=== OpenAI API 配置测试 ===")
print(f"OPENAI_API_KEY: {os.getenv('OPENAI_API_KEY', '未设置')}")
print(f"OPENAI_BASE_URL: {os.getenv('OPENAI_BASE_URL', '未设置')}")

try:
    from openai import OpenAI
    
    # 初始化客户端
    client = OpenAI()
    
    print("\n✅ OpenAI客户端初始化成功!")
    print(f"API密钥: {client.api_key[:10]}..." if client.api_key else "未设置")
    print(f"基础URL: {client.base_url}")
    
    # 测试一个简单的API调用
    print("\n正在测试API连接...")
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[{"role": "user", "content": "Hello, this is a test."}],
        max_tokens=10
    )
    
    print("✅ API调用成功!")
    print(f"响应: {response.choices[0].message.content}")
    
except ImportError as e:
    print(f"❌ 导入错误: {e}")
    print("请安装openai库: pip install openai")
except Exception as e:
    print(f"❌ API调用错误: {e}")
    print("请检查API密钥和网络连接")

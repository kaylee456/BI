#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单的API密钥测试脚本
"""
import os

print("=== OpenAI API 配置测试 ===")
print(f"OPENAI_API_KEY: {os.getenv('OPENAI_API_KEY', '未设置')}")
print(f"OPENAI_BASE_URL: {os.getenv('OPENAI_BASE_URL', '未设置')}")

# 检查环境变量是否设置
if os.getenv('OPENAI_API_KEY'):
    print("\n✅ OPENAI_API_KEY 环境变量已正确设置!")
    print("现在可以运行您的应用程序了。")
else:
    print("\n❌ OPENAI_API_KEY 环境变量未设置!")
    print("请运行以下命令设置环境变量:")
    print("export OPENAI_API_KEY='sk-680d1829c6db467d8e0aa247ccef2d50'")
    print("export OPENAI_BASE_URL='https://api.deepseek.com'")

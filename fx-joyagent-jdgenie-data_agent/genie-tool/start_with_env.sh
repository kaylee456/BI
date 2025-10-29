#!/bin/bash

# 设置OpenAI API环境变量
export OPENAI_API_KEY="sk-680d1829c6db467d8e0aa247ccef2d50"
export OPENAI_BASE_URL="https://api.deepseek.com"

echo "环境变量已设置:"
echo "OPENAI_API_KEY: $OPENAI_API_KEY"
echo "OPENAI_BASE_URL: $OPENAI_BASE_URL"

# 运行Python服务器
echo "启动服务器..."
python server.py

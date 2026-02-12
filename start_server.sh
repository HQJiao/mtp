#!/bin/bash
# 启动服务脚本

echo "启动 LangGraph Backend 服务..."
echo "项目路径: $(pwd)"

# 检查Python环境
if ! command -v python3 &> /dev/null; then
    echo "错误: 未找到 python3"
    exit 1
fi

# 检查uvicorn
if ! python3 -c "import uvicorn" &> /dev/null; then
    echo "错误: 未安装 uvicorn，请运行: pip install uvicorn"
    exit 1
fi

# 启动服务
python3 main.py

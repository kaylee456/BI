# # 前端构建阶段
# FROM docker.m.daocloud.io/library/node:20-alpine as frontend-builder
# WORKDIR /app
# RUN npm install -g pnpm
# COPY ui/package.json ./
# RUN npm config set registry https://registry.npmmirror.com
# RUN pnpm install
# COPY ui/ .
# RUN pnpm build

# # 后端构建阶段
# FROM docker.m.daocloud.io/library/maven:3.8-openjdk-17 as backend-builder
# WORKDIR /app
# COPY genie-backend/pom.xml .
# COPY genie-backend/src ./src
# COPY genie-backend/build.sh genie-backend/start.sh ./
# RUN chmod +x build.sh start.sh
# RUN ./build.sh

# # Python 环境准备阶段
# FROM docker.m.daocloud.io/library/python:3.11-slim as python-base
# WORKDIR /app

# RUN rm /etc/apt/sources.list.d/* && echo 'deb https://mirrors.aliyun.com/debian/ bookworm main contrib non-free non-free-firmware' \
#       > /etc/apt/sources.list && \
#     echo 'deb https://mirrors.aliyun.com/debian-security bookworm-security main contrib non-free non-free-firmware' \
#       >> /etc/apt/sources.list && \
#     echo 'deb https://mirrors.aliyun.com/debian/ bookworm-updates main contrib non-free non-free-firmware' \
#       >> /etc/apt/sources.list

# RUN apt-get clean && \
#     apt-get update && \
#     apt-get install -y --no-install-recommends \
#     build-essential \
#     netcat-openbsd \
#     procps \
#     curl \
#     && rm -rf /var/lib/apt/lists/*
# RUN pip install uv

# # 最终运行阶段
# FROM docker.m.daocloud.io/library/python:3.11-slim

# # 安装系统依赖
# RUN rm /etc/apt/sources.list.d/* && echo 'deb https://mirrors.aliyun.com/debian/ bookworm main contrib non-free non-free-firmware' \
#       > /etc/apt/sources.list && \
#     echo 'deb https://mirrors.aliyun.com/debian-security bookworm-security main contrib non-free non-free-firmware' \
#       >> /etc/apt/sources.list && \
#     echo 'deb https://mirrors.aliyun.com/debian/ bookworm-updates main contrib non-free non-free-firmware' \
#       >> /etc/apt/sources.list
# RUN apt-get clean && \
#     apt-get update && \
#     apt-get install -y --no-install-recommends \
#     openjdk-17-jre-headless \
#     netcat-openbsd \
#     procps \
#     curl \
#     nodejs \
#     npm \
#     && rm -rf /var/lib/apt/lists/* \
#     && npm install -g pnpm

# # 设置工作目录
# WORKDIR /app

# # 复制前端构建产物
# COPY --from=frontend-builder /app/dist /app/ui/dist
# COPY --from=frontend-builder /app/package.json /app/ui/package.json
# COPY --from=frontend-builder /app/node_modules /app/ui/node_modules

# # 复制后端构建产物
# COPY --from=backend-builder /app/target /app/backend/target
# COPY genie-backend/start.sh /app/backend/
# RUN chmod +x /app/backend/start.sh

# # 复制 Python 工具和依赖
# COPY --from=python-base /usr/local/lib/python3.11 /usr/local/lib/python3.11
# COPY --from=python-base /usr/local/bin/uv /usr/local/bin/uv

# # 复制 genie-client
# WORKDIR /app/client
# COPY genie-client/pyproject.toml genie-client/uv.lock ./
# COPY genie-client/app ./app
# COPY genie-client/main.py genie-client/server.py genie-client/start.sh ./
# RUN chmod +x start.sh && \
#     uv venv .venv && \
#     . .venv/bin/activate && \
#     export UV_DEFAULT_INDEX="https://pypi.tuna.tsinghua.edu.cn/simple" && uv sync

# # 复制 genie-tool
# WORKDIR /app/tool
# COPY genie-tool/pyproject.toml genie-tool/uv.lock ./
# COPY genie-tool/genie_tool ./genie_tool
# COPY genie-tool/server.py genie-tool/start.sh genie-tool/.env_template ./

# # 创建虚拟环境并安装依赖
# RUN chmod +x start.sh && \
#     uv venv .venv && \
#     . .venv/bin/activate && \
#     export UV_DEFAULT_INDEX="https://pypi.tuna.tsinghua.edu.cn/simple" && uv sync && \
#     mkdir -p /data/genie-tool && \
#     cp .env_template .env && \
#     python -m genie_tool.db.db_engine

# # 设置数据卷
# VOLUME ["/data/genie-tool"]

# # 复制统一启动脚本
# WORKDIR /app
# COPY start_genie.sh .
# RUN chmod +x start_genie.sh

# EXPOSE 3000 8080 1601

# # 健康检查
# HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
#     CMD curl -f http://localhost:3000 || exit 1

# # 启动所有服务
# CMD ["./start_genie.sh"]


# 前端构建阶段（使用 node:20-slim，Debian 基础）
FROM node:20-slim as frontend-builder
WORKDIR /app
RUN npm install -g pnpm
COPY ui/package.json ./
RUN npm config set registry https://registry.npmmirror.com
RUN npm cache clean --force && pnpm cache clean && pnpm install
COPY ui/ .
RUN pnpm build

# 关键：创建临时目录，让 node 和 node_modules 在同级（bin 目录下）
RUN echo "前端 node 路径: $(which node)" && \
    echo "前端 node_modules 路径: $(npm root -g)" && \
    mkdir -p /tmp/node/usr/local/nodejs/bin && \  
    cp $(which node) /tmp/node/usr/local/nodejs/bin/ && \
    # 将全局 node_modules 直接复制到 node 同级的 bin/node_modules
    cp -r $(npm root -g) /tmp/node/usr/local/nodejs/bin/node_modules/

# 后端构建阶段
FROM maven:3.8-openjdk-17-slim as backend-builder
WORKDIR /app
COPY genie-backend/pom.xml .
COPY genie-backend/src ./src
COPY genie-backend/build.sh genie-backend/start.sh ./
RUN chmod +x build.sh start.sh
RUN ./build.sh

# Python 环境准备阶段
FROM python:3.11-slim-bookworm as python-base
WORKDIR /app

# 配置 apt 源（仅保留 bookworm 源）
RUN rm -f /etc/apt/sources.list.d/* && \
    echo 'deb https://mirrors.aliyun.com/debian/ bookworm main contrib non-free non-free-firmware' > /etc/apt/sources.list && \
    echo 'deb https://mirrors.aliyun.com/debian-security/ bookworm-security main contrib non-free non-free-firmware' >> /etc/apt/sources.list && \
    echo 'deb https://mirrors.aliyun.com/debian/ bookworm-updates main contrib non-free non-free-firmware' >> /etc/apt/sources.list

# 安装 Python 依赖，添加 --fix-broken 修复依赖冲突
RUN apt-get clean && \
    apt-get update -y && \
    apt-get install -y --no-install-recommends --fix-broken \
    build-essential \
    netcat-openbsd \
    procps \
    curl && \
    rm -rf /var/lib/apt/lists/*

RUN pip install uv -i https://pypi.tuna.tsinghua.edu.cn/simple


# 最终运行阶段
FROM python:3.11-slim-bookworm

# 配置与基础镜像一致的 apt 源（不变）
RUN rm -f /etc/apt/sources.list.d/* && \
    echo 'deb https://mirrors.aliyun.com/debian/ bookworm main contrib non-free non-free-firmware' > /etc/apt/sources.list && \
    echo 'deb https://mirrors.aliyun.com/debian-security/ bookworm-security main contrib non-free non-free-firmware' >> /etc/apt/sources.list && \
    echo 'deb https://mirrors.aliyun.com/debian/ bookworm-updates main contrib non-free non-free-firmware' >> /etc/apt/sources.list

# 安装系统依赖（新增 libstdc++6 和 libgcc1，移除原有的 nodejs/npm）
RUN apt-get clean && \
    apt-get update -y && \
    apt-get install -y --no-install-recommends --fix-broken \
    openjdk-17-jre-headless \
    netcat-openbsd \
    procps \
    curl \
    libstdc++6 \  
    libgcc1 && \   
    rm -rf /var/lib/apt/lists/*

# 1. 从前端复制 node 及同级的 node_modules（路径：/usr/local/nodejs/bin/）
COPY --from=frontend-builder /tmp/node/usr/local/nodejs/bin /usr/local/nodejs/bin/

# 2. 关键修改：PATH 中添加 npm 脚本所在目录
# 解释：/usr/local/nodejs/bin/node_modules/npm/bin 包含 npm 可执行脚本
ENV PATH="\
/usr/local/nodejs/bin:\
/usr/local/nodejs/bin/node_modules/npm/bin:\
${PATH}"

# 3. 分步验证：此时 Shell 能找到 npm 命令
RUN echo "检查 node 文件：$(ls -l /usr/local/nodejs/bin/node)" && \
    echo "检查 npm 脚本目录：$(ls -l /usr/local/nodejs/bin/node_modules/npm/bin)" && \  
    chmod +x /usr/local/nodejs/bin/node && \
    chmod +x /usr/local/nodejs/bin/node_modules/npm/bin/* && \  
    node -v && \  
    npm -v && \   
    npm install -g pnpm
# 设置工作目录
WORKDIR /app

# 复制前端构建产物
COPY --from=frontend-builder /app/dist /app/ui/dist
COPY --from=frontend-builder /app/package.json /app/ui/package.json
COPY --from=frontend-builder /app/node_modules /app/ui/node_modules

# 复制后端构建产物
COPY --from=backend-builder /app/target /app/backend/target
COPY genie-backend/start.sh /app/backend/
RUN chmod +x /app/backend/start.sh

# 复制 Python 工具和依赖
COPY --from=python-base /usr/local/lib/python3.11 /usr/local/lib/python3.11
COPY --from=python-base /usr/local/bin/uv /usr/local/bin/uv

# 复制 genie-client
WORKDIR /app/client
COPY genie-client/pyproject.toml genie-client/uv.lock ./
COPY genie-client/app ./app
COPY genie-client/main.py genie-client/server.py genie-client/start.sh ./
RUN chmod +x start.sh && \
    uv venv .venv && \
    . .venv/bin/activate && \
    export UV_DEFAULT_INDEX="https://pypi.tuna.tsinghua.edu.cn/simple" && uv sync

# 复制 genie-tool
WORKDIR /app/tool
COPY genie-tool/pyproject.toml genie-tool/uv.lock ./
COPY genie-tool/genie_tool ./genie_tool
COPY genie-tool/server.py genie-tool/start.sh genie-tool/.env_template ./

# 创建虚拟环境并安装依赖
RUN chmod +x start.sh && \
    uv venv .venv && \
    . .venv/bin/activate && \
    export UV_DEFAULT_INDEX="https://pypi.tuna.tsinghua.edu.cn/simple" && uv sync && \
    mkdir -p /data/genie-tool && \
    cp .env_template .env && \
    python -m genie_tool.db.db_engine

# 设置数据卷
VOLUME ["/data/genie-tool"]

# 复制统一启动脚本
WORKDIR /app
COPY start_genie.sh .
RUN chmod +x start_genie.sh

EXPOSE 3000 8080 1601

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:3000 || exit 1

# 启动所有服务
CMD ["./start_genie.sh"]
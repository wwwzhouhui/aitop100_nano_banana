# AiTop100 图片AI处理工具 - Docker 部署指南

## 📋 项目概述

这是基于 AiTop100 API 的图片AI处理工具，提供图片修改、创意转换等功能。项目包含：

- **FastAPI 后端服务** (端口 8000) - 提供 API 接口和图片处理
- **Gradio 前端界面** (端口 7860) - 用户交互界面
- **nano-banana 创意玩法手册** - 46种创意玩法指南

## 🚀 快速开始

### 方式一：使用 Docker Hub 镜像 (推荐)

#### 1. 拉取镜像

```bash
docker pull wwwzhouhui569/aitop100-nano-banana:latest
```

#### 2. 运行容器

```bash
docker run -d \
  --name aitop100-nano-banana \
  -p 8000:8000 \
  -p 7860:7860 \
  -e AITOP100_TOKEN=your_token_here \
  -v $(pwd)/logs:/app/logs \
  -v $(pwd)/generated_images:/app/generated_images \
  -v $(pwd)/.env:/app/.env:ro \
  wwwzhouhui569/aitop100-nano-banana:latest
```

#### 3. 访问服务

- Gradio 前端: http://localhost:7860
- FastAPI 文档: http://localhost:8000/docs
- API 健康检查: http://localhost:8000/health

### 方式二：使用 Docker Compose

#### 1. 修改 docker-compose.yml

将 docker-compose.yml 中的镜像配置修改为：

```yaml
services:
  aitop100-app:
    image: wwwzhouhui569/aitop100-nano-banana:latest
    # 注释掉或删除 build: . 行
```

### 方式三：使用 Docker Compose 本地构建 (原方式)

1. **克隆项目并进入目录**
```bash
git clone <repository-url>
cd aitop100
```

2. **配置环境变量**
```bash
# 创建 .env 文件
echo "AITOP100_TOKEN=your_token_here" > .env
```

3. **启动服务**
```bash
docker-compose up -d
```

4. **访问服务**
- Gradio 前端: http://localhost:7860
- FastAPI 文档: http://localhost:8000/docs
- API 健康检查: http://localhost:8000/health

### 方式四：使用 Docker 本地构建

1. **构建镜像**
```bash
docker build -t aitop100-nano-banana .
```

2. **运行容器**
```bash
docker run -d \
  --name aitop100-nano-banana \
  -p 8000:8000 \
  -p 7860:7860 \
  -e AITOP100_TOKEN=your_token_here \
  -v $(pwd)/logs:/app/logs \
  -v $(pwd)/generated_images:/app/generated_images \
  -v $(pwd)/.env:/app/.env:ro \
  aitop100-nano-banana
```

## 🔧 配置说明

### 环境变量

| 变量名 | 默认值 | 说明 |
|--------|--------|------|
| `AITOP100_TOKEN` | - | AiTop100 API Token (必需) |
| `FASTAPI_PORT` | 8000 | FastAPI 服务端口 |
| `GRADIO_PORT` | 7860 | Gradio 前端端口 |
| `HOST` | 0.0.0.0 | 服务绑定地址 |
| `LOG_LEVEL` | INFO | 日志级别 |

### 端口映射

- **8000** - FastAPI API 服务
- **7860** - Gradio Web 界面

### 数据卷挂载

- `./logs:/app/logs` - 日志文件持久化
- `./generated_images:/app/generated_images` - 生成图片持久化
- `./pictures:/app/pictures` - 示例图片目录
- `./.env:/app/.env:ro` - 环境变量文件 (只读)

## 📖 使用说明

### 1. 获取 AiTop100 Token

1. 访问 [AiTop100官网](https://www.aitop100.cn)
2. 注册/登录账号
3. 获取 API Token
4. 在 `.env` 文件中配置 `AITOP100_TOKEN`

### 2. 图片处理功能

- **图片修改**: 上传图片并输入修改提示词
- **连续修改**: 可以对修改结果进行进一步处理
- **系统设置**: 在前端界面配置 Token

### 3. nano-banana 创意玩法

在前端界面的手册标签页中可以找到46种创意玩法，包括：
- 图片变手办/手办视频
- 动漫转真人
- 图片转 Funko Pop 公仔
- 高清修复
- 虚拟试妆
- 更多创意玩法...

## 🔍 故障排除

### 服务状态检查

```bash
# 检查容器状态
docker-compose ps

# 查看日志
docker-compose logs aitop100-nano-banana

# 查看实时日志
docker-compose logs -f aitop100-nano-banana
```

### 健康检查

```bash
# 检查 FastAPI 服务
curl http://localhost:8000/health

# 检查 Gradio 前端
curl http://localhost:7860/
```

### 常见问题

1. **Token 配置错误**
   - 确保 `.env` 文件中的 `AITOP100_TOKEN` 正确
   - 重启服务使配置生效

2. **端口占用**
   - 修改 `docker-compose.yml` 中的端口映射
   - 或停止占用端口的其他服务

3. **图片上传失败**
   - 检查 `generated_images` 目录权限
   - 确保有足够的磁盘空间

## 🛠 开发模式

如需开发调试，可以使用以下命令：

```bash
# 构建开发镜像
docker-compose -f docker-compose.yml build

# 以开发模式启动 (显示日志)
docker-compose up

# 进入容器调试
docker-compose exec aitop100-nano-banana bash
```

## 📝 更新日志

- **v0.0.1** - 初始版本
  - FastAPI 后端服务
  - Gradio 前端界面
  - Docker 容器化部署
  - nano-banana 创意玩法手册集成

## 🤝 支持

如有问题，请查看：
- [项目文档](./README.md)
- [nano-banana 创意玩法手册](./ZHO-nano-banana-Creation_README.md)
- [GitHub Issues](https://github.com/ZHO-ZHO-ZHO/ZHO-nano-banana-Creation/issues)
# AiTop100 Nano Banana

基于 Python requests 的 AiTop100 图片 AI 处理工具集，封装为 **FastAPI 服务端 + Gradio Web 界面**：拖一张图、写一句话，即可调用 `gemini-2.5-flash-image-preview` 完成改图，内置 46 种 nano-banana 创意玩法。

![Version](https://img.shields.io/badge/version-v0.0.1-green.svg)
![Python](https://img.shields.io/badge/Python-%3E%3D3.10-3776AB.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.116-009688.svg)
![Gradio](https://img.shields.io/badge/Gradio-%3E%3D5.44-FF7C00.svg)
![Docker](https://img.shields.io/badge/Docker-Ready-2496ED.svg)

> 两个服务组件各司其职：**FastAPI 后端**（:8000）对外提供 RESTful 接口与 Swagger 文档，**Gradio 前端**（:7860）提供开箱即用的可视化改图界面。同一套 token，既能给非技术同学点点鼠标用，也能给脚本批量调。

## 💗 赞助商

<details open>
<summary>点击折叠</summary>

<table>
  <tr>
    <td align="center" width="180">
      <a href="https://www.runninghub.ai/call-api?source=github" target="_blank">
        <img src="assets/runninghub/logo1.png" alt="RunningHub API" width="72" />
        <br />
        <strong>RunningHub API</strong>
      </a>
    </td>
    <td>
      感谢 <strong>RunningHub</strong> 赞助了本项目！RunningHub API 单一接口直连 <strong>400+ 主流大模型</strong>（Seedance、Kling、MiniMax、Nano Banana、Veo 等，8000+ 版本任选），支持 LLM、多模态、工作流及 AI 应用一站式接入。Seedance 满血版 API 接入全网骨折价，在线工具低至 <strong>0.21 元/秒</strong>，节省 <strong>60%-80%</strong> 成本！超稳定高并发、随用随充按需弹性付费，支持无限画布、ComfyUI、Agent 等在线工具从剧本到成片全链路制作，获数千家企业信赖与 500 万 C 端月活验证。通过<a href="https://www.runninghub.ai/call-api?source=github" target="_blank">此链接</a>即可免费测试 API，折扣获取与免费测试联系：<code>zhenyuedong@haima.me</code>。
    </td>
  </tr>
</table>

</details>

## 📖 项目介绍

AiTop100 的图片处理能力本身很好用，但官方只提供网页入口。本项目把它包成两层可复用的服务：

- **服务化**：FastAPI 封装上传 → 处理 → 下载全链路，多客户端共享同一个 token
- **可视化**：Gradio 界面支持拖拽上传、连续多轮编辑、提示词中英文混写
- **可编排**：附带 `client.py` SDK，三行代码接入批处理脚本
- **可交付**：Docker 镜像一键起，日志与生成图片挂载到宿主机

## 🏗️ 架构说明

项目提供两个服务组件：

1. **FastAPI 服务端**（`fastapi_nano_banana_server.py`，:8000）— RESTful API 服务，处理图片上传和 AI 处理
2. **Gradio 前端界面**（`app.py`，:7860）— 用户交互 Web 界面，集成 nano-banana 创意玩法手册

```text
浏览器 / 脚本
     │  HTTP
     ▼
Gradio (:7860)  ──┐
                  ├──► FastAPI (:8000) ──► AiTop100 API ──► gemini-2.5-flash-image-preview
client.py ────────┘         │
                            ▼
                    generated_images/ + logs/
```

## ✨ 功能特性

- ✅ **图片上传**：将本地图片转换为 base64 并上传到 AiTop100 服务器
- ✅ **AI 图片处理**：使用 `gemini-2.5-flash-image-preview` 模型进行图片修改
- ✅ **Gradio Web 界面**：用户友好的图片修改界面，支持拖拽上传
- ✅ **FastAPI 服务端**：RESTful API 接口，支持多客户端调用
- ✅ **流式响应处理**：正确处理服务器返回的流式数据
- ✅ **多语言支持**：支持中文和英文提示词
- ✅ **自动保存**：自动保存生成的图片到本地文件
- ✅ **API 文档**：自动生成的 Swagger 文档
- ✅ **nano-banana 创意玩法**：集成 46 种创意玩法手册
- ✅ **Docker 容器化**：完整的 Docker 部署方案

## 📸 界面预览

![Web 主界面](https://mypicture-1258720957.cos.ap-nanjing.myqcloud.com/Obsidian/QQ_1757150377343.png)

**Web 主界面**：拖拽上传 + 提示词输入 + 结果预览

![提示词与参数](https://mypicture-1258720957.cos.ap-nanjing.myqcloud.com/Obsidian/QQ_1757150476426.png)

![修改结果](https://mypicture-1258720957.cos.ap-nanjing.myqcloud.com/Obsidian/QQ_1757150563083.png)

**连续编辑**：第二轮提示词继续在原图基础上修改

## 🚀 快速开始

### 🐳 方式一：Docker 镜像部署（推荐）

```bash
# 拉取镜像
docker pull wwwzhouhui569/aitop100-nano-banana:latest

# 运行容器
docker run -d \
  --name aitop100-nano-banana \
  -p 8000:8000 \
  -p 7860:7860 \
  -e AITOP100_TOKEN=your_token_here \
  -v $(pwd)/logs:/app/logs \
  -v $(pwd)/generated_images:/app/generated_images \
  wwwzhouhui569/aitop100-nano-banana:latest
```

最快速启动（只跑 Web 界面）：

```bash
docker run -d --name aitop100-nano-banana -p 7860:7860 -p 8000:8000 \
  -e AITOP100_TOKEN=your_token_here \
  wwwzhouhui569/aitop100-nano-banana:latest
```

### 🛠️ 方式二：Dockerfile 本地构建

```bash
git clone <repository-url>
cd aitop100
docker build -t aitop100-nano-banana .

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

### 💻 方式三：源码启动

```bash
git clone <repository-url>
cd aitop100
pip install -r requirements.txt
```

或手动安装：

```bash
pip install fastapi uvicorn python-multipart requests pillow python-dotenv gradio
```

启动（先配好 `.env`，见下一节）：

```bash
# 方式 1：一条命令同时起 FastAPI 和 Gradio
chmod +x start_services.sh
./start_services.sh

# 方式 2：分两个终端
python3 fastapi_nano_banana_server.py   # FastAPI 后端
python3 app.py                          # Gradio 前端
```

### 访问服务

| 服务 | 地址 |
|---|---|
| Gradio Web 界面 | http://localhost:7860（推荐） |
| FastAPI API 文档 | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |
| 健康检查 | http://localhost:8000/health |

## 🔑 获取 AiTop100 Token

1. 访问 [AiTop100 官网](https://www.aitop100.cn)

   ![AiTop100 官网首页](https://mypicture-1258720957.cos.ap-nanjing.myqcloud.com/Obsidian/QQ_1757150674784.png)

2. 注册 / 登录账号

3. 获取 API Token

   浏览器 `F12` → `Application` → `Cookies`，找到 `token`（`ey` 开头的一长串值）即为 token。

   ![Cookies 中的 token](https://mypicture-1258720957.cos.ap-nanjing.myqcloud.com/Obsidian/QQ_1757150877876.png)

4. 把上面命令里的 `your_token_here` 换成该值

## ⚙️ 配置

在运行服务前，需要配置 AiTop100 API Token：

1. 复制 `.env.example` 为 `.env`

   ```bash
   cp .env.example .env
   ```

2. 或通过环境变量传递：

   ```bash
   export AITOP100_TOKEN=your_actual_token_here
   ```

```ini
# .env
AITOP100_TOKEN=your_aitop100_token_here
```

**重要**：`.env` 含敏感信息，已加入 `.gitignore`，不会被提交到版本控制。Web 界面「系统设置」页也可直接填 Token，无需改文件。

## 🎨 使用说明

### Web 界面（推荐）

1. 启动后访问 http://localhost:7860
2. 上传图片（支持拖拽）→ 输入提示词（中英文均可）→ 点「修改图片」
3. 查看结果，可在结果基础上继续下一轮修改
4. 在「设置」页配置 Token；在「📚 nano-banana 创意玩法大合集手册」里挑玩法

### 编程调用

```python
from client import AiTop100ApiClient

client = AiTop100ApiClient("http://localhost:8000")

# 上传并处理，返回生成图片的本地路径
result_path = client.upload_and_process(
    "path/to/image.jpg",
    "请在这张图片中添加一只机器猫"
)
```

## 🌐 API 接口

启动后访问 http://localhost:8000/docs 查看完整文档。

#### POST /upload — 上传图片

```bash
curl -X POST "http://localhost:8000/upload" \
     -H "accept: application/json" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@image.jpg"
```

#### POST /process — 处理图片

```bash
curl -X POST "http://localhost:8000/process" \
     -H "accept: application/json" \
     -H "Content-Type: application/json" \
     -d '{
       "message": "请在这张图片中添加一只机器猫",
       "image_url": "https://example.com/image.jpg",
       "user_id": "user123"
     }'
```

#### GET /health — 健康检查

```bash
curl -X GET "http://localhost:8000/health"
```

## 📝 客户端 SDK

```python
client = AiTop100ApiClient(base_url="http://localhost:8000")
```

| 方法 | 说明 |
|---|---|
| `health_check() -> Dict` | 检查服务器健康状态 |
| `upload_image(image_path) -> Optional[str]` | 上传图片，成功返回图片 URL |
| `process_image(message, image_url, user_id="api_client") -> Optional[Dict]` | 使用 AI 处理图片 |
| `upload_and_process(image_path, message, user_id="api_client", save_result=True) -> Optional[str]` | 上传 + 处理一站式，返回本地路径 |

## 💡 使用示例

### 基础用法

```python
from client import AiTop100ApiClient

client = AiTop100ApiClient()

# 健康检查
health = client.health_check()
print(f"服务器状态: {health['status']}")

# 上传图片
image_url = client.upload_image("my_image.jpg")

# 处理图片
result = client.process_image("添加彩虹效果", image_url)

# 一站式处理
generated_path = client.upload_and_process(
    "input.jpg",
    "请添加一只小猫咪",
    save_result=True
)
```

### 批处理

```python
from client import AiTop100ApiClient

client = AiTop100ApiClient()
images = ["img1.jpg", "img2.jpg", "img3.jpg"]
prompts = ["添加阳光", "添加花朵", "添加彩虹"]

for img, prompt in zip(images, prompts):
    result = client.upload_and_process(img, prompt)
    if result:
        print(f"✅ {img} 处理完成: {result}")
    else:
        print(f"❌ {img} 处理失败")
```

## 🧪 测试

```bash
# 健康检查
curl http://localhost:8000/health
curl http://localhost:7860/

# 容器日志
docker logs aitop100-nano-banana

# 端到端测试脚本
python3 test_server_client.py
```

## 🩺 故障排除

| 现象 | 排查方向 |
|---|---|
| 服务器启动失败 | 端口 8000 是否被占用；依赖是否装全 `pip install -r requirements.txt` |
| 图片上传失败 | 文件是否存在；格式是否支持（JPG/PNG/GIF/BMP/WebP）；大小建议 < 10MB |
| AI 处理失败 | 网络是否通；token 是否有效（`ey` 开头）；图片 URL 是否可访问 |
| 客户端连接失败 | `http://localhost:8000/health` 是否正常；防火墙；`base_url` 是否正确 |

## ⚡ 性能优化建议

1. **批量处理**：复用会话减少连接开销
2. **错误重试**：指数退避重试机制
3. **缓存**：对相同图片 URL 做本地缓存
4. **并发**：使用异步客户端提高吞吐量

## 🆚 FastAPI 服务端 vs 直接客户端

| 特性 | FastAPI 服务端 | 直接客户端 |
|------|---------------|------------|
| 使用难度 | 简单 | 需要管理 token |
| 部署方式 | 服务化 | 库调用 |
| 多客户端 | ✅ 支持 | ❌ 每个客户端各自持有 token |
| API 文档 | ✅ 自动生成 | ❌ 无 |
| 错误处理 | ✅ 统一处理 | ❌ 分散处理 |
| 监控日志 | ✅ 集中化 | ❌ 分布式 |
| 性能 | 多一次网络跳转 | 直接调用 |

## 🎯 特色功能：nano-banana 创意玩法

项目集成了 46 种创意玩法，包括但不限于：

- **图片变手办 / 手办视频** — 将照片转换为精美手办模型
- **动漫转真人** — 二次元角色真人化
- **图片转 Funko Pop 公仔** — 制作专属 Pop 公仔
- **高清修复** — 提升图片分辨率和质量
- **虚拟试妆** — 化妆效果预览
- **工业设计套图** — 马克笔、水彩、分析图生成

所有玩法都在 Web 界面「📚 nano-banana 创意玩法大合集手册」中有详细说明和现成提示词，详见 `ZHO-nano-banana-Creation_README.md`。

## 🗂️ 项目结构

```text
aitop100/
├── app.py                              # Gradio 前端 Web 界面 (端口 7860)
├── fastapi_nano_banana_server.py       # FastAPI 后端服务 (端口 8000)
├── client.py                           # FastAPI API 客户端 SDK
├── requirements.txt                    # Python 依赖包
├── start_services.sh                   # 服务启动脚本
├── Dockerfile                          # Docker 镜像构建文件
├── docker-compose.yml                  # Docker Compose 配置
├── .env.example                        # 环境变量模板
├── DOCKER_README.md                    # Docker 部署指南
├── ZHO-nano-banana-Creation_README.md  # nano-banana 创意玩法手册
├── pictures/                           # 示例图片目录
├── generated_images/                   # 生成图片保存目录
├── logs/                               # 日志文件目录
└── test_server_client.py               # 测试文件
```

## 📈 版本历史

- **v0.0.1** — 完整图片 AI 处理工具
  - ✅ FastAPI 后端服务（:8000）
  - ✅ Gradio Web 前端界面（:7860）
  - ✅ nano-banana 创意玩法手册集成（46 种玩法）
  - ✅ Docker 容器化部署
  - ✅ API 客户端 SDK
  - ✅ 图片修改和连续编辑功能
  - ✅ 多语言提示词支持

## 技术交流群

欢迎加入技术交流群，分享你的 Skills 和使用心得：

![技术交流群](https://mypicture-1258720957.cos.ap-nanjing.myqcloud.com/Obsidian/image-20261202105240342.png)

## 作者联系

- **作者**：wwwzhouhui
- **邮箱**：[75271002@qq.com](mailto:75271002@qq.com)
- **公众号**：[wwzhouhui](https://mp.weixin.qq.com/cgi-bin/settingpage?t=setting/index&action=index&token=1416320806&lang=zh_CN)
- **Bilibili**：[我的 B 站主页](https://space.bilibili.com/1527002698)
- **GitHub**：[wwwzhouhui](https://github.com/wwwzhouhui)

微信（备注「AiTop100」通过更快）：

![微信二维码](https://mypicture-1258720957.cos.ap-nanjing.myqcloud.com/Screenshot_20260123_095617_com.tencent.mm.jpg)

## 打赏

如果这个项目对你有帮助，欢迎请我喝杯咖啡 ☕

![微信支付](https://mypicture-1258720957.cos.ap-nanjing.myqcloud.com/image-20250914152855543.png)

## 🙏 致谢

感谢以下项目对本项目提供的有力支持：

- [AiTop100 官网](https://www.aitop100.cn)
- [ZHO-nano-banana-Creation](https://github.com/ZHO-ZHO-ZHO/ZHO-nano-banana-Creation)

## 📄 许可证

本项目仅用于学习和研究目的。

---

<div align="center">

**如果这个项目对你有帮助，请给一个 ⭐ Star！**

</div>

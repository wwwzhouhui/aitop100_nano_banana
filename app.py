import gradio as gr
import requests
import json
import os
import tempfile
from datetime import datetime
from PIL import Image
import io
import base64
from dotenv import load_dotenv, set_key

# 加载环境变量
load_dotenv()

def load_env_config():
    """加载.env文件配置"""
    token = os.getenv("AITOP100_TOKEN", "")
    return token

def save_env_config(token):
    """保存配置到.env文件"""
    try:
        env_file = ".env"
        if not os.path.exists(env_file):
            with open(env_file, 'w') as f:
                f.write("")
        
        set_key(env_file, "AITOP100_TOKEN", token)
        
        # 重新加载环境变量
        load_dotenv(override=True)
        
        return True, "配置保存成功"
    except Exception as e:
        return False, f"保存配置失败: {str(e)}"

class GradioAiTop100App:
    def __init__(self, api_base_url="http://localhost:8000"):
        self.api_base_url = api_base_url
    
    def check_server_health(self):
        """检查FastAPI服务器状态"""
        try:
            response = requests.get(f"{self.api_base_url}/health", timeout=5)
            if response.status_code == 200:
                return True, "服务器运行正常"
            else:
                return False, f"服务器返回错误: {response.status_code}"
        except requests.exceptions.RequestException as e:
            return False, f"无法连接到服务器: {str(e)}"
    
    def upload_image_to_server(self, image_file):
        """上传图片到FastAPI服务器"""
        try:
            files = {'file': ('image.jpg', image_file, 'image/jpeg')}
            response = requests.post(f"{self.api_base_url}/upload", files=files)
            
            if response.status_code == 200:
                result = response.json()
                if result.get('success'):
                    return result.get('image_url'), "图片上传成功"
                else:
                    return None, f"上传失败: {result.get('message', '未知错误')}"
            else:
                return None, f"上传失败: HTTP {response.status_code}"
        except Exception as e:
            return None, f"上传异常: {str(e)}"
    
    def process_image_with_ai(self, message, image_url, user_id="gradio_user"):
        """使用AI处理图片"""
        try:
            payload = {
                "message": message,
                "image_url": image_url,
                "user_id": user_id
            }
            
            response = requests.post(f"{self.api_base_url}/process", json=payload, timeout=60)
            
            if response.status_code == 200:
                result = response.json()
                if result.get('success'):
                    return result.get('data'), "AI处理成功"
                else:
                    return None, f"处理失败: {result.get('message', '未知错误')}"
            else:
                return None, f"处理失败: HTTP {response.status_code}"
        except Exception as e:
            return None, f"处理异常: {str(e)}"
    
    def extract_generated_image_url(self, ai_response_data):
        """从AI响应中提取生成的图片URL或base64数据"""
        try:
            print(f"正在提取图片URL，响应数据类型: {type(ai_response_data)}")
            
            if isinstance(ai_response_data, dict):
                # 如果是字典格式，检查data字段
                if 'data' in ai_response_data:
                    content = ai_response_data['data']
                else:
                    content = str(ai_response_data)
            else:
                content = str(ai_response_data)
            
            print(f"处理内容长度: {len(content)}")
            
            # 先检查是否有base64图片数据
            import re
            # 查找base64图片数据模式
            base64_pattern = r'\"imageContent\":\"([^\"]+)\"'
            base64_match = re.search(base64_pattern, content)
            
            if base64_match:
                base64_data = base64_match.group(1)
                print(f"找到base64图片数据，长度: {len(base64_data)}")
                return f"data:image/png;base64,{base64_data}"
            
            # 解析流式响应
            lines = content.split('\n')
            text_parts = []
            
            for line in lines:
                if line.startswith('data:{"role":"assistant","content":"'):
                    try:
                        json_str = line[5:]  # Remove 'data:' prefix
                        data = json.loads(json_str)
                        if data.get('content'):
                            text_parts.append(data['content'])
                    except:
                        pass
            
            # 合并所有文本
            full_text = ''.join(text_parts)
            print(f"提取的完整文本长度: {len(full_text)}")
            
            # 查找图片URL - 使用更宽泛的匹配模式
            # 尝试多种URL模式
            patterns = [
                r'https://[^\s\)"\]\}]+\.(?:jpg|jpeg|png|gif|bmp|webp)',
                r'https://[^\s\)"\]\}]+(?:jpg|jpeg|png|gif|bmp|webp)',
                r'https://[^\s\)"\]\}\n]+(?:image|img|pic)',
                r'https://[^\s\)"\]\}\n]+'
            ]
            
            for pattern in patterns:
                urls = re.findall(pattern, full_text, re.IGNORECASE)
                if urls:
                    # 过滤有效的图片URL
                    for url in urls:
                        if any(ext in url.lower() for ext in ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', 'image', 'img']):
                            print(f"找到图片URL: {url}")
                            return url
            
            print("未找到图片URL，完整响应内容:")
            print(full_text[:500] + '...' if len(full_text) > 500 else full_text)
            return None
                
        except Exception as e:
            print(f"提取图片URL时出错: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def save_base64_image(self, base64_data_url):
        """保存base64编码的图片数据"""
        try:
            print(f"正在保存base64图片数据")
            
            # 解析base64数据URL
            if base64_data_url.startswith('data:image/'):
                # 格式: data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAA...
                header, base64_data = base64_data_url.split(',', 1)
                # 从header中提取图片格式
                if 'png' in header:
                    ext = 'png'
                elif 'jpeg' in header or 'jpg' in header:
                    ext = 'jpg'
                else:
                    ext = 'png'  # 默认PNG
            else:
                # 直接是base64数据
                base64_data = base64_data_url
                ext = 'png'
            
            # 创建输出目录
            output_dir = os.path.join(os.getcwd(), "generated_images")
            os.makedirs(output_dir, exist_ok=True)
            
            # 生成唯一文件名
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            import random
            random_num = random.randint(1000, 9999)
            filename = f"generated_{timestamp}_{random_num}.{ext}"
            filepath = os.path.join(output_dir, filename)
            
            # 解码并保存图片
            image_data = base64.b64decode(base64_data)
            with open(filepath, 'wb') as f:
                f.write(image_data)
            
            print(f"base64图片已保存到: {filepath}")
            
            # 验证文件是否成功保存
            if os.path.exists(filepath) and os.path.getsize(filepath) > 0:
                return filepath, f"图片已保存为: {filename}"
            else:
                return None, "图片保存失败：文件大小为0或文件不存在"
                
        except Exception as e:
            print(f"保存base64图片时出错: {str(e)}")
            import traceback
            traceback.print_exc()
            return None, f"保存base64图片异常: {str(e)}"
    
    def download_and_save_image(self, image_url):
        """下载图片并保存到本地"""
        try:
            print(f"正在下载图片: {image_url}")
            response = requests.get(image_url, timeout=30)
            if response.status_code == 200:
                # 创建输出目录
                output_dir = os.path.join(os.getcwd(), "generated_images")
                os.makedirs(output_dir, exist_ok=True)
                
                # 生成唯一文件名
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                # 添加随机数确保唯一性
                import random
                random_num = random.randint(1000, 9999)
                filename = f"generated_{timestamp}_{random_num}.png"
                filepath = os.path.join(output_dir, filename)
                
                # 保存图片
                with open(filepath, 'wb') as f:
                    f.write(response.content)
                
                print(f"图片已保存到: {filepath}")
                
                # 验证文件是否成功保存
                if os.path.exists(filepath) and os.path.getsize(filepath) > 0:
                    return filepath, f"图片已保存为: {filename}"
                else:
                    return None, "图片保存失败：文件大小为0或文件不存在"
            else:
                print(f"下载失败，HTTP状态码: {response.status_code}")
                return None, f"下载失败: HTTP {response.status_code}"
        except Exception as e:
            print(f"下载异常: {str(e)}")
            return None, f"下载异常: {str(e)}"
    
    def image_to_image(self, image, prompt):
        """图片修改功能"""
        if image is None:
            print("错误：未上传图片")
            return None
        
        if not prompt.strip():
            print("错误：未输入修改提示词")
            return None
        
        print(f"开始处理图片修改，提示词: {prompt}")
        
        # 检查服务器状态
        is_healthy, health_msg = self.check_server_health()
        if not is_healthy:
            print(f"服务器不可用: {health_msg}")
            return None
        
        try:
            # 将PIL图片转换为字节流
            img_byte_arr = io.BytesIO()
            if isinstance(image, str):
                # 如果是文件路径
                print(f"读取图片文件: {image}")
                with open(image, 'rb') as f:
                    img_byte_arr.write(f.read())
            else:
                # 如果是PIL Image对象
                print("处理PIL图片对象")
                image.save(img_byte_arr, format='JPEG')
            
            img_byte_arr.seek(0)
            print(f"图片数据大小: {len(img_byte_arr.getvalue())} bytes")
            
            # 上传图片
            print("正在上传图片到服务器...")
            image_url, upload_msg = self.upload_image_to_server(img_byte_arr)
            if not image_url:
                print(f"图片上传失败: {upload_msg}")
                return None
            
            print(f"图片上传成功，URL: {image_url}")
            
            # AI处理
            print("正在进行AI处理...")
            ai_result, process_msg = self.process_image_with_ai(prompt, image_url)
            if not ai_result:
                print(f"AI处理失败: {process_msg}")
                return None
            
            print("AI处理完成，正在提取图片URL...")
            
            # 提取生成的图片URL
            generated_image_url = self.extract_generated_image_url(ai_result)
            if not generated_image_url:
                print("未能找到生成的图片URL")
                print(f"AI响应数据: {str(ai_result)[:1000]}...")
                return None
            
            print(f"找到生成的图片URL: {generated_image_url}")
            
            # 处理图片数据
            print("正在处理生成的图片...")
            if generated_image_url.startswith('data:image/'):
                # 这是base64数据，直接保存
                local_path, save_msg = self.save_base64_image(generated_image_url)
            else:
                # 这是URL，需要下载
                local_path, save_msg = self.download_and_save_image(generated_image_url)
            
            if not local_path:
                print(f"图片保存失败: {save_msg}")
                return None
            
            print(f"图片修改完成，保存路径: {local_path}")
            return local_path
            
        except Exception as e:
            print(f"处理过程中出错: {str(e)}")
            import traceback
            traceback.print_exc()
            return None

def copy_result_to_input(result_image_path):
    """将修改后的图片复制到输入区域"""
    if result_image_path:
        from PIL import Image
        return Image.open(result_image_path)
    return None

def load_sample_image(evt: gr.SelectData):
    """从预览图库中加载选中的图片到输入区域"""
    try:
        # 获取选中的图片索引
        selected_index = evt.index
        
        # 预置图片路径列表
        sample_images = [
            "pictures/00036-3370768663.jpeg",
            "pictures/00183-2069937207.jpeg"
        ]
        
        if selected_index < len(sample_images):
            selected_image_path = sample_images[selected_index]
            
            # 确保路径存在
            if os.path.exists(selected_image_path):
                from PIL import Image
                print(f"✅ 成功加载示例图片{selected_index + 1}: {selected_image_path}")
                image = Image.open(selected_image_path)
                # 使用 gr.Info 显示用户友好的提示信息
                import gradio as gr
                gr.Info(f"✅ 已加载示例图片{selected_index + 1}，现在您可以输入修改提示词！")
                return image
            else:
                print(f"❌ 图片文件不存在: {selected_image_path}")
                import gradio as gr
                gr.Warning("❌ 示例图片文件不存在，请检查文件路径")
                return None
        else:
            print(f"❌ 选中的图片索引超出范围: {selected_index}")
            import gradio as gr
            gr.Warning("❌ 选中的图片无效")
            return None
            
    except Exception as e:
        print(f"❌ 加载示例图片时出错: {str(e)}")
        import gradio as gr
        gr.Error(f"❌ 加载示例图片时出错: {str(e)}")
        return None

def create_gradio_interface():
    """创建Gradio界面"""
    app = GradioAiTop100App()
    
    def handle_token_save(token):
        """处理Token保存"""
        if not token.strip():
            return "❌ Token不能为空", token
        
        success, message = save_env_config(token.strip())
        if success:
            return f"✅ {message}", token
        else:
            return f"❌ {message}", token
    
    def load_current_token():
        """加载当前Token"""
        return load_env_config()
    
    with gr.Blocks(title="AiTop100 图片AI处理工具—nano_banana", theme=gr.themes.Soft()) as demo:
        gr.Markdown("# 🎨 AiTop100 图片AI处理工具-nano_banana")
        gr.Markdown("基于AiTop100 API的图片修改工具，支持中英文提示词")
        
        with gr.Tabs():
            # Tab 1: 图片修改
            with gr.TabItem("🖼️ 图片修改"):
                gr.Markdown("### 上传图片并输入修改指令")
                
                with gr.Row():
                    with gr.Column():
                        input_image = gr.Image(
                            label="上传图片",
                            type="pil",
                            sources=["upload", "clipboard"]
                        )
                        image_prompt = gr.Textbox(
                            label="修改提示词",
                            placeholder="请输入你想要对图片进行的修改，例如：添加一只小猫咪",
                            lines=3
                        )
                        image_modify_btn = gr.Button("✨ 修改图片", variant="primary")
                        
                        # 添加图片预览选择
                        gr.Markdown("### 📎 快速体验 - 选择预置图片")
                        gr.Markdown("💡 **使用说明：** 点击下方任意示例图片，即可自动加载到上方的图片上传区域")
                        with gr.Row():
                            sample_gallery = gr.Gallery(
                                value=[
                                    "pictures/00036-3370768663.jpeg",
                                    "pictures/00183-2069937207.jpeg"
                                ],
                                label="点击选择预置图片（示例图片1 | 示例图片2）",
                                show_label=True,
                                elem_id="sample_gallery",
                                columns=2,
                                rows=1,
                                object_fit="contain",
                                height=200,
                                interactive=True,
                                show_share_button=False,
                                show_download_button=False
                            )
                        
                        # 添加提示词建议
                        gr.Markdown("### 💡 提示词建议")
                        with gr.Row():
                            prompt_examples = gr.Examples(
                                examples=[
                                    ["添加一只可爱的小猫咪"],
                                    ["将背景改为星空"],
                                    ["添加彩虹和阳光效果"],
                                    ["让人物戴上墨镜"],
                                    ["添加一些花朵装饰"],
                                    ["Make it more colorful"],
                                    ["Add a robot in the scene"],
                                    ["Change the lighting to sunset"]
                                ],
                                inputs=image_prompt,
                                label="点击使用示例提示词"
                            )
                    
                    with gr.Column():
                        image_result_image = gr.Image(label="修改后的图片", type="filepath")
                        copy_to_input_btn = gr.Button("📋 复制到输入区继续修改", variant="secondary")
                
                image_modify_btn.click(
                    fn=app.image_to_image,
                    inputs=[input_image, image_prompt],
                    outputs=[image_result_image],
                    show_progress=True  # 显示进度条
                )
                
                copy_to_input_btn.click(
                    fn=copy_result_to_input,
                    inputs=[image_result_image],
                    outputs=[input_image]
                )
                
                # 添加图片预览选择事件
                sample_gallery.select(
                    fn=load_sample_image,
                    outputs=[input_image]
                )
            
            # Tab 2: 系统设置
            with gr.TabItem("⚙️ 系统设置"):
                gr.Markdown("### API配置")
                gr.Markdown("配置AiTop100 API Token以使用图片处理服务")
                
                with gr.Row():
                    with gr.Column():
                        current_token = gr.Textbox(
                            label="AITOP100_TOKEN",
                            placeholder="请输入您的AiTop100 API Token",
                            type="password",
                            value=load_current_token(),
                            lines=1
                        )
                        
                        with gr.Row():
                            save_token_btn = gr.Button("💾 保存配置", variant="primary")
                            load_token_btn = gr.Button("🔄 重新加载", variant="secondary")
                        
                        token_status = gr.Textbox(
                            label="状态",
                            interactive=False,
                            lines=1
                        )
                    
                    with gr.Column():
                        gr.Markdown("### 配置说明")
                        gr.Markdown("""
                        **获取Token步骤：**
                        1. 访问 [AiTop100官网](https://www.aitop100.cn)
                        2. 注册/登录账号
                        3. 获取API Token
                        4. 将Token填入左侧输入框
                        5. 点击"保存配置"按钮
                        
                        **注意事项：**
                        - Token会保存到本地.env文件中
                        - 保存后需要重启FastAPI服务器生效
                        - 请妥善保管您的Token，避免泄露
                        """)
                
                save_token_btn.click(
                    fn=handle_token_save,
                    inputs=[current_token],
                    outputs=[token_status, current_token]
                )
                
                load_token_btn.click(
                    fn=load_current_token,
                    inputs=[],
                    outputs=[current_token]
                )
            
            # Tab 3: nano-banana 创意玩法大合集手册
            with gr.TabItem("📚 nano-banana 创意玩法大合集手册"):
                gr.Markdown("### 🎨 nano-banana 创意玩法大合集")
                
                # 读取markdown内容
                try:
                    with open("ZHO-nano-banana-Creation_README.md", "r", encoding="utf-8") as f:
                        markdown_content = f.read()
                except FileNotFoundError:
                    markdown_content = "**错误**: 找不到 ZHO-nano-banana-Creation_README.md 文件，请确保文件存在。"
                
                # 显示markdown内容，使用较小的容器
                with gr.Column():
                    gr.Markdown(markdown_content)
        
        # 底部信息
        with gr.Accordion("ℹ️ 使用说明", open=False):
            gr.Markdown("""
            ### 功能说明：
            1. **图片修改**：上传你的图片，然后根据提示词进行AI修改
            2. **连续修改**：点击"复制到输入区继续修改"按钮可以对修改结果进行进一步处理
            3. **系统设置**：配置AiTop100 API Token
            
            ### 支持的提示词示例：
            - 请在这张图片中添加一只机器猫
            - 添加彩虹和阳光效果
            - 将背景改为星空
            - Add a robot cat to this image
            - Make the background more colorful
            
            ### 技术架构：
            - 前端：Gradio Web界面
            - 后端：FastAPI服务器 (localhost:8000)
            - AI模型：gemini-2.5-flash-image-preview
            
            ### 注意事项：
            - 确保FastAPI服务器正在运行 (`python3 fastapi_nano_banana_server.py`)
            - 支持JPG、PNG等常见图片格式
            - 生成的图片会自动保存到generated_images目录
            - 配置Token后需要重启FastAPI服务器
            """)
        
        # nano-banana 创意玩法说明
        with gr.Accordion("🎨 nano-banana 创意玩法大合集手册，开源项目地址https://github.com/ZHO-ZHO-ZHO/ZHO-nano-banana-Creation", open=False):
            gr.Markdown("""
            ### 🌟 发现更多创意玩法！
            
            在 **"📚 nano-banana 创意玩法大合集手册"** 标签页中，您可以找到46种原创的nano-banana创意玩法，包括：
            
            #### 🔥 热门玩法：
            - **图片变手办/手办视频** - 将照片转换为精美手办模型
            - **名人/指定人物超写实照片级生成** - 专业级人像生成
            - **动漫转真人（接近1:1还原）** - 二次元角色真人化
            - **图片转Funko Pop公仔** - 制作专属Pop公仔
            - **图片转乐高** - 乐高风格转换
            
            #### 🎯 实用功能：
            - **高清修复** - 提升图片分辨率和质量
            - **连续编辑 + 物体组合** - 复杂场景构建
            - **虚拟试妆** - 化妆效果预览
            - **产品设计图转真实效果** - 设计稿渲染
            - **工业设计套图** - 马克笔、水彩、分析图生成
            
            #### 📖 如何使用：
            1. 点击上方 **"📚 nano-banana 创意玩法大合集手册"** 标签页
            2. 浏览46种不同的创意玩法
            3. 复制相应的提示词（Prompt）
            4. 在图片修改功能中使用这些提示词
            
            #### 💡 提示：
            - 每个玩法都有详细的Prompt示例
            - 支持中英文提示词
            - 可以根据需要调整和组合不同的玩法
            
            **立即探索更多创意可能性！** 👆 点击切换到手册标签页查看完整内容。
            """)
    
    return demo

if __name__ == "__main__":
    # 启动Gradio应用
    demo = create_gradio_interface()
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        inbrowser=True
    )
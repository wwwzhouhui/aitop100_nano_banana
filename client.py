import requests
import json
import base64
import os
from typing import Optional, Dict, Any
from pathlib import Path
import logging
from logging.handlers import RotatingFileHandler
import sys


def setup_client_logging():
    """Setup logging configuration for client"""
    # Create logs directory if it doesn't exist
    os.makedirs('logs', exist_ok=True)
    
    # Create formatter
    formatter = logging.Formatter(
        '[%(asctime)s] %(levelname)s in %(name)s: %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Setup logger
    logger = logging.getLogger('AiTop100Client')
    logger.setLevel(logging.INFO)
    
    # Clear existing handlers
    logger.handlers.clear()
    
    # File handler with rotation
    file_handler = RotatingFileHandler(
        'logs/client.log',
        maxBytes=10*1024*1024,  # 10MB
        backupCount=5
    )
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    return logger


class AiTop100ApiClient:
    """
    Client for AiTop100 FastAPI Server
    Provides methods to upload images and process them with AI
    """
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """
        Initialize the API client
        
        Args:
            base_url: Base URL of the FastAPI server
        """
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
        self.logger = setup_client_logging()
        
        self.logger.info(f"🔧 AiTop100 API Client initialized with base_url: {self.base_url}")
        
    def health_check(self) -> Dict[str, Any]:
        """
        Check server health status
        
        Returns:
            Health status response
        """
        try:
            self.logger.info("🔍 Checking server health...")
            response = self.session.get(f"{self.base_url}/health")
            response.raise_for_status()
            result = response.json()
            self.logger.info(f"✅ Server health check successful: {result.get('status')}")
            return result
        except Exception as e:
            self.logger.error(f"❌ Server health check failed: {str(e)}")
            return {"status": "error", "message": str(e)}
    
    def upload_image(self, image_path: str) -> Optional[str]:
        """
        Upload image file to server and get AiTop100 image URL
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Image URL if successful, None otherwise
        """
        try:
            self.logger.info(f"📤 Starting image upload: {image_path}")
            
            # Validate file exists
            if not os.path.exists(image_path):
                self.logger.error(f"❌ Image file not found: {image_path}")
                return None
            
            # Validate file is an image
            image_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp'}
            file_ext = Path(image_path).suffix.lower()
            if file_ext not in image_extensions:
                self.logger.error(f"❌ File is not a supported image format: {file_ext}")
                return None
            
            file_size = os.path.getsize(image_path)
            self.logger.info(f"📁 Image file validated: {file_ext} format, {file_size} bytes")
            
            # Prepare file upload
            with open(image_path, 'rb') as f:
                files = {'file': (os.path.basename(image_path), f, 'image/jpeg')}
                
                self.logger.info(f"🔄 Uploading to {self.base_url}/upload")
                response = self.session.post(
                    f"{self.base_url}/upload",
                    files=files
                )
                
            if response.status_code == 200:
                result = response.json()
                if result.get("success"):
                    self.logger.info(f"✅ Image uploaded successfully: {result['image_url']}")
                    return result["image_url"]
                else:
                    self.logger.error(f"❌ Upload failed: {result.get('message', 'Unknown error')}")
                    return None
            else:
                error_detail = response.json().get('detail', 'Unknown error') if response.content else 'No response'
                self.logger.error(f"❌ HTTP Error {response.status_code}: {error_detail}")
                return None
                
        except Exception as e:
            self.logger.exception(f"❌ Error uploading image: {e}")
            return None
    
    def process_image(self, message: str, image_url: str, user_id: str = "api_client") -> Optional[Dict[str, Any]]:
        """
        Process image with AI using the provided message and image URL
        
        Args:
            message: The prompt message for image processing
            image_url: URL of the uploaded image
            user_id: User ID for the request
            
        Returns:
            Processing result if successful, None otherwise
        """
        try:
            self.logger.info(f"🤖 Starting AI processing: message='{message[:50]}...', user_id='{user_id}'")
            
            payload = {
                "message": message,
                "image_url": image_url,
                "user_id": user_id
            }
            
            self.logger.info(f"🔄 Calling {self.base_url}/process")
            response = self.session.post(
                f"{self.base_url}/process",
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                result = response.json()
                if result.get("success"):
                    self.logger.info("✅ Image processed successfully")
                    return result["data"]
                else:
                    self.logger.error(f"❌ Processing failed: {result.get('message', 'Unknown error')}")
                    return None
            elif response.status_code == 502:
                # Handle AiTop100 service unavailable
                try:
                    error_info = response.json().get('detail', {})
                    if isinstance(error_info, dict):
                        self.logger.warning(f"⚠️ AiTop100 AI服务暂时不可用")
                        self.logger.warning(f"   状态: {error_info.get('error', 'Service unavailable')}")
                        self.logger.warning(f"   建议: {error_info.get('suggestion', 'Please try again later')}")
                        self.logger.warning(f"   重试次数: {error_info.get('attempts_made', 'N/A')}")
                    else:
                        self.logger.error(f"❌ AI服务错误: {error_info}")
                except:
                    self.logger.error(f"❌ AI服务暂时不可用，请稍后重试")
                return None
            else:
                try:
                    error_detail = response.json().get('detail', 'Unknown error')
                    self.logger.error(f"❌ HTTP Error {response.status_code}: {error_detail}")
                except:
                    self.logger.error(f"❌ HTTP Error {response.status_code}: Failed to parse error response")
                return None
                
        except Exception as e:
            self.logger.exception(f"❌ Error processing image: {e}")
            return None
    
    def upload_and_process(self, image_path: str, message: str, user_id: str = "api_client", save_result: bool = True) -> Optional[str]:
        """
        Upload image and process it with AI in one operation
        
        Args:
            image_path: Path to the image file
            message: The prompt message for image processing
            user_id: User ID for the request
            save_result: Whether to save generated image to local file
            
        Returns:
            Path to saved generated image if successful, None otherwise
        """
        self.logger.info(f"🚀 Starting upload and process workflow...")
        
        # Step 1: Upload image
        self.logger.info(f"📤 Step 1: Uploading image: {image_path}")
        image_url = self.upload_image(image_path)
        
        if not image_url:
            self.logger.error("❌ Upload failed, aborting process")
            return None
        
        # Step 2: Process with AI
        self.logger.info(f"🤖 Step 2: Processing with AI...")
        self.logger.info(f"💬 Message: {message}")
        
        result = self.process_image(message, image_url, user_id)
        
        if not result:
            self.logger.error("❌ AI processing failed")
            return None
        
        self.logger.info("✅ AI processing completed successfully")
        
        if not save_result:
            return "success"
        
        # Extract and save generated image using final_demo.py logic
        try:
            if result.get('raw_response') or result.get('success'):
                # Get the content data
                content = result.get('data', '')
                if isinstance(content, dict):
                    content = str(content)
                
                self.logger.info(f"📄 Processing AI response, content length: {len(content)}")
                
                # 详细输出 result 结构
                self.logger.info(f"🎯 CLIENT RESULT ANALYSIS:")
                self.logger.info(f"   Type: {type(result)}")
                if isinstance(result, dict):
                    self.logger.info(f"   Keys: {list(result.keys())}")
                    for key, value in result.items():
                        if isinstance(value, str) and len(value) > 200:
                            value_preview = value[:200] + "..."
                            self.logger.info(f"   {key}: {type(value)} (length: {len(value)}) = {repr(value_preview)}")
                        else:
                            self.logger.info(f"   {key}: {type(value)} = {repr(value)}")
                
                # Extract text response like final_demo.py
                lines = content.split('\n')
                text_parts = []
                for line in lines:
                    if line.startswith('data:{"role":"assistant","content":"'):
                        try:
                            import json
                            json_str = line[5:]  # Remove 'data:' prefix
                            data = json.loads(json_str)
                            if data.get('content'):
                                text_parts.append(data['content'])
                        except:
                            pass
                
                if text_parts:
                    full_text = ''.join(text_parts)
                    self.logger.info(f"🤖 AI回复: {full_text}")
                
                # Extract and save generated image like final_demo.py
                import re
                image_match = re.search(r'"imageContent":"([^"]+)"', content)
                if image_match:
                    try:
                        import base64
                        from datetime import datetime
                        
                        image_data = image_match.group(1)
                        self.logger.info(f"🖼️ Found image data, size: {len(image_data)} characters")
                        
                        # Generate output filename with timestamp
                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                        output_filename = f'generated_image_{timestamp}.png'
                        
                        with open(output_filename, 'wb') as f:
                            f.write(base64.b64decode(image_data))
                        
                        file_size = os.path.getsize(output_filename)
                        self.logger.info(f"🖼️ Generated image saved: {output_filename} ({file_size} bytes)")
                        return output_filename
                    except Exception as e:
                        self.logger.error(f"⚠️ Error saving generated image: {e}")
                else:
                    self.logger.warning("⚠️ No image data found in AI response")
                    self.logger.debug(f"Debug: Content preview: {content[:200]}...")
            else:
                self.logger.warning("⚠️ Unexpected response format")
                self.logger.debug(f"Debug: Result keys: {list(result.keys()) if isinstance(result, dict) else 'Not a dict'}")
                
        except Exception as e:
            self.logger.exception(f"⚠️ Error processing AI response: {e}")
        
        return None


def main():
    """
    Demo function showing how to use the client
    """
    # Setup logging for demo
    logger = setup_client_logging()
    
    logger.info("🌟 AiTop100 API Client Demo")
    logger.info("=" * 50)
    
    # Initialize client
    client = AiTop100ApiClient()
    
    # Check server health
    logger.info("🔍 Checking server health...")
    health = client.health_check()
    if health.get("status") == "healthy":
        logger.info("✅ Server is healthy")
    else:
        logger.error(f"❌ Server health check failed: {health}")
        return
    
    # Example usage
    image_path = "pictures/00036-3370768663.jpeg"
    if not os.path.exists(image_path):
        logger.error(f"❌ Test image not found: {image_path}")
        logger.info("Please ensure the test image exists in the current directory")
        return
    
    # Test upload and process
    message = "请帮我这个照片里面增加一个机器猫"
    result_path = client.upload_and_process(image_path, message)
    
    if result_path:
        logger.info(f"\n🎉 Success! Generated image saved to: {result_path}")
    else:
        logger.error(f"\n❌ Failed to generate image")
    
    logger.info("\n" + "=" * 50)
    logger.info("Demo completed!")


if __name__ == "__main__":
    main()
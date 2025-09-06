from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import base64
import json
import requests
from typing import Optional
import tempfile
import os
import uuid
import time
from datetime import datetime
from dotenv import load_dotenv
import logging
from logging.handlers import RotatingFileHandler
import sys

# Load environment variables
load_dotenv()

# Configure logging
def setup_logging():
    """Setup logging configuration with both file and console output"""
    # Create logs directory if it doesn't exist
    os.makedirs('logs', exist_ok=True)
    
    # Create formatter
    formatter = logging.Formatter(
        '[%(asctime)s] %(levelname)s in %(name)s: %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Setup root logger
    logger = logging.getLogger('AiTop100Server')
    logger.setLevel(logging.INFO)
    
    # Clear existing handlers
    logger.handlers.clear()
    
    # File handler with rotation
    file_handler = RotatingFileHandler(
        'logs/fastapi_server.log',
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

# Setup logging
logger = setup_logging()

# Pydantic models for request/response
class ImageUploadResponse(BaseModel):
    success: bool
    image_url: str
    message: str

class ImageProcessRequest(BaseModel):
    message: str
    image_url: str
    user_id: Optional[str] = "default_user"

class ImageProcessResponse(BaseModel):
    success: bool
    data: dict
    message: str

# Initialize FastAPI app
app = FastAPI(
    title="AiTop100 API Server",
    description="FastAPI wrapper for AiTop100 image upload and AI processing services",
    version="1.0.0"
)

# Configuration - load from environment
AITOP100_TOKEN = os.getenv("AITOP100_TOKEN")
if not AITOP100_TOKEN:
    logger.error("AITOP100_TOKEN not found in environment variables")
    raise ValueError("AITOP100_TOKEN not found in environment variables. Please create a .env file with AITOP100_TOKEN=your_token_here")

logger.info("AiTop100 API Server starting...")

# Headers for AiTop100 API
BASE_HEADERS = {
    "accept": "application/json, text/plain, */*",
    "accept-language": "zh-CN,zh;q=0.9",
    "authorization": AITOP100_TOKEN,
    "content-type": "application/json",
    "origin": "https://www.aitop100.cn",
    "priority": "u=1, i",
    "sec-ch-ua": "\"Not A(Brand)\";v=\"8\", \"Chromium\";v=\"132\", \"Google Chrome\";v=\"132\"",
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": "\"Windows\"",
    "sec-fetch-dest": "empty",
    "sec-fetch-mode": "cors",
    "sec-fetch-site": "cross-site",
    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/132.0.0.0 Safari/537.36"
}

@app.get("/")
async def root():
    """Root endpoint with API information"""
    logger.info("📋 Root endpoint accessed")
    return {
        "message": "AiTop100 API Server",
        "version": "1.0.0",
        "endpoints": [
            "/upload - Upload image file",
            "/process - Process image with AI",
            "/docs - API documentation"
        ]
    }

@app.post("/upload", response_model=ImageUploadResponse)
async def upload_image(file: UploadFile = File(...)):
    """
    Upload image file and return AiTop100 image URL
    
    Args:
        file: Image file to upload
        
    Returns:
        ImageUploadResponse with success status and image URL
    """
    try:
        logger.info(f"📤 Image upload request: {file.filename}, content_type: {file.content_type}")
        
        # Validate file type
        if not file.content_type or not file.content_type.startswith('image/'):
            logger.warning(f"Invalid file type: {file.content_type}")
            raise HTTPException(status_code=400, detail="File must be an image")
        
        # Read and encode image
        image_data = await file.read()
        base64_image = base64.b64encode(image_data).decode('utf-8')
        logger.info(f"Image encoded to base64, size: {len(image_data)} bytes")
        
        # Call AiTop100 upload API
        url = "https://aitop100-api.hytch.com/api/wise/ai/uploadChatImage"
        payload = {"image": base64_image}
        
        logger.info(f"🔄 Calling AiTop100 upload API: {url}")
        response = requests.post(url, headers=BASE_HEADERS, json=payload)
        
        if response.status_code == 200:
            result = response.json()
            logger.info(f"📊 AiTop100 upload response: {result.get('success')}")
            if result.get("success"):
                # Extract image URL from response
                image_url = None
                if result.get("data"):
                    image_url = result["data"]
                elif result.get("message") and result["message"].startswith("https://"):
                    image_url = result["message"]
                
                if image_url:
                    logger.info(f"✅ Image uploaded successfully: {image_url}")
                    return ImageUploadResponse(
                        success=True,
                        image_url=image_url,
                        message="Image uploaded successfully"
                    )
                else:
                    logger.error(f"❌ Upload failed - no image URL: {result}")
                    raise HTTPException(status_code=500, detail=f"Upload failed: {result}")
            else:
                logger.error(f"❌ Upload failed: {result}")
                raise HTTPException(status_code=500, detail=f"Upload failed: {result}")
        else:
            logger.error(f"❌ AiTop100 API error: {response.status_code}")
            raise HTTPException(status_code=500, detail=f"AiTop100 API error: {response.status_code}")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"❌ Internal server error during upload: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.post("/process", response_model=ImageProcessResponse)
async def process_image(request: ImageProcessRequest):
    """
    Process image with AI using AiTop100 service
    
    Args:
        request: ImageProcessRequest with message, image_url, and optional user_id
        
    Returns:
        ImageProcessResponse with processing results
    """
    try:
        logger.info(f"🤖 AI processing request: message='{request.message[:50]}...', image_url='{request.image_url[:50]}...'")
        
        # Prepare request to AiTop100 AI API - use exact headers from working client
        url = "https://aitop100-api.hytch.com/api/wise/ai/see"
        
        headers = {
            "accept": "text/event-stream",
            "accept-language": "zh-CN,zh;q=0.9",
            "authorization": AITOP100_TOKEN,
            "content-type": "application/json",
            "origin": "https://www.aitop100.cn",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        
        # Format message with image URL (exactly like aitop100_client.py)
        formatted_message = f"{request.message}<p>![]({{image_url}})</p>".replace("{image_url}", request.image_url)
        
        # Generate request ID like aitop100_client.py (use same user_id format)
        user_id = "340365"  # Use the same user_id as the working client
        request_id = f"{user_id}_{abs(hash(formatted_message)) % 100000000:08x}"
        
        payload = {
            "message": formatted_message,
            "model": "gemini-2.5-flash-image-preview:streamGenerateContent",
            "tip": " ",
            "id": request_id,
            "webSearch": False
        }
        
        logger.info(f"🔄 Calling AiTop100 AI API: {url}")
        logger.info(f"📝 Request ID: {request_id}")
        
        # Call AiTop100 AI processing API (exactly like aitop100_client.py)
        response = requests.post(url, headers=headers, json=payload, stream=True, timeout=60)
        
        logger.info(f"📊 AiTop100 AI API Response Status: {response.status_code}")
        
        if response.status_code == 200:
            # Handle streaming response exactly like aitop100_client.py
            full_response = ""
            for chunk in response.iter_content(chunk_size=1024):
                if chunk:
                    try:
                        chunk_str = chunk.decode('utf-8')
                        full_response += chunk_str
                    except UnicodeDecodeError:
                        chunk_str = chunk.decode('latin-1')
                        full_response += chunk_str
            
            # Process response data exactly like aitop100_client.py
            logger.info(f"📄 Processing response data, full_response length: {len(full_response)}")
            logger.debug(f"🔍 Full response preview (first 500 chars): {full_response[:500]}...")
            
            try:
                result = json.loads(full_response)
                processed_data = result
                logger.info(f"📊 Successfully parsed JSON response")
                logger.info(f"🔍 JSON response keys: {list(result.keys()) if isinstance(result, dict) else 'Not a dict'}")
            except json.JSONDecodeError as e:
                logger.warning(f"⚠️ JSON decode failed: {str(e)}, treating as streaming response")
                # For streaming responses, return the raw text like aitop100_client.py
                processed_data = {
                    "success": True, 
                    "data": full_response, 
                    "raw_response": True
                }
                logger.info(f"📊 Created streaming response wrapper")
            
            # 详细输出 processed_data 的结构和内容
            logger.info(f"🎯 PROCESSED_DATA ANALYSIS:")
            logger.info(f"   Type: {type(processed_data)}")
            
            if isinstance(processed_data, dict):
                logger.info(f"   Keys: {list(processed_data.keys())}")
                for key, value in processed_data.items():
                    if isinstance(value, str):
                        value_preview = value[:200] + "..." if len(value) > 200 else value
                        logger.info(f"   {key}: {type(value)} (length: {len(value)}) = {repr(value_preview)}")
                    else:
                        logger.info(f"   {key}: {type(value)} = {repr(value)}")
                        
                # 特别检查是否包含 imageContent
                data_content = processed_data.get('data', '')
                if isinstance(data_content, str) and 'imageContent' in data_content:
                    logger.info(f"🖼️ DETECTED imageContent in data field")
                    
                    # 使用正则表达式提取 imageContent
                    import re
                    image_match = re.search(r'"imageContent":"([^"]+)"', data_content)
                    if image_match:
                        image_data = image_match.group(1)
                        logger.info(f"🖼️ Found imageContent: length={len(image_data)}, preview={image_data[:50]}...")
                    else:
                        logger.warning(f"⚠️ imageContent mentioned but not found with regex")
                        
                # 检查文本内容
                if isinstance(data_content, str):
                    lines = data_content.split('\n')
                    text_lines = []
                    for line in lines:
                        if line.startswith('data:{"role":"assistant","content":"'):
                            try:
                                json_str = line[5:]
                                line_data = json.loads(json_str)
                                if line_data.get('content'):
                                    text_lines.append(line_data['content'])
                            except:
                                pass
                    
                    if text_lines:
                        full_text = ''.join(text_lines)
                        logger.info(f"💬 Extracted AI text response: {repr(full_text)}")
            else:
                logger.info(f"   Value: {repr(processed_data)}")
            
            logger.info(f"✅ Successfully processed image, response length: {len(full_response)}")
            logger.info(f"🚀 Returning ImageProcessResponse with processed_data: {processed_data}" )
            return ImageProcessResponse(
                success=True,
                data=processed_data,
                message="Image processed successfully"
            )
        else:
            logger.error(f"❌ AiTop100 API returned {response.status_code}")
            raise HTTPException(
                status_code=502, 
                detail=f"AiTop100 AI API error: {response.status_code}"
            )
            
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"❌ Exception during AI processing: {e}")
        raise HTTPException(
            status_code=500, 
            detail=f"Internal server error: {str(e)}"
        )

def _extract_text_from_stream(stream_content: str) -> str:
    """
    Extract text content from streaming response
    
    Args:
        stream_content: Raw streaming response content
        
    Returns:
        Extracted text content
    """
    lines = stream_content.split('\n')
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
    
    return ''.join(text_parts)

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    logger.info("📋 Health check requested")
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "AiTop100 API Server"
    }

if __name__ == "__main__":
    import uvicorn
    logger.info("🚀 Starting FastAPI server...")
    uvicorn.run(app, host="0.0.0.0", port=8000)
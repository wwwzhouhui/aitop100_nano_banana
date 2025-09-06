#!/usr/bin/env python3
"""
Test script for FastAPI server and client
"""

import subprocess
import time
import requests
import os
from client import AiTop100ApiClient


def test_server_startup():
    """Test if server can start successfully"""
    print("🚀 Testing server startup...")
    
    # Start server in background
    try:
        process = subprocess.Popen(
            ["python3", "fastapi_nano_banana_server.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        # Wait a moment for server to start
        time.sleep(3)
        
        # Check if server is responding
        try:
            response = requests.get("http://localhost:8000/health", timeout=5)
            if response.status_code == 200:
                print("✅ Server started successfully")
                result = response.json()
                print(f"   Status: {result.get('status')}")
                print(f"   Service: {result.get('service')}")
                return process
            else:
                print(f"❌ Server health check failed: {response.status_code}")
                process.terminate()
                return None
        except requests.exceptions.RequestException as e:
            print(f"❌ Cannot connect to server: {e}")
            process.terminate()
            return None
            
    except Exception as e:
        print(f"❌ Failed to start server: {e}")
        return None


def test_client_functionality():
    """Test client functionality against running server"""
    print("\n🧪 Testing client functionality...")
    
    client = AiTop100ApiClient()
    
    # Test 1: Health check
    print("1. Testing health check...")
    health = client.health_check()
    if health.get("status") == "healthy":
        print("   ✅ Health check passed")
    else:
        print(f"   ❌ Health check failed: {health}")
        return False
    
    # Test 2: Image upload
    print("2. Testing image upload...")
    test_image = "00183-2069937207.jpeg"
    
    if not os.path.exists(test_image):
        print(f"   ❌ Test image not found: {test_image}")
        return False
    
    image_url = client.upload_image(test_image)
    if image_url:
        print(f"   ✅ Image upload successful")
        print(f"   URL: {image_url[:60]}...")
    else:
        print("   ❌ Image upload failed")
        return False
    
    # Test 3: AI processing
    print("3. Testing AI image processing...")
    message = "请在这张图片中添加一只可爱的机器猫"
    result = client.process_image(message, image_url)
    
    if result:
        print("   ✅ AI processing successful")
        if result.get("parsed_text"):
            text = result["parsed_text"][:50] + "..." if len(result.get("parsed_text", "")) > 50 else result.get("parsed_text", "")
            print(f"   AI Response: {text}")
        if result.get("has_image"):
            print("   🖼️  Generated image detected")
    else:
        print("   ❌ AI processing failed")
        return False
    
    # Test 4: Combined workflow
    print("4. Testing combined upload and process workflow...")
    result_path = client.upload_and_process(
        test_image, 
        "Add a small rainbow in the sky",
        save_result=True
    )
    
    if result_path and os.path.exists(result_path):
        file_size = os.path.getsize(result_path)
        print(f"   ✅ Combined workflow successful")
        print(f"   Generated: {result_path} ({file_size} bytes)")
        # Clean up test file
        os.remove(result_path)
        print(f"   🧹 Cleaned up test file: {result_path}")
    else:
        print("   ❌ Combined workflow failed")
        return False
    
    return True


def main():
    """Main test function"""
    print("🧪 FastAPI Server and Client Integration Test")
    print("=" * 60)
    
    # Check if required dependencies are available
    try:
        import fastapi
        import uvicorn
        print(f"✅ FastAPI version: {fastapi.__version__}")
        print(f"✅ Uvicorn version: {uvicorn.__version__}")
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Please install: pip install -r requirements.txt")
        return
    
    # Start server
    server_process = test_server_startup()
    
    if not server_process:
        print("❌ Cannot start server, aborting tests")
        return
    
    try:
        # Test client functionality
        success = test_client_functionality()
        
        if success:
            print("\n🎉 All tests passed!")
            print("\n📚 Usage examples:")
            print("   • Start server: python3 fastapi_nano_banana_server.py")
            print("   • Use client: python3 client.py")
            print("   • API docs: http://localhost:8000/docs")
        else:
            print("\n❌ Some tests failed")
    
    finally:
        # Cleanup: terminate server
        print("\n🧹 Cleaning up...")
        server_process.terminate()
        server_process.wait()
        print("Server stopped")
    
    print("=" * 60)
    print("Test completed!")


if __name__ == "__main__":
    main()
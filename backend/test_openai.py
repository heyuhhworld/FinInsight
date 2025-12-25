#!/usr/bin/env python3
"""
测试 OpenAI/Azure OpenAI 连接脚本
用于验证 API 配置是否正确
"""
import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.config import settings
from openai import OpenAI, AzureOpenAI


def test_standard_openai():
    """测试标准 OpenAI API"""
    print("=" * 50)
    print("测试标准 OpenAI API")
    print("=" * 50)
    
    if not settings.OPENAI_API_KEY:
        print("❌ OPENAI_API_KEY 未配置")
        return False
    
    try:
        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        
        # 测试简单的聊天完成
        print("正在测试聊天完成 API...")
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "user", "content": "请回复'测试成功'"}
            ],
            max_completion_tokens=50,
        )
        
        result = response.choices[0].message.content
        print(f"✅ 标准 OpenAI 连接成功！")
        print(f"响应: {result}")
        return True
        
    except Exception as e:
        print(f"❌ 标准 OpenAI 连接失败: {e}")
        return False


def test_azure_openai():
    """测试 Azure OpenAI API"""
    print("\n" + "=" * 50)
    print("测试 Azure OpenAI API")
    print("=" * 50)
    
    # 检查配置
    if not settings.AZURE_OPENAI_ENDPOINT:
        print("❌ AZURE_OPENAI_ENDPOINT 未配置")
        return False
    
    if not settings.AZURE_OPENAI_API_KEY:
        print("❌ AZURE_OPENAI_API_KEY 未配置")
        return False
    
    if not settings.AZURE_OPENAI_DEPLOYMENT and not settings.AZURE_OPENAI_MODEL_NAME:
        print("❌ AZURE_OPENAI_DEPLOYMENT 或 AZURE_OPENAI_MODEL_NAME 未配置")
        return False
    
    try:
        client = AzureOpenAI(
            api_version=settings.AZURE_OPENAI_API_VERSION,
            azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
            api_key=settings.AZURE_OPENAI_API_KEY,
        )
        
        # 使用 deployment 或 model_name
        deployment_name = settings.AZURE_OPENAI_DEPLOYMENT or settings.AZURE_OPENAI_MODEL_NAME
        
        # 测试简单的聊天完成
        print(f"正在测试聊天完成 API (deployment: {deployment_name})...")
        response = client.chat.completions.create(
            model=deployment_name,
            messages=[
                {"role": "user", "content": "请回复'测试成功'"}
            ],
            max_completion_tokens=100,
        )
        
        result = response.choices[0].message.content
        print(f"✅ Azure OpenAI 连接成功！")
        print(f"响应: {result if result else '(空响应)'}")
        if result:
            print(f"✅ 模型响应正常，内容长度: {len(result)} 字符")
        return True
        
    except Exception as e:
        print(f"❌ Azure OpenAI 连接失败: {e}")
        print(f"\n错误详情:")
        print(f"  - Endpoint: {settings.AZURE_OPENAI_ENDPOINT}")
        print(f"  - Deployment: {settings.AZURE_OPENAI_DEPLOYMENT or settings.AZURE_OPENAI_MODEL_NAME}")
        print(f"  - API Version: {settings.AZURE_OPENAI_API_VERSION}")
        return False


def main():
    """主测试函数"""
    print("\n🔍 OpenAI/Azure OpenAI 连接测试\n")
    
    # 显示当前配置
    print("当前配置:")
    print(f"  USE_AZURE_OPENAI: {settings.USE_AZURE_OPENAI}")
    print(f"  OPENAI_API_KEY: {'已设置' if settings.OPENAI_API_KEY else '未设置'}")
    print(f"  AZURE_OPENAI_ENDPOINT: {settings.AZURE_OPENAI_ENDPOINT or '未设置'}")
    print(f"  AZURE_OPENAI_API_KEY: {'已设置' if settings.AZURE_OPENAI_API_KEY else '未设置'}")
    print(f"  AZURE_OPENAI_DEPLOYMENT: {settings.AZURE_OPENAI_DEPLOYMENT or '未设置'}")
    print(f"  AZURE_OPENAI_MODEL_NAME: {settings.AZURE_OPENAI_MODEL_NAME or '未设置'}")
    print()
    
    # 根据配置测试
    if settings.USE_AZURE_OPENAI:
        success = test_azure_openai()
    else:
        success = test_standard_openai()
        # 如果标准 OpenAI 失败，也尝试测试 Azure OpenAI（如果已配置）
        if not success and settings.AZURE_OPENAI_ENDPOINT:
            print("\n⚠️  标准 OpenAI 测试失败，尝试测试 Azure OpenAI...")
            test_azure_openai()
    
    print("\n" + "=" * 50)
    if success:
        print("✅ 测试完成！API 连接正常")
    else:
        print("❌ 测试失败！请检查配置")
    print("=" * 50 + "\n")
    
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())


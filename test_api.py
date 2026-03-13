"""
API 接口测试脚本
"""
import requests
import json

BASE_URL = "http://localhost:8000/api/v1"

def test_register():
    """测试注册接口"""
    print("=" * 50)
    print("Step 1: 测试注册接口")
    print("=" * 50)
    
    data = {
        "username": "admin",
        "email": "admin@example.com",
        "password": "admin123"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/auth/register",
            json=data,
            timeout=10
        )
        result = response.json()
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
        return response.status_code == 200
    except Exception as e:
        print(f"错误: {e}")
        return False

def test_login():
    """测试登录接口"""
    print("\n" + "=" * 50)
    print("Step 2: 测试登录接口")
    print("=" * 50)
    
    data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json=data,
            timeout=10
        )
        result = response.json()
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
        
        if result.get("code") == 200:
            return result.get("data", {}).get("access_token")
        return None
    except Exception as e:
        print(f"错误: {e}")
        return None

def test_stats():
    """测试统计接口"""
    print("\n" + "=" * 50)
    print("Step 3: 测试统计接口")
    print("=" * 50)
    
    try:
        response = requests.get(f"{BASE_URL}/api/stats", timeout=10)
        result = response.json()
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
    except Exception as e:
        print(f"错误: {e}")

def test_topics():
    """测试话题列表接口"""
    print("\n" + "=" * 50)
    print("Step 4: 测试话题列表接口")
    print("=" * 50)
    
    try:
        response = requests.get(f"{BASE_URL}/api/topics", timeout=10)
        result = response.json()
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
    except Exception as e:
        print(f"错误: {e}")

if __name__ == "__main__":
    # 测试健康检查
    print("=" * 50)
    print("健康检查")
    print("=" * 50)
    try:
        resp = requests.get(f"{BASE_URL}/health", timeout=5)
        print(f"状态: {resp.json()}")
    except Exception as e:
        print(f"健康检查失败: {e}")
        exit(1)
    
    # 执行测试
    test_register()
    token = test_login()
    test_stats()
    test_topics()
    
    print("\n" + "=" * 50)
    print("测试完成!")
    print("=" * 50)

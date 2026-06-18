import requests

# 测试海报URL是否可访问
test_url = 'https://img3.doubanio.com/view/photo/s_ratio_poster/public/p480747492.webp'

print(f"测试URL: {test_url}")
try:
    r = requests.get(test_url, timeout=5)
    print(f"状态码: {r.status_code}")
    print(f"内容类型: {r.headers.get('Content-Type')}")
    print(f"文件大小: {len(r.content)} 字节")
    if r.status_code == 200:
        print("✓ 海报可以正常访问!")
    else:
        print("✗ 海报访问失败")
except Exception as e:
    print(f"✗ 错误: {e}")

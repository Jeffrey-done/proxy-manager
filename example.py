import requests
import sys
import os

# 将当前目录加入路径，模拟安装了 proxy_manager 模块
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import proxy_manager

def test_spider():
    print("=== 爬虫集成示例 ===")
    
    # 1. 获取一个代理
    proxy_url = proxy_manager.get_proxy(protocol="http")
    print(f"[*] 选用的代理: {proxy_url}")
    
    if not proxy_url:
        print("[!] 未获取到可用代理，请检查网络或稍后再试")
        return

    # 2. 使用代理发起请求
    target_url = "http://httpbin.org/ip"
    proxies = {
        "http": proxy_url,
        "https": proxy_url
    }
    
    try:
        print(f"[*] 正在请求 {target_url}...")
        response = requests.get(target_url, proxies=proxies, timeout=10)
        if response.status_code == 200:
            print("[+] 请求成功！返回内容:")
            print(response.json())
        else:
            print(f"[-] 请求失败，状态码: {response.status_code}")
    except Exception as e:
        print(f"[!] 代理失效或请求出错: {e}")
        # 3. 如果代理失效，从池中移除
        proxy_manager.delete_proxy(proxy_url)
        print(f"[*] 已将失效代理 {proxy_url} 从池中移除")

if __name__ == "__main__":
    # 第一次运行会自动刷新代理池
    test_spider()

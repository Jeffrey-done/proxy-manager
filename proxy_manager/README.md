# Python IP 代理池管理器 (ProxyManager)

`ProxyManager` 是一个轻量级、可复用的 Python 模块，旨在为您的爬虫或其他网络请求项目提供稳定、高效的免费 IP 代理池。它能够自动从多个公开来源抓取代理，进行实时验证，并提供简洁的 API 接口，方便您在项目中无缝集成。

## 核心特性

- **多源抓取**：自动从快代理、89免费代理、ProxyScrape、GitHub (TheSpeedX, proxifly, iplocate) 等多个公开来源抓取代理 IP。
- **实时验证**：内置多线程验证机制，确保代理池中的 IP 都是当前可用的，并根据延迟进行排序。
- **协议支持**：全面支持 HTTP、HTTPS、Socks4 和 Socks5 代理协议。
- **自动刷新**：支持后台定时刷新代理池，确保 IP 资源的持续更新和可用性。
- **无缝集成**：提供简洁的 `get_proxy()` 和 `delete_proxy()` 接口，方便在任何 Python 项目中快速使用。
- **缓存机制**：将可用代理缓存到本地文件，避免每次启动都重新抓取和验证，提高效率。

## 安装

1.  **克隆项目**：
    ```bash
    git clone <项目地址，待上传后提供>
    cd proxy_manager
    ```

2.  **安装依赖**：
    `ProxyManager` 依赖 `requests` 和 `beautifulsoup4`。为了支持 Socks 代理，还需要 `requests[socks]`。
    ```bash
    pip install requests beautifulsoup4 'requests[socks]'
    ```
    或者，您也可以直接运行程序，它会自动尝试安装 `requests[socks]`。

## 使用方法

### 1. 快速开始

在您的 Python 项目中，只需导入 `proxy_manager` 模块即可使用。

```python
import requests
import proxy_manager

def my_spider(url):
    # 获取一个 HTTP 代理
    proxy_url = proxy_manager.get_proxy(protocol="http")
    if not proxy_url:
        print("[-] 未获取到可用代理，尝试刷新代理池...")
        proxy_manager.refresh() # 手动刷新代理池
        proxy_url = proxy_manager.get_proxy(protocol="http")
        if not proxy_url:
            print("[-] 刷新后仍无可用代理，请检查网络或代理源。")
            return None

    proxies = {
        "http": proxy_url,
        "https": proxy_url # 建议同时设置 http 和 https
    }

    try:
        print(f"[*] 正在使用代理 {proxy_url} 请求 {url}...")
        response = requests.get(url, proxies=proxies, timeout=10)
        if response.status_code == 200:
            print("[+] 请求成功！")
            return response.text
        else:
            print(f"[-] 请求失败，状态码: {response.status_code}")
            proxy_manager.delete_proxy(proxy_url) # 代理失效，从池中移除
    except requests.exceptions.RequestException as e:
        print(f"[!] 请求异常，代理 {proxy_url} 可能已失效: {e}")
        proxy_manager.delete_proxy(proxy_url) # 代理失效，从池中移除
    return None

if __name__ == "__main__":
    # 首次调用 get_proxy 或 refresh 会自动初始化并填充代理池
    # 并且会在后台启动一个线程定时刷新代理池
    content = my_spider("http://httpbin.org/ip")
    if content:
        print("--- 成功获取到内容 ---")
        print(content)

    # 也可以获取 Socks5 代理
    socks5_proxy = proxy_manager.get_proxy(protocol="socks5")
    if socks5_proxy:
        print(f"[*] 获取到 Socks5 代理: {socks5_proxy}")
        # 使用 Socks5 代理需要 requests[socks] 依赖
        # requests.get("http://example.com", proxies={"http": socks5_proxy, "https": socks5_proxy})

    # 手动刷新代理池
    # proxy_manager.refresh()

    # 程序退出时，后台刷新线程会自动停止
    # 如果需要长时间运行，可以考虑将 ProxyManager 实例作为单例管理
    import time
    time.sleep(5) # 演示后台刷新，实际项目中无需此行

```

### 2. `ProxyManager` 类

如果您需要更精细的控制，可以直接实例化 `ProxyManager` 类：

```python
from proxy_manager.core.manager import ProxyManager

# 初始化 ProxyManager，可以指定缓存文件和刷新间隔
# cache_file: 代理缓存文件路径，默认为 "proxies.json"
# auto_refresh: 是否开启后台自动刷新，默认为 True
# refresh_interval: 自动刷新间隔（秒），默认为 3600 秒 (1小时)
manager = ProxyManager(cache_file="my_proxies.json", auto_refresh=True, refresh_interval=1800)

# 获取代理
proxy = manager.get_proxy(protocol="http")

# 删除失效代理
manager.delete_proxy(proxy)

# 手动刷新代理池
manager.refresh()

# 获取所有可用代理
all_proxies = manager.proxies
print(f"当前代理池中共有 {len(all_proxies)} 个代理。")

```

## 项目结构

```
proxy_manager/
├── __init__.py         # 模块入口，提供便捷函数
├── core/
│   ├── __init__.py
│   ├── manager.py      # 核心代理管理器类 ProxyManager
│   └── fetcher.py      # 代理抓取器 ProxyFetcher
└── README.md           # 本文档
└── example.py          # 示例代码
└── proxies.json        # (运行时生成) 代理缓存文件
```

## 注意事项

- **免费代理的局限性**：免费代理的稳定性、速度和匿名度通常不如付费代理。在生产环境中，建议结合使用付费代理服务。
- **错误处理**：在使用代理时，务必加入 `try-except` 块来处理网络请求异常，并在代理失效时调用 `delete_proxy()` 将其从池中移除。
- **并发限制**：程序在抓取和验证时会使用多线程，但已做了并发限制，以避免对目标网站造成过大压力。
- **依赖**：确保您的环境中安装了 `requests`、`beautifulsoup4` 和 `requests[socks]`。

## 贡献

欢迎提交 Issue 或 Pull Request 来改进此项目。

---

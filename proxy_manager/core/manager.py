import requests
import threading
import time
import json
import random
import re
import os
from bs4 import BeautifulSoup

class ProxyManager:
    """
    IP代理池管理器，支持自动爬取、验证和持久化。
    旨在为其他项目提供无缝的代理获取接口。
    """
    def __init__(self, cache_file="proxies.json", auto_refresh=True, refresh_interval=3600):
        self.cache_file = cache_file
        self.proxies = []  # 存储格式: {"url": "http://ip:port", "delay": 1.2, "last_check": timestamp}
        self.lock = threading.Lock()
        self.auto_refresh = auto_refresh
        self.refresh_interval = refresh_interval
        self.test_url = "http://httpbin.org/ip"
        self.user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
        ]
        
        # 加载缓存
        self._load_cache()
        
        # 启动自动刷新线程
        if self.auto_refresh:
            self._start_refresh_thread()

    def _load_cache(self):
        if os.path.exists(self.cache_file):
            try:
                with open(self.cache_file, 'r', encoding='utf-8') as f:
                    self.proxies = json.load(f)
                print(f"[*] 已从缓存加载 {len(self.proxies)} 个代理")
            except:
                self.proxies = []

    def _save_cache(self):
        with self.lock:
            try:
                with open(self.cache_file, 'w', encoding='utf-8') as f:
                    json.dump(self.proxies, f, indent=4, ensure_ascii=False)
            except Exception as e:
                print(f"[!] 保存缓存失败: {e}")

    def _start_refresh_thread(self):
        def run():
            while True:
                # 如果代理数量过少或缓存过旧，则刷新
                if len(self.proxies) < 5:
                    self.refresh()
                time.sleep(self.refresh_interval)
        
        t = threading.Thread(target=run, daemon=True)
        t.start()

    def get_proxy(self, protocol=None):
        """
        获取一个随机的可用代理。
        :param protocol: 'http', 'https', 'socks5' 等，默认为 None (返回任意)
        :return: 代理 URL 字符串，如 "http://1.2.3.4:80"
        """
        with self.lock:
            if not self.proxies:
                return None
            
            filtered = self.proxies
            if protocol:
                filtered = [p for p in self.proxies if p['url'].startswith(f"{protocol}://")]
            
            if not filtered:
                return None
            
            # 优先选择延迟低的（加权随机或简单随机）
            return random.choice(filtered)['url']

    def refresh(self):
        """手动触发全网爬取和验证"""
        print("[*] 正在刷新代理池...")
        from .fetcher import ProxyFetcher
        fetcher = ProxyFetcher()
        candidates = fetcher.fetch_all()
        
        valid_proxies = self._validate_batch(candidates)
        
        with self.lock:
            # 合并新旧代理，去重
            existing_urls = {p['url'] for p in self.proxies}
            for p in valid_proxies:
                if p['url'] not in existing_urls:
                    self.proxies.append(p)
            
            # 按延迟排序并保留前 100 个
            self.proxies.sort(key=lambda x: x['delay'])
            self.proxies = self.proxies[:100]
            
        self._save_cache()
        print(f"[*] 刷新完成，当前可用代理数: {len(self.proxies)}")

    def _validate_batch(self, urls):
        valid_list = []
        threads = []
        max_threads = 40
        
        # 限制验证数量，避免耗时过长
        if len(urls) > 500:
            urls = random.sample(urls, 500)

        def check(url):
            proxies = {"http": url, "https": url}
            try:
                start = time.time()
                resp = requests.get(self.test_url, proxies=proxies, timeout=8, headers={"User-Agent": random.choice(self.user_agents)})
                if resp.status_code == 200:
                    valid_list.append({
                        "url": url,
                        "delay": round(time.time() - start, 2),
                        "last_check": time.time()
                    })
            except: pass

        for url in urls:
            t = threading.Thread(target=check, args=(url,))
            threads.append(t)
            t.start()
            if len(threads) >= max_threads:
                for tt in threads: tt.join()
                threads = []
        for tt in threads: tt.join()
        return valid_list

    def delete_proxy(self, proxy_url):
        """如果发现代理失效，调用此方法从池中移除"""
        with self.lock:
            self.proxies = [p for p in self.proxies if p['url'] != proxy_url]
        self._save_cache()

import requests
import re
import random
import threading
from bs4 import BeautifulSoup

class ProxyFetcher:
    """
    负责从全网抓取候选代理 IP
    """
    def __init__(self):
        self.candidates = set()
        self.lock = threading.Lock()
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }

    def _add_candidate(self, ip, port, protocol):
        if re.match(r'^\d+\.\d+\.\d+\.\d+$', ip):
            self.candidates.add(f"{protocol}://{ip}:{port}")

    def fetch_kuaidaili(self):
        try:
            url = "https://www.kuaidaili.com/free/inha/1/"
            resp = requests.get(url, headers=self.headers, timeout=10)
            ips = re.findall(r'(\d+\.\d+\.\d+\.\d+)</td>\s*<td.*?>(\d+)</td>', resp.text)
            for ip, port in ips: self._add_candidate(ip, port, 'http')
        except: pass

    def fetch_89ip(self):
        try:
            url = "https://www.89ip.cn/"
            resp = requests.get(url, headers=self.headers, timeout=10)
            ips = re.findall(r'(\d+\.\d+\.\d+\.\d+)\s*</td>\s*<td>\s*(\d+)', resp.text)
            for ip, port in ips: self._add_candidate(ip, port, 'http')
        except: pass

    def fetch_proxyscrape(self):
        try:
            url = "https://api.proxyscrape.com/v4/free-proxy-list/get?request=display_proxies&proxy_format=protocolipport&format=text"
            resp = requests.get(url, headers=self.headers, timeout=15)
            for line in resp.text.strip().split('\n'):
                if '://' in line:
                    protocol, addr = line.strip().split('://')
                    if ':' in addr:
                        ip, port = addr.split(':')[:2]
                        self._add_candidate(ip, port, protocol)
        except: pass

    def fetch_github_list(self):
        urls = [
            "https://raw.githubusercontent.com/TheSpeedX/SOCKS-List/master/http.txt",
            "https://raw.githubusercontent.com/proxifly/free-proxy-list/main/proxies/protocols/socks5/data.txt"
        ]
        for url in urls:
            try:
                protocol = 'socks5' if 'socks5' in url else 'http'
                resp = requests.get(url, headers=self.headers, timeout=15)
                for line in resp.text.strip().split('\n'):
                    if ':' in line:
                        parts = line.strip().split(':')
                        if len(parts) >= 2: self._add_candidate(parts[0], parts[1], protocol)
            except: pass

    def fetch_all(self):
        methods = [self.fetch_kuaidaili, self.fetch_89ip, self.fetch_proxyscrape, self.fetch_github_list]
        threads = [threading.Thread(target=m) for m in methods]
        for t in threads: t.start()
        for t in threads: t.join()
        return list(self.candidates)

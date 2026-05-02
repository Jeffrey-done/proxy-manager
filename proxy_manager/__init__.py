from .core.manager import ProxyManager

# 提供一个默认的全局实例，方便直接使用
_default_manager = None

def get_proxy(protocol=None):
    """
    便捷接口：获取一个随机代理
    """
    global _default_manager
    if _default_manager is None:
        _default_manager = ProxyManager()
    
    proxy = _default_manager.get_proxy(protocol)
    # 如果池子空了，尝试刷新一次
    if not proxy:
        _default_manager.refresh()
        proxy = _default_manager.get_proxy(protocol)
    return proxy

def delete_proxy(proxy_url):
    """
    便捷接口：删除失效代理
    """
    global _default_manager
    if _default_manager:
        _default_manager.delete_proxy(proxy_url)

def refresh():
    """
    便捷接口：手动刷新代理池
    """
    global _default_manager
    if _default_manager is None:
        _default_manager = ProxyManager()
    _default_manager.refresh()

import json
import random
from config import Settings, USER_AGENTS, logger

def load_proxies():
    """Загрузка прокси из файла"""
    proxies = []
    
    if not Settings.PROXY_FILE.exists():
        logger.warning("Файл proxy.txt не найден, работаем без прокси")
        return proxies
    
    try:
        with open(Settings.PROXY_FILE, 'r', encoding='utf-8') as f:
            content = f.read()
            
            # Пробуем распарсить как JSON массив
            if content.strip().startswith('['):
                try:
                    data = json.loads(content)
                    for item in data:
                        if isinstance(item, dict) and 'proxy' in item:
                            proxies.append(item['proxy'])
                        elif isinstance(item, str):
                            proxies.append(item)
                except:
                    pass
            else:
                # Обычный текстовый файл
                for line in content.splitlines():
                    line = line.strip()
                    if line and not line.startswith('#'):
                        if not line.startswith(('http://', 'https://', 'socks4://', 'socks5://')):
                            # Определяем протокол по порту
                            if ':443' in line or ':8443' in line:
                                line = f"https://{line}"
                            else:
                                line = f"http://{line}"
                        proxies.append(line)
        
        logger.info(f"✅ Загружено {len(proxies)} прокси")
        for i, proxy in enumerate(proxies[:3]):
            logger.info(f"   Прокси {i+1}: {proxy}")
        
        return proxies
    except Exception as e:
        logger.error(f"Ошибка загрузки прокси: {e}")
        return []

def get_random_proxy(proxy_list):
    """Получить случайный прокси из списка"""
    if proxy_list:
        proxy = random.choice(proxy_list)
        # Логируем прокси без пароля если есть
        proxy_clean = proxy.split('@')[-1] if '@' in proxy else proxy
        logger.debug(f"Выбран прокси: {proxy_clean}")
        return proxy
    return None

def get_random_user_agent():
    """Получить случайный User-Agent"""
    return random.choice(USER_AGENTS)
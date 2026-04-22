# utils.py
import json
import random
from pathlib import Path
from config import Settings, logger

def load_proxies():
    """Загрузка прокси из файла"""
    proxies = []
    
    if not Settings.PROXY_FILE.exists():
        logger.warning("Файл proxy.txt не найден")
        return proxies
    
    try:
        with open(Settings.PROXY_FILE, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    proxies.append(line)
        
        logger.info(f"✅ Загружено {len(proxies)} прокси")
        return proxies
    except Exception as e:
        logger.error(f"Ошибка загрузки прокси: {e}")
        return []

def get_random_proxy(proxy_list):
    """Получить случайный прокси"""
    if proxy_list:
        return random.choice(proxy_list)
    return None
import requests
import time
import uuid
from typing import List, Dict, Any

class GigaChatTokenManager:
    def __init__(self, auth_key: str):
        self.auth_key = auth_key
        self.access_token = None
        self.token_expires_at = 0
        
    def get_token(self) -> str:
        """Получает актуальный токен, обновляя при необходимости"""
        # Если токен истек или его нет, обновляем
        if not self.access_token or time.time() >= self.token_expires_at:
            self._refresh_token()
        return self.access_token
    
    def _refresh_token(self):
        """Обновляет токен через GigaChat OAuth API"""
        try:
            url = "https://ngw.devices.sberbank.ru:9443/api/v2/oauth"
            headers = {
                'Content-Type': 'application/x-www-form-urlencoded',
                'Accept': 'application/json',
                'RqUID': str(uuid.uuid4()),
                'Authorization': f'Basic {self.auth_key}'
            }
            data = {'scope': 'GIGACHAT_API_PERS'}
            
            print("🔄 Обновляем токен GigaChat...")
            response = requests.post(url, headers=headers, data=data, verify=False, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                self.access_token = result['access_token']
                self.token_expires_at = time.time() + 29 * 60  # 29 минут для надежности
                print("✅ Токен GigaChat успешно обновлен")
            else:
                raise Exception(f"Ошибка получения токена: {response.status_code} - {response.text}")
                
        except Exception as e:
            print(f"❌ Ошибка обновления токена GigaChat: {e}")
            raise

# Замените на ваш реальный Authorization Key
GIGACHAT_AUTH_KEY = "MDE5OTkwMDgtZjYzYS03YWJmLWI5YjAtNDg5Y2MxMWRjYjExOmY0MTBiZjVjLTIzZTgtNDlkMC05MTk0LTdhMTBjYzJhOGM2Ng=="
giga_chat_token_manager = GigaChatTokenManager(GIGACHAT_AUTH_KEY)

def get_gigachat_config() -> Dict[str, Any]:
    token = giga_chat_token_manager.get_token()
    
    return {
        'name': 'gigachat',
        'url': 'https://gigachat.devices.sberbank.ru/api/v1/chat/completions',
        'headers': {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        },
        'data': {
            'model': 'GigaChat',
            'messages': [
                {
                    'role': 'user',
                    'content': '{prompt}'
                }
            ],
            'temperature': 0.7,
            'max_tokens': 1000,
            'stream': False
        },
        'token_manager': giga_chat_token_manager  # Добавляем менеджер токенов в конфиг
    }
def get_deepseek_config() -> Dict[str, Any]:
    token = "sk-ea17135c9403424fab94c784084ee960"
    
    return {
        'name': 'deepseek',
        'url': 'https://api.deepseek.com',
        'headers': {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        },
        'data': {
            'model': 'deepseek-chat',
            'messages': [
                {
                    'role': 'user',
                    'content': '{prompt}'
                }
            ],
            'temperature': 0.7,
            'max_tokens': 1000,
            'stream': False
        },
        
    }

def get_configs() -> List[Dict[str, Any]]:
    """Возвращает список всех доступных конфигураций"""
    configs = []
    
    # Добавляем GigaChat
    try:
        configs.append(get_gigachat_config())
        print("✅ GigaChat настроен")
    except Exception as e:
        print(f"⚠️ Не удалось настроить GigaChat: {e}")
        
    # Добавляем Deepseek
    try:
        configs.append(get_deepseek_config())
        print("✅ Deepseek настроен")
    except Exception as e:
        print(f"⚠️ Не удалось настроить Deepseek: {e}")
    
    
    return configs
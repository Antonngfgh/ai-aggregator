import aiohttp
import asyncio
import json
import requests
import uuid

def get_gigachat_token(auth_key: str) -> str:
    """Получает свежий токен GigaChat"""
    try:
        url = "https://ngw.devices.sberbank.ru:9443/api/v2/oauth"
        headers = {
            'Content-Type': 'application/x-www-form-urlencoded',
            'Accept': 'application/json',
            'RqUID': str(uuid.uuid4()),
            'Authorization': f'Basic {auth_key}'
        }
        data = {'scope': 'GIGACHAT_API_PERS'}
        
        response = requests.post(url, headers=headers, data=data, verify=False, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Токен успешно получен")
            return result['access_token']
        else:
            print(f"❌ Ошибка получения токена: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return None

async def test_gigachat():
    """Прямой тест GigaChat API с получением свежего токена"""
    
    # Замените на ваш реальный Authorization Key
    AUTH_KEY = "MDE5OTkwMDgtZjYzYS03YWJmLWI5YjAtNDg5Y2MxMWRjYjExOmY0MTBiZjVjLTIzZTgtNDlkMC05MTk0LTdhMTBjYzJhOGM2Ng=="
    
    # Получаем свежий токен
    token = get_gigachat_token(AUTH_KEY)
    if not token:
        print("❌ Не удалось получить токен")
        return
    
    url = "https://gigachat.devices.sberbank.ru/api/v1/chat/completions"
    
    headers = {
        'Authorization': f'Bearer {token}',
        'Content-Type': 'application/json',
        'Accept': 'application/json'
    }
    
    data = {
        'model': 'GigaChat',
        'messages': [
            {
                'role': 'user',
                'content': 'Кто написал Войну и Мир?'
            }
        ],
        'temperature': 0.7,
        'max_tokens': 100,
        'stream': False
    }
    
    print("📤 Отправляем запрос к GigaChat...")
    
    connector = aiohttp.TCPConnector(ssl=False)
    async with aiohttp.ClientSession(connector=connector) as session:
        async with session.post(url, json=data, headers=headers) as response:
            print(f"📥 Статус ответа: {response.status}")
            if response.status == 200:
                result = await response.json()
                print(f"✅ Успех! Ответ: {result['choices'][0]['message']['content']}")
            else:
                error_text = await response.text()
                print(f"❌ Ошибка: {error_text}")

if __name__ == "__main__":
    asyncio.run(test_gigachat())
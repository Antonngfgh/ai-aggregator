from typing import List, Dict, Any
from aggregator import AsyncAIAggregator
class AIClient:
    
    def __init__(self, configs: List[Dict[str, Any]],  timeout: float = 30.0):
        self.configs = configs
        self.timeout = timeout
        
    async def ask(self, prompt: str) -> str:
        #Метод для получения ответа на промпт
        async with AsyncAIAggregator(self.configs, self.timeout) as aggregator:
            result = await aggregator.get_response(prompt)
        
        
        if result['success']:
            return f"{result['response']} (от {result['source']})"
        else:
            return "Извините, не удалось получить ответ от AI-сервисов"
    
    async def close(self):
        #Закрытие соединений
        async with AsyncAIAggregator(self.configs, self.timeout) as aggregator:
            await aggregator.close_session()

# Функция для быстрого создания клиента
async def create_ai_client(configs: List[Dict[str, Any]], timeout: float = 30.0) -> AIClient:
    return AIClient(configs, timeout)
import asyncio
import logging
from interface import create_ai_client
from config import get_configs

# Настройка логирования для отображения информации
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def main():

    # Получаем конфигурацию
    configs = get_configs()
    
    print("🚀 Запуск AI агрегатора...")
    print(f"📡 Доступно сервисов: {len(configs)}")
    
    if not configs:
        print("❌ Нет доступных сервисов. Проверьте API ключи.")
        return
    
    # Создаём клиент
    client = await create_ai_client(configs, timeout=10.0)
    
    try:
        prompts = [
            "Привет! Как дела?",
            "Сколько времени?",
            "Гойда?",
        ]
        
        for prompt in prompts:
            print(f"\n📝 Промпт: {prompt}")
            print("⏳ Ожидаем ответа...")
            
            response = await client.ask(prompt)
            print(f"✅ Ответ: {response}")
            
            # Небольшая пауза между запросами
            await asyncio.sleep(2)
            
    except KeyboardInterrupt:
        print("\n Программа остановлена пользователем")
    except Exception as e:
        logger.error(f"Ошибка: {e}")
    finally:
        await client.close()
        print("\n Соединения закрыты")

if __name__ == "__main__":
    asyncio.run(main())
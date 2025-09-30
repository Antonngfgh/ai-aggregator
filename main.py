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
    print("💡 Вводите запросы (для выхода: quit)")
    
    try:
        while True:
            
            prompt = input("\nВаш запрос: ").strip()
            
            if prompt.lower() in ['quit', 'exit', 'e', 'q']:
                print("Выход...")
                break
            
            if not prompt:
                continue
            
            print("⏳ Обработка...")
            response = await client.ask(prompt)
            print(f"🤖 Ответ: {response}")
                 
    except KeyboardInterrupt:
        print("\n Прервано пользователем")
    except Exception as e:
        logger.error(f"Ошибка: {e}")
    finally:
        await client.close()
        print("🔌 Соединения закрыты")

if __name__ == "__main__":
    asyncio.run(main())
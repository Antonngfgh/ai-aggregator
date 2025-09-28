import aiohttp
import asyncio
from typing import List, Dict, Optional, Any
import logging
import json

logger = logging.getLogger(__name__)

class AsyncAIAggregator:
    def __init__(self, api_configs: List[Dict[str, Any]], timeout: float = 30.0):
        self.api_configs = api_configs
        self.timeout = timeout
        self.session = None
        
    async def __aenter__(self):
        await self.create_session()
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close_session()
        
    async def create_session(self):
        if self.session is None:
            self.session = aiohttp.ClientSession()
            
    async def close_session(self):
        if self.session:
            await self.session.close()
            self.session = None
    
    async def _make_gigachat_request(self, config: Dict[str, Any], prompt: str) -> Optional[str]:
        try:
            # Получаем актуальный токен
            token_manager = config.get('token_manager')
            if token_manager:
                token = token_manager.get_token()
            else:
                # Если нет менеджера токенов, используем токен из заголовков
                token = config['headers']['Authorization'].replace('Bearer ', '')
            
            # Обновляем заголовки с актуальным токеном
            headers = config.get('headers', {}).copy()
            headers['Authorization'] = f'Bearer {token}'
            
            # Подготавливаем данные запроса
            request_data = config.get('data', {}).copy()
            request_data_str = json.dumps(request_data)
            request_data_str = request_data_str.replace('"{prompt}"', json.dumps(prompt))
            request_data_str = request_data_str.replace('{prompt}', prompt)
            prepared_data = json.loads(request_data_str)
            
            # Выполняем запрос
            connector = aiohttp.TCPConnector(ssl=False)
            async with aiohttp.ClientSession(connector=connector) as gigachat_session:
                async with gigachat_session.post(
                    config['url'], 
                    json=prepared_data, 
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=self.timeout)
                ) as response:
                    
                    if response.status == 200:
                        result = await response.json()
                        return self._extract_response(result, config['name'])
                    elif response.status == 401:
                        # Если токен недействителен, обновляем и пробуем еще раз
                        logger.warning("Токен GigaChat недействителен, обновляем...")
                        if token_manager:
                            token_manager._refresh_token()  # Принудительно обновляем токен
                            return await self._make_gigachat_request(config, prompt)  # Рекурсивный вызов
                        else:
                            logger.error("Не удалось обновить токен GigaChat: нет менеджера токенов")
                            return None
                    else:
                        error_text = await response.text()
                        logger.warning(f"API {config['name']} returned status {response.status}: {error_text}")
                        return None
                        
        except asyncio.TimeoutError:
            logger.warning(f"API {config['name']} timeout")
            return None
        except Exception as e:
            logger.error(f"Error calling API {config['name']}: {str(e)}")
            return None
    
    async def _make_request(self, config: Dict[str, Any], prompt: str) -> Optional[str]:
        """Выполнение запроса к одному API"""
        try:
            # Для GigaChat используем специальный метод
            if config['name'] == 'gigachat':
                return await self._make_gigachat_request(config, prompt)
            
            # Для других API используем стандартную логику
            request_data = config.get('data', {}).copy()
            request_data_str = json.dumps(request_data)
            request_data_str = request_data_str.replace('"{prompt}"', json.dumps(prompt))
            request_data_str = request_data_str.replace('{prompt}', prompt)
            prepared_data = json.loads(request_data_str)
            
            async with self.session.post(
                config['url'], 
                json=prepared_data, 
                headers=config.get('headers', {}), 
                timeout=aiohttp.ClientTimeout(total=self.timeout)
            ) as response:
                if response.status == 200:
                    result = await response.json()
                    return self._extract_response(result, config['name'])
                else:
                    error_text = await response.text()
                    logger.warning(f"API {config['name']} returned status {response.status}: {error_text}")
                    return None
                    
        except asyncio.TimeoutError:
            logger.warning(f"API {config['name']} timeout")
            return None
        except Exception as e:
            logger.error(f"Error calling API {config['name']}: {str(e)}")
            return None
    
    def _extract_response(self, result: Any, api_name: str) -> Optional[str]:
        """Извлекает текстовый ответ из разных форматов API"""
        try:
            if api_name == 'gigachat':
                return result['choices'][0]['message']['content']
            elif api_name == 'yandexgpt':
                return result['result']['alternatives'][0]['message']['text']
            elif api_name == 'local_ai':
                if 'choices' in result:
                    return result['choices'][0]['message']['content']
                return str(result)
            return str(result)
            
        except (KeyError, IndexError, TypeError) as e:
            logger.error(f"Error parsing {api_name} response: {e}")
            return None
    
    async def get_response(self, prompt: str) -> Dict[str, Any]:
        """Получение ответа от первой сработавшей нейросети"""
        if not self.session:
            await self.create_session()
        
        # Проверяем конфигурации перед созданием задач
        valid_configs = []
        for config in self.api_configs:
            if isinstance(config, dict):
                valid_configs.append(config)
            else:
                logger.error(f"Invalid config type: {type(config)}")
        
        if not valid_configs:
            return {
                'response': None,
                'source': None,
                'success': False
            }
        
        # Создаем задачи для валидных конфигураций
        tasks = []
        config_by_task = {}
        
        for config in valid_configs:
            task = asyncio.create_task(self._make_request(config, prompt))
            tasks.append(task)
            config_by_task[task] = config
        
        try:
            # Ожидаем первый успешный ответ
            done, pending = await asyncio.wait(
                tasks,
                return_when=asyncio.FIRST_COMPLETED,
                timeout=self.timeout
            )
            
            # Обрабатываем результаты
            result = None
            source = None
            
            for task in done:
                try:
                    response = await task
                    if response is not None:
                        result = response
                        source = config_by_task[task]['name']
                        break
                except Exception as e:
                    logger.error(f"Task error: {str(e)}")
                    continue
            
            return {
                'response': result,
                'source': source,
                'success': result is not None
            }
            
        except asyncio.TimeoutError:
            logger.warning("Timeout waiting for API responses")
            return {
                'response': None,
                'source': None,
                'success': False
            }
        finally:
            # Отменяем все оставшиеся задачи
            for task in pending:
                task.cancel()
            # Ждем завершения отмененных задач
            if pending:
                await asyncio.wait(pending, timeout=0.1)
"""
Сервис для генерации описаний через GigaChat API (Сбер).
Бесплатно для некоммерческого использования.
"""
import os
import re
import asyncio
import logging
from typing import Dict, Any, Optional
from gigachat import GigaChat

logger = logging.getLogger(__name__)

class GigaChatService:
    def __init__(self):
        """Инициализация GigaChat сервиса"""
        self.credentials = os.getenv("GIGACHAT_CREDENTIALS", "")
        self.scope = os.getenv("GIGACHAT_SCOPE", "GIGACHAT_API_PERS")
        self.client = None
        self._init_client()

    def _init_client(self):
        """Инициализирует клиент GigaChat"""
        try:
            if not self.credentials:
                logger.warning("GIGACHAT_CREDENTIALS не задан в .env")
                return

            self.client = GigaChat(
                credentials=self.credentials,
                scope=self.scope,
                verify_ssl_certs=False,
                timeout=60
            )
            logger.info("✅ GigaChat клиент инициализирован")
        except Exception as e:
            logger.error(f"❌ Ошибка инициализации GigaChat: {e}")
            self.client = None

    def is_available(self) -> bool:
        """Проверяет, доступен ли сервис"""
        return self.client is not None

    async def generate_description(
        self,
        product_type: str,
        color: str,
        features: Dict[str, Any],
        style: str = "marketing",
        tone: str = "professional",
        length: str = "medium",
        custom_prompt: str = None
    ) -> Optional[str]:
        """Генерирует описание товара через GigaChat"""
        if not self.is_available():
            logger.warning("GigaChat недоступен")
            return None

        # Очищаем название товара
        product_type_clean = self._clean_product_type(product_type)

        # Строим промпт
        prompt = self._build_prompt(
            product_type_clean, color, features, style, tone, length, custom_prompt
        )

        try:
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: self.client.chat(prompt)
            )

            if response and hasattr(response, 'choices') and response.choices:
                description = response.choices[0].message.content
                return description.strip()
            else:
                logger.error("Неожиданный формат ответа GigaChat")
                return None

        except Exception as e:
            logger.error(f"Ошибка при генерации через GigaChat: {e}")
            return None

    def _clean_product_type(self, text: str) -> str:
        """Очищает название товара от английского мусора"""
        if not text:
            return "товар"

        # Удаляем "a", "an", "the" в начале
        text = re.sub(r'^a\s+', '', text, flags=re.IGNORECASE)
        text = re.sub(r'^an\s+', '', text, flags=re.IGNORECASE)
        text = re.sub(r'^the\s+', '', text, flags=re.IGNORECASE)

        # Удаляем "man wearing", "woman wearing" и т.д.
        text = re.sub(r'\s*(man|woman|person)\s+wearing\s*', ' ', text, flags=re.IGNORECASE)
        text = re.sub(r'\s*(man|woman|person)\s*$', '', text, flags=re.IGNORECASE)

        # Удаляем лишние пробелы
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()

        # Оставляем только первые 5 слов
        words = text.split()
        if len(words) > 5:
            text = ' '.join(words[:5])

        # Если текст стал пустым или слишком коротким
        if not text or len(text) < 2:
            text = "товар"

        return text.lower()

    def _build_prompt(
        self,
        product_type: str,
        color: str,
        features: Dict[str, Any],
        style: str,
        tone: str,
        length: str,
        custom_prompt: str = None
    ) -> str:
        """Строит промпт для GigaChat"""

        objects = features.get('objects', [])
        base_description = features.get('base_description', '')

        color_text = f" {color} цвета" if color and color != 'цветной' else ""
        objects_text = ", ".join(objects[:3]) if objects else ""

        # Настройки длины
        length_settings = {
            'short': 'короткое (2-3 предложения)',
            'medium': 'среднее (4-5 предложений)',
            'long': 'подробное (6-8 предложений)'
        }
        length_desc = length_settings.get(length, 'среднее')

        # Настройки тона
        tone_descs = {
            'professional': 'профессиональный, деловой, информативный',
            'friendly': 'дружелюбный, теплый, располагающий',
            'enthusiastic': 'восторженный, эмоциональный, с восклицаниями',
            'luxury': 'роскошный, премиальный, статусный'
        }
        tone_desc = tone_descs.get(tone, 'профессиональный')

        # Настройки стиля
        style_descs = {
            'marketing': 'продающее, с призывами к действию и преимуществами',
            'technical': 'техническое, с характеристиками и спецификациями',
            'seo': 'SEO-оптимизированное, с ключевыми словами',
            'simple': 'простое и понятное, без лишних деталей'
        }
        style_desc = style_descs.get(style, 'продающее')

        # Если есть кастомный промпт, используем его
        if custom_prompt and custom_prompt.strip():
            return custom_prompt.format(
                category=product_type,
                colors=color,
                description=base_description,
                objects=objects_text
            )

        # Базовый промпт
        prompt = f"""Ты — профессиональный копирайтер, создающий описания товаров для маркетплейсов (Ozon, Wildberries, Яндекс.Маркет).

Напиши {length_desc} описание товара.

Товар: {product_type}{color_text}
Характеристики: {objects_text}
Дополнительная информация: {base_description}

Требования:
- Стиль: {style_desc}
- Тональность: {tone_desc}
- Язык: русский, грамотный, без ошибок
- Не используй маркдаун и звездочки
- Не используй английские слова, только русский язык
- Если в описании товара есть английские слова — переведи их на русский

Напиши только описание, без лишних слов.

Описание:"""

        return prompt
"""
Сервис для генерации описаний через GigaChat API (Сбер).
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
        self.credentials = os.getenv("GIGACHAT_CREDENTIALS", "")
        self.scope = os.getenv("GIGACHAT_SCOPE", "GIGACHAT_API_PERS")
        self.client = None
        self._init_client()

    def _init_client(self):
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
        if not self.is_available():
            return None

        prompt = self._build_prompt(product_type, color, features, style, tone, length, custom_prompt)

        try:
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(None, lambda: self.client.chat(prompt))

            if response and hasattr(response, 'choices') and response.choices:
                description = response.choices[0].message.content
                # Очищаем от маркдауна
                description = description.replace('**', '')
                description = description.replace('__', '')
                return description.strip()
            return None
        except Exception as e:
            logger.error(f"Ошибка при генерации через GigaChat: {e}")
            return None

    def _build_prompt(self, product_type: str, color: str, features: Dict[str, Any],
                      style: str, tone: str, length: str, custom_prompt: str = None) -> str:

        objects = features.get('objects', [])
        color_text = f" {color} цвета" if color and color != 'цветной' else ""
        objects_text = ", ".join(objects[:3]) if objects else ""

        length_settings = {
            'short': 'короткое (2-3 предложения)',
            'medium': 'среднее (4-5 предложений)',
            'long': 'подробное (6-8 предложений)'
        }
        length_desc = length_settings.get(length, 'среднее')

        tone_descs = {
            'professional': 'профессиональный, деловой',
            'friendly': 'дружелюбный, теплый',
            'enthusiastic': 'восторженный, эмоциональный',
            'luxury': 'роскошный, премиальный'
        }
        tone_desc = tone_descs.get(tone, 'профессиональный')

        style_descs = {
            'marketing': 'продающее, с преимуществами',
            'technical': 'техническое, с характеристиками',
            'seo': 'SEO-оптимизированное',
            'simple': 'простое и понятное'
        }
        style_desc = style_descs.get(style, 'продающее')

        if custom_prompt and custom_prompt.strip():
            return custom_prompt

        prompt = f"""Ты — профессиональный копирайтер.

Напиши {length_desc} описание товара ТОЛЬКО НА РУССКОМ ЯЗЫКЕ.

Товар: {product_type}{color_text}
Характеристики: {objects_text}

СТРОГО ЗАПРЕЩЕНО использовать английские слова. Пиши только по-русски.

Стиль: {style_desc}
Тональность: {tone_desc}

Описание:"""

        return prompt
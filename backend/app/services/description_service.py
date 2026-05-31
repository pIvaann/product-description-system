from typing import Dict, Any, List
import random
import re
from collections import defaultdict
import os
from .gigachat_service import GigaChatService

# Инициализация GigaChat
gigachat = GigaChatService()

used_templates = defaultdict(list)


class DescriptionGenerator:
    def __init__(self):
        print("✅ Генератор описаний готов (универсальная версия)")

    async def generate_description(
            self,
            features: Dict[str, Any],
            template_style: str = "marketing",
            custom_prompt: str = None,
            settings: dict = None,
            generation_id: str = None
    ) -> Dict[str, Any]:

        base_desc = features.get('base_description', '')
        objects = features.get('objects', [])
        colors = features.get('colors', [])

        # Преобразуем RGB в названия цветов
        color_names = self._get_color_names(colors)
        main_color = color_names[0] if color_names else ""

        # Очищаем базовое описание от лишнего
        base_desc_clean = self._clean_description(base_desc)

        # Формируем список объектов
        objects_text = ", ".join(objects[:3]) if objects else base_desc_clean

        print(f"Обнаружено на фото: {base_desc_clean}")
        print(f"Объекты: {objects}")
        print(f"Цвета: {color_names}")

        if settings is None:
            settings = {}

        self.current_tone = settings.get('tone', 'professional')
        self.current_use_emojis = settings.get('use_emojis', 1)
        self.current_use_bullet_points = settings.get('use_bullet_points', 1)
        self.current_length = settings.get('description_length', 'medium')
        self.current_include_colors = settings.get('include_colors', 1)

        has_custom_prompt = custom_prompt and custom_prompt.strip() and len(custom_prompt.strip()) > 10

        description = None

        # Пытаемся использовать GigaChat (если настроен)
        use_gigachat = True
        if use_gigachat and gigachat.is_available():
            print("🎯 Генерация через GigaChat...")
            description = await gigachat.generate_description(
                product_type=base_desc_clean,
                color=main_color,
                features={"objects": objects, "base_description": base_desc_clean},
                style=template_style,
                tone=self.current_tone,
                length=self.current_length,
                custom_prompt=custom_prompt if has_custom_prompt else None
            )

        # Если GigaChat не сработал, используем универсальный шаблон
        if not description:
            print("🔄 Используем универсальную генерацию...")
            if has_custom_prompt:
                description = self._from_custom_prompt(custom_prompt, base_desc_clean, main_color, objects)
            else:
                description = self._get_universal_description(
                    base_desc_clean, main_color, objects,
                    template_style, self.current_tone, self.current_length,
                    self.current_use_emojis, self.current_use_bullet_points
                )

        # Генерируем заголовок
        title = await self._get_universal_title(base_desc_clean, main_color)
        short_description = description.split('.')[0] + '.' if '.' in description else description[:100]

        return {
            "title": title,
            "short_description": short_description,
            "full_description": description,
            "style": template_style,
            "attributes": {
                "description": base_desc_clean,
                "colors": color_names,
                "objects": objects
            }
        }

    def _clean_description(self, text: str) -> str:
        """Очищает базовое описание от лишних слов и английского мусора"""

        # Список слов для удаления
        remove_words = [
            'a man wearing', 'a woman wearing', 'a person wearing',
            'a man', 'a woman', 'a person', 'wearing', 'with',
            'man', 'woman', 'person', 'people', 'human',
            'there is', 'there are', 'this is', 'that is',
            'in the', 'on the', 'at the', 'of the',
            'black shirt and', 'white shirt and', 'red shirt and',
            'a black', 'a white', 'a red', 'a blue', 'a green'
        ]

        # Удаляем фразы
        for phrase in remove_words:
            text = text.replace(phrase, '')

        # Удаляем одиночные буквы a, an, the в начале
        text = re.sub(r'^a\s+', '', text)
        text = re.sub(r'^an\s+', '', text)
        text = re.sub(r'^the\s+', '', text)

        # Удаляем лишние пробелы
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()

        # Если осталась английская фраза из 1-2 слов — удаляем
        words = text.split()
        if len(words) <= 2 and all(w.isalpha() and len(w) < 6 for w in words):
            # Проверяем, не русское ли слово
            import unicodedata
            def is_cyrillic(word):
                return any('Cyrillic' in unicodedata.name(ch, '') for ch in word)

            if not any(is_cyrillic(w) for w in words):
                text = ""

        # Делаем первую букву заглавной
        if text and len(text) > 0:
            text = text[0].upper() + text[1:]

        # Если после очистки текст пустой, возвращаем стандартное описание
        if not text or len(text) < 3:
            text = "Качественный товар"

        print(f"Очищенное описание: {text}")

        return text

    def _get_emoji(self, use_emojis: int, tone: str) -> str:
        """Возвращает эмодзи"""
        if not use_emojis:
            return ""

        emojis = {
            'professional': ['✨', '💎', '⭐'],
            'friendly': ['😊', '👍', '👌'],
            'enthusiastic': ['🔥', '🎉', '⚡'],
            'luxury': ['👑', '💎', '✨']
        }
        return random.choice(emojis.get(tone, emojis['professional']))

    def _get_universal_description(
            self, description: str, color: str, objects: list,
            style: str, tone: str, length: str, use_emojis: int, use_bullet_points: int
    ) -> str:
        """Универсальное описание для любых товаров"""

        emoji = self._get_emoji(use_emojis, tone)
        color_text = f" {color} цвета" if color else ""

        # Настройки длины
        if length == 'short':
            templates = [
                f"{emoji} {description}{color_text}. Отличное качество по доступной цене.",
                f"{emoji} {description}{color_text} — идеальный выбор для вас!",
                f"{description}{color_text}. Рекомендуем к покупке!"
            ]
        elif length == 'long':
            templates = [
                f"""{emoji} {description}{color_text}.

Этот товар отличается высоким качеством и надежностью. Изготовлен из качественных материалов, обеспечивающих долговечность и комфорт в использовании.

✨ Особенности:
• Высокое качество материалов
• Современный дизайн
• Удобство в использовании
• Доступная цена

Не упустите возможность приобрести этот товар по выгодной цене! Доставка по всей России.""",

                f"""{emoji} {description}{color_text} — отличный выбор для дома и не только.

Почему стоит купить?
• Гарантированное качество
• Надежные материалы
• Стильный внешний вид
• Приемлемая цена

Успейте заказать по специальной цене!"""
            ]
        else:  # medium
            templates = [
                f"{emoji} {description}{color_text}. Высокое качество, надежность и стильный дизайн по доступной цене.",
                f"{emoji} {description}{color_text} — лучший выбор для тех, кто ценит качество и комфорт.",
                f"{description}{color_text}. Отличное соотношение цены и качества. Рекомендуем!"
            ]

        description_text = random.choice(templates)

        # Добавляем объекты если есть
        if objects and len(objects) > 0 and length != 'short':
            objects_str = ", ".join(objects[:2])
            description_text += f" В составе: {objects_str}."

        return description_text

    async def _get_universal_title(self, description: str, color: str) -> str:
        """Универсальный заголовок с переводом"""
        color_prefix = f"{color} " if color and color != 'цветной' else ""

        # Берем первые 3-5 слов из описания для заголовка
        words = description.split()
        if len(words) > 4:
            title_base = ' '.join(words[:4])
        else:
            title_base = description

        # Переводим на русский если есть английские слова
        if re.search(r'[a-zA-Z]', title_base):
            try:
                from deep_translator import GoogleTranslator
                translator = GoogleTranslator(source='en', target='ru')
                translated = translator.translate(title_base)
                if translated:
                    title_base = translated
            except Exception as e:
                print(f"Ошибка перевода заголовка: {e}")

        titles = [
            f"{color_prefix}{title_base}",
            f"{title_base} — отличный выбор",
            f"Купить {color_prefix}{title_base}"
        ]

        return random.choice(titles)

    def _get_color_names(self, rgb_colors: List[str]) -> List[str]:
        """Преобразует RGB коды в названия цветов используя евклидово расстояние"""

        # Эталонные цвета (R, G, B, название)
        reference_colors = [
            (0, 0, 0, 'черный'),  # Черный
            (255, 255, 255, 'белый'),  # Белый
            (255, 0, 0, 'красный'),  # Красный
            (0, 255, 0, 'зеленый'),  # Зеленый
            (0, 0, 255, 'синий'),  # Синий
            (255, 255, 0, 'желтый'),  # Желтый
            (255, 165, 0, 'оранжевый'),  # Оранжевый
            (255, 192, 203, 'розовый'),  # Розовый
            (128, 0, 128, 'фиолетовый'),  # Фиолетовый
            (165, 42, 42, 'коричневый'),  # Коричневый
            (128, 128, 128, 'серый'),  # Серый
            (192, 192, 192, 'светло-серый'),  # Светло-серый
            (64, 64, 64, 'темно-серый'),  # Темно-серый
            (0, 128, 128, 'бирюзовый'),  # Бирюзовый
            (255, 20, 147, 'малиновый'),  # Малиновый
            (147, 112, 219, 'лавандовый'),  # Лавандовый
            (210, 105, 30, 'шоколадный'),  # Шоколадный
            (0, 100, 0, 'темно-зеленый'),  # Темно-зеленый
            (100, 0, 0, 'бордовый'),  # Бордовый
            (25, 25, 112, 'темно-синий'),  # Темно-синий
        ]

        def color_distance(rgb1, rgb2):
            """Евклидово расстояние между двумя RGB цветами"""
            return ((rgb1[0] - rgb2[0]) ** 2 +
                    (rgb1[1] - rgb2[1]) ** 2 +
                    (rgb1[2] - rgb2[2]) ** 2) ** 0.5

        colors = []

        for rgb_str in rgb_colors:
            try:
                # Парсим RGB значения
                numbers = re.findall(r'\d+', rgb_str)
                if len(numbers) == 3:
                    r = int(numbers[0])
                    g = int(numbers[1])
                    b = int(numbers[2])

                    # Ищем ближайший эталонный цвет
                    min_distance = float('inf')
                    best_match = 'цветной'

                    for ref_r, ref_g, ref_b, ref_name in reference_colors:
                        dist = color_distance((r, g, b), (ref_r, ref_g, ref_b))
                        if dist < min_distance:
                            min_distance = dist
                            best_match = ref_name

                    # Если расстояние большое, определяем по яркости
                    if min_distance > 150:
                        brightness = (r + g + b) // 3
                        if brightness < 50:
                            best_match = 'черный'
                        elif brightness > 220:
                            best_match = 'белый'
                        else:
                            best_match = 'цветной'

                    colors.append(best_match)
                else:
                    colors.append('')
            except Exception as e:
                print(f"Ошибка парсинга цвета: {e}")
                colors.append('')

        # Убираем пустые и дубликаты
        unique_colors = []
        for c in colors:
            if c and c not in unique_colors:
                unique_colors.append(c)

        # Убираем белый/черный/серый, если есть более насыщенный цвет
        if len(unique_colors) > 1:
            exclude = ['белый', 'черный', 'серый', 'светло-серый', 'темно-серый']
            non_neutral = [c for c in unique_colors if c not in exclude]
            if non_neutral:
                unique_colors = non_neutral

        print(f"Распознанные цвета RGB: {rgb_colors} -> {unique_colors}")

        return unique_colors[:1] if unique_colors else ['']

    def _from_custom_prompt(self, template: str, description: str, color: str, objects: list) -> str:
        """Кастомный промпт"""
        result = template
        result = result.replace('{category}', description)
        result = result.replace('{colors}', color)
        result = result.replace('{objects}', ', '.join(objects[:2]) if objects else description)
        return result
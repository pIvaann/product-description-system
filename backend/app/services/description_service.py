from typing import Dict, Any, List
import random
import re
from collections import defaultdict
import os
from .gigachat_service import GigaChatService

gigachat = GigaChatService()
used_templates = defaultdict(list)


class DescriptionGenerator:
    def __init__(self):
        print("✅ Генератор описаний готов")

    def _remove_english_words(self, text: str) -> str:
        """Удаляет английские слова из текста"""
        if not text:
            return text

        # Удаляем звездочки
        text = text.replace('**', '')
        text = text.replace('__', '')

        # Удаляем английские слова (любые последовательности латиницы)
        text = re.sub(r'[a-zA-Z]{2,}', '', text)

        # Удаляем одиночные английские буквы
        text = re.sub(r'[a-zA-Z]', '', text)

        # Очищаем лишние пробелы
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()

        if text and len(text) > 0:
            text = text[0].upper() + text[1:]

        return text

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

        # Очищаем и переводим
        color_names = self._get_color_names(colors)
        main_color = color_names[0] if color_names else ""
        base_desc_clean = self._clean_description(base_desc)

        print(f"Обнаружено: {base_desc_clean}")
        print(f"Цвета: {color_names}")

        if settings is None:
            settings = {}

        self.current_tone = settings.get('tone', 'professional')
        self.current_use_emojis = settings.get('use_emojis', 1)
        self.current_length = settings.get('description_length', 'medium')
        self.current_include_colors = settings.get('include_colors', 1)

        has_custom_prompt = custom_prompt and custom_prompt.strip() and len(custom_prompt.strip()) > 10

        description = None

        # Пытаемся использовать GigaChat
        if gigachat.is_available():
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
            if description:
                description = self._remove_english_words(description)

        # Запасной вариант
        if not description:
            print("🔄 Шаблонная генерация...")
            if has_custom_prompt:
                description = self._from_custom_prompt(custom_prompt, base_desc_clean, main_color, objects)
            else:
                description = self._get_universal_description(base_desc_clean, main_color)
            description = self._remove_english_words(description)

        title = await self._get_universal_title(base_desc_clean, main_color)
        title = self._remove_english_words(title)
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
        """Очищает описание"""
        remove_phrases = [
            'a man wearing', 'a woman wearing', 'a person wearing',
            'a man', 'a woman', 'a person', 'wearing', 'with',
            'there is', 'there are', 'this is', 'that is'
        ]
        for phrase in remove_phrases:
            text = text.replace(phrase, '')

        text = re.sub(r'^a\s+', '', text)
        text = re.sub(r'^an\s+', '', text)
        text = re.sub(r'^the\s+', '', text)
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()

        if text and len(text) > 0:
            text = text[0].upper() + text[1:]

        if not text or len(text) < 3:
            text = "Товар"

        return text

    def _get_universal_description(self, description: str, color: str) -> str:
        color_text = f" {color} цвета" if color else ""
        templates = [
            f"{description}{color_text}. Отличное качество по доступной цене.",
            f"{description}{color_text}. Рекомендуем к покупке!",
        ]
        return random.choice(templates)

    async def _get_universal_title(self, description: str, color: str) -> str:
        color_prefix = f"{color} " if color and color != 'цветной' else ""
        words = description.split()
        if len(words) > 4:
            title_base = ' '.join(words[:4])
        else:
            title_base = description
        return f"{color_prefix}{title_base}"

    def _get_color_names(self, rgb_colors: List[str]) -> List[str]:
        """Преобразует RGB коды в названия цветов"""

        color_map = {
            'rgb(0,0,0)': 'черный', 'rgb(27,27,27)': 'черный', 'rgb(30,30,30)': 'черный', 'rgb(40,40,40)': 'черный',
            'rgb(255,255,255)': 'белый', 'rgb(254,254,253)': 'белый', 'rgb(250,250,250)': 'белый',
            'rgb(200,50,50)': 'красный', 'rgb(220,60,60)': 'красный', 'rgb(180,40,40)': 'красный',
            'rgb(50,50,200)': 'синий', 'rgb(60,60,220)': 'синий', 'rgb(40,40,180)': 'синий',
            'rgb(87,87,65)': 'зеленый', 'rgb(100,200,100)': 'зеленый', 'rgb(60,150,60)': 'зеленый',
            'rgb(100,100,100)': 'серый', 'rgb(128,128,128)': 'серый', 'rgb(150,150,150)': 'серый',
            'rgb(160,126,109)': 'коричневый', 'rgb(150,100,50)': 'коричневый',
            'rgb(193,165,145)': 'бежевый', 'rgb(200,150,100)': 'бежевый',
            'rgb(255,255,0)': 'желтый', 'rgb(255,200,50)': 'желтый',
            'rgb(255,200,100)': 'оранжевый', 'rgb(200,100,150)': 'розовый'
        }

        colors = []
        for rgb in rgb_colors[:2]:
            if rgb in color_map:
                colors.append(color_map[rgb])
            else:
                try:
                    numbers = re.findall(r'\d+', rgb)
                    if len(numbers) == 3:
                        r, g, b = int(numbers[0]), int(numbers[1]), int(numbers[2])
                        # Определяем по яркости и доминирующему каналу
                        if r > 200 and g < 100 and b < 100:
                            colors.append('красный')
                        elif r < 100 and g > 200 and b < 100:
                            colors.append('зеленый')
                        elif r < 100 and g < 100 and b > 200:
                            colors.append('синий')
                        elif r > 200 and g > 200 and b < 100:
                            colors.append('желтый')
                        elif r > 200 and g > 200 and b > 200:
                            colors.append('белый')
                        elif r < 80 and g < 80 and b < 80:
                            colors.append('черный')
                        else:
                            colors.append('цветной')
                    else:
                        colors.append('')
                except:
                    colors.append('')

        unique_colors = []
        for c in colors:
            if c and c not in unique_colors:
                unique_colors.append(c)

        # Убираем нейтральные цвета, если есть насыщенные
        if len(unique_colors) > 1:
            neutral = ['белый', 'черный', 'серый', 'цветной']
            non_neutral = [c for c in unique_colors if c not in neutral]
            if non_neutral:
                unique_colors = non_neutral

        return unique_colors[:1] if unique_colors else ['']

        def find_closest(r, g, b):
            min_dist = float('inf')
            closest = 'цветной'
            for (rr, gg, bb), name in color_map.items():
                dist = (r - rr) ** 2 + (g - gg) ** 2 + (b - bb) ** 2
                if dist < min_dist:
                    min_dist = dist
                    closest = name
            if min_dist > 20000:
                brightness = (r + g + b) // 3
                if brightness < 50:
                    return 'черный'
                if brightness > 220:
                    return 'белый'
                return 'серый'
            return closest

        colors = []
        for rgb_str in rgb_colors:
            try:
                numbers = re.findall(r'\d+', rgb_str)
                if len(numbers) == 3:
                    r, g, b = int(numbers[0]), int(numbers[1]), int(numbers[2])
                    colors.append(find_closest(r, g, b))
            except:
                pass

        unique = []
        for c in colors:
            if c and c not in unique:
                unique.append(c)

        return unique[:1] if unique else ['']

    def _from_custom_prompt(self, template: str, description: str, color: str, objects: list) -> str:
        result = template
        result = result.replace('{category}', description)
        result = result.replace('{colors}', color)
        result = result.replace('{objects}', ', '.join(objects[:2]) if objects else description)
        return result
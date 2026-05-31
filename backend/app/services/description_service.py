from typing import Dict, Any, List
import random
import re
from collections import defaultdict

# Хранилище использованных шаблонов для каждого изображения
used_templates = defaultdict(list)


class DescriptionGenerator:
    def __init__(self):
        print("✅ Генератор описаний готов (с вариативностью)")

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

        # Определяем категорию и тип товара
        category, product_type = self._detect_category_and_type(base_desc, objects)

        # Преобразуем RGB в названия цветов
        color_names = self._get_color_names(colors)
        main_color = color_names[0] if color_names else ""

        print(f"Определено: категория={category}, тип={product_type}, цвет={main_color}")
        print(f"Цвета (RGB): {colors} → Названия: {color_names}")

        # Получаем настройки
        if settings is None:
            settings = {}

        self.current_tone = settings.get('tone', 'professional')
        self.current_use_emojis = settings.get('use_emojis', 1)
        self.current_use_bullet_points = settings.get('use_bullet_points', 1)
        self.current_length = settings.get('description_length', 'medium')
        self.current_include_colors = settings.get('include_colors', 1)
        self.current_include_materials = settings.get('include_materials', 1)
        self.current_include_benefits = settings.get('include_benefits', 1)

        print(f"Настройки: tone={self.current_tone}, length={self.current_length}, emojis={self.current_use_emojis}")

        has_custom_prompt = custom_prompt and custom_prompt.strip() and len(custom_prompt.strip()) > 10

        if has_custom_prompt:
            description = self._from_custom_prompt(custom_prompt, product_type, main_color, objects)
        else:
            description = self._get_description_by_category_with_variety(
                category, product_type, main_color, base_desc, objects, generation_id
            )

        title = self._get_title(category, product_type, main_color)
        short_description = description.split('.')[0] + '.' if '.' in description else description[:100]

        return {
            "title": title,
            "short_description": short_description,
            "full_description": description,
            "style": template_style,
            "attributes": {
                "category": category,
                "product_type": product_type,
                "colors": color_names,
                "objects": objects,
                "base_description": base_desc
            }
        }

    def _get_emoji(self) -> str:
        """Возвращает эмодзи в зависимости от тональности"""
        if not self.current_use_emojis:
            return ""

        emojis = {
            'professional': ['✨', '💎', '⭐', '📌', '🔹'],
            'friendly': ['😊', '👍', '👌', '💪', '🎯'],
            'enthusiastic': ['🔥', '🎉', '⚡', '💥', '🚀'],
            'luxury': ['👑', '💎', '✨', '🌟', '💫']
        }
        return random.choice(emojis.get(self.current_tone, emojis['professional']))

    def _get_length_multiplier(self) -> int:
        """Возвращает множитель длины"""
        return {'short': 1, 'medium': 2, 'long': 3}.get(self.current_length, 2)

    def _get_description_by_category_with_variety(
            self, category: str, product_type: str, color: str, description: str, objects: list,
            generation_id: str = None
    ) -> str:
        """Возвращает описание с вариативностью"""

        if category == 'grill':
            return self._grill_description_variety(product_type, color, generation_id)
        elif category == 'furniture':
            return self._furniture_description_variety(product_type, color, generation_id)
        elif category == 'electronics':
            return self._electronics_description_variety(product_type, color, generation_id)
        elif category == 'clothing':
            return self._clothing_description_variety(product_type, color, description, objects, generation_id)
        else:
            return self._general_description_variety(product_type, color, generation_id)

    def _get_unused_index(self, max_index: int, used_key: str) -> int:
        """Возвращает неиспользованный индекс шаблона"""
        used = used_templates.get(used_key, [])

        if len(used) >= max_index:
            used_templates[used_key] = []
            used = []

        available = [i for i in range(max_index) if i not in used]

        if not available:
            available = list(range(max_index))

        chosen = random.choice(available)
        used_templates[used_key].append(chosen)

        return chosen

    def _clothing_description_variety(self, product_type: str, color: str, description: str, objects: list,
                                      generation_id: str = None) -> str:
        """Описание для одежды с вариативностью"""
        color_text = f" {color}" if color and self.current_include_colors else ""
        used_key = f"clothing_{product_type}_{generation_id or 'default'}"
        emoji = self._get_emoji()
        length_mult = self._get_length_multiplier()

        templates = {
            1: [  # Короткое
                f"{emoji} {product_type.capitalize()}{color_text}. Качественный материал, отличная посадка. Рекомендуем!",
                f"{emoji} {product_type.capitalize()}{color_text} — идеальный выбор для повседневной носки.",
                f"{product_type.capitalize()}{color_text}. Комфорт и стиль в каждой детали."
            ],
            2: [  # Среднее
                f"""{emoji} {product_type.capitalize()}{color_text} — идеальный выбор для повседневного гардероба.

Сочетает в себе комфорт и стиль. Изготовлен из качественных материалов, обеспечивающих приятные тактильные ощущения.

Отличное решение для создания базового образа. Рекомендуем!""",

                f"""{emoji} {product_type.capitalize()}{color_text} — то, что нужно для комфортной жизни!

Мягкий, теплый, стильный — этот {product_type} станет вашим фаворитом. Доступная цена и высокое качество ждут вас!""",

                f"""{product_type.capitalize()}{color_text}. Характеристики: универсальный размер, качественный материал.

Преимущества:
• Не требует особого ухода
• Сохраняет форму после стирки
• Подходит для любой погоды

Заказывайте сегодня!"""
            ],
            3: [  # Длинное
                f"""{emoji} {product_type.capitalize()}{color_text} премиум-класса.

Эксклюзивная модель из коллекции этого сезона. {product_type.capitalize()} отличается безупречным кроем и изысканным дизайном.

✨ Особенности:
• Высококачественные материалы
• Продуманный крой
• Универсальный размер

Оцените качество, которое вы заслуживаете. Количество ограничено!""",

                f"""{emoji} {product_type.capitalize()}{color_text} — ваша надежная защита от непогоды.

Этот {product_type} сочетает в себе элегантность и практичность. Изготовлен из качественных материалов, обеспечивающих комфорт.

УНИВЕРСАЛЬНОСТЬ

Лаконичный дизайн делает этот {product_type} основой вашего гардероба. Он легко сочетается с джинсами, брюками, юбками.

Создавайте стильные образы каждый день! Закажите свой идеальный {product_type} сейчас!"""
            ]
        }

        available_templates = templates.get(length_mult, templates[2])
        idx = self._get_unused_index(len(available_templates), used_key)
        return available_templates[idx]

    def _grill_description_variety(self, product_type: str, color: str, generation_id: str = None) -> str:
        """Описание для мангалов с вариативностью"""
        color_text = f" {color}" if color and self.current_include_colors else ""
        used_key = f"grill_{generation_id or 'default'}"
        emoji = self._get_emoji()
        length_mult = self._get_length_multiplier()

        templates = {
            1: [
                f"{emoji} {product_type.capitalize()}{color_text}. Жаропрочная сталь, устойчивая конструкция.",
                f"{emoji} {product_type.capitalize()}{color_text} для идеального шашлыка на природе."
            ],
            2: [
                f"""{emoji} {product_type.capitalize()}{color_text} для настоящих ценителей шашлыка.

Жаропрочная сталь, устойчивая конструкция, удобная высота. Все для идеального приготовления мяса.

Берите с собой на природу — компактно складывается и легко моется.""",

                f"""{emoji} {product_type.capitalize()}{color_text} — незаменимый помощник на пикнике!

Особенности:
• Толстый металл не прогорает
• Регулируемая решетка
• Антипригарное покрытие

Сделайте свой отдых вкуснее!"""
            ],
            3: [
                f"""{emoji} {product_type.capitalize()}{color_text} от проверенного производителя.

Подарите себе и близким ароматные шашлыки без хлопот. {product_type.capitalize()} собирается за 5 минут и служит годами.

🔥 Преимущества:
• Жаропрочная сталь
• Устойчивые ножки
• Простота сборки
• Легкий уход

Заказывайте сейчас — действует скидка на первую покупку!"""
            ]
        }

        available_templates = templates.get(length_mult, templates[2])
        idx = self._get_unused_index(len(available_templates), used_key)
        return available_templates[idx]

    def _furniture_description_variety(self, product_type: str, color: str, generation_id: str = None) -> str:
        """Описание для мебели с вариативностью"""
        color_text = f" {color}" if color and self.current_include_colors else ""
        used_key = f"furniture_{generation_id or 'default'}"
        emoji = self._get_emoji()
        length_mult = self._get_length_multiplier()

        templates = {
            1: [
                f"{emoji} {product_type.capitalize()}{color_text}. Качественные материалы, стильный дизайн.",
                f"{emoji} {product_type.capitalize()}{color_text} для вашего уютного дома."
            ],
            2: [
                f"""{emoji} {product_type.capitalize()}{color_text} — стильное решение для вашего дома.

Качественные материалы, надежная фурнитура, современный дизайн. {product_type.capitalize()} прослужит долгие годы.

Доставка, сборка, гарантия — все включено!""",

                f"""{emoji} {product_type.capitalize()}{color_text}. Создайте уют в своем доме!

• Экологичные материалы
• Устойчивая конструкция
• Простота ухода

Преобразите интерьер с минимальными затратами!"""
            ],
            3: [
                f"""{emoji} {product_type.capitalize()}{color_text} — идеальное сочетание цены и качества.

Компактный размер, удобная форма, приятный цвет. {product_type.capitalize()} подойдет для любой комнаты.

✨ Преимущества:
• Экологичные материалы
• Надежная конструкция
• Простота сборки
• Долговечность

Оцените комфорт уже сегодня!"""
            ]
        }

        available_templates = templates.get(length_mult, templates[2])
        idx = self._get_unused_index(len(available_templates), used_key)
        return available_templates[idx]

    def _electronics_description_variety(self, product_type: str, color: str, generation_id: str = None) -> str:
        """Описание для электроники с вариативностью"""
        color_text = f" {color}" if color and self.current_include_colors else ""
        used_key = f"electronics_{generation_id or 'default'}"
        emoji = self._get_emoji()
        length_mult = self._get_length_multiplier()

        templates = {
            1: [
                f"{emoji} {product_type.capitalize()}{color_text}. Высокая производительность, стильный дизайн.",
                f"{emoji} Современный {product_type}{color_text} по доступной цене."
            ],
            2: [
                f"""{emoji} {product_type.capitalize()}{color_text} — современные технологии по доступной цене.

Высокая производительность, долгое время работы, стильный дизайн. {product_type.capitalize()} станет вашим надежным помощником.

Гарантия 12 месяцев. Заказывайте!""",

                f"""{emoji} {product_type.capitalize()}{color_text} — выбор тех, кто ценит качество.

Характеристики:
• Быстрый отклик
• Интуитивно понятный интерфейс
• Энергоэффективность

Успейте купить по специальной цене!"""
            ],
            3: [
                f"""{emoji} {product_type.capitalize()}{color_text} — обновите свои гаджеты!

Передовые функции, надежная сборка, доступная цена. {product_type.capitalize()} превзойдет ваши ожидания.

⚡ Технические характеристики:
• Высокая производительность
• Долгое время работы
• Быстрая зарядка
• Совместимость с популярными сервисами

Бесплатная доставка по городу!"""
            ]
        }

        available_templates = templates.get(length_mult, templates[2])
        idx = self._get_unused_index(len(available_templates), used_key)
        return available_templates[idx]

    def _general_description_variety(self, product_type: str, color: str, generation_id: str = None) -> str:
        """Универсальное описание с вариативностью"""
        color_text = f" {color}" if color and self.current_include_colors else ""
        used_key = f"general_{generation_id or 'default'}"
        emoji = self._get_emoji()
        length_mult = self._get_length_multiplier()

        templates = {
            1: [
                f"{emoji} {product_type.capitalize()}{color_text}. Качество и надежность по доступной цене.",
                f"{emoji} Отличный выбор — {product_type}{color_text} для вас!"
            ],
            2: [
                f"""{emoji} {product_type.capitalize()}{color_text} — отличный выбор для вас и вашей семьи.

Качество, надежность, доступная цена — все это о нашем {product_type}е.

Успейте заказать по выгодной цене!""",

                f"""{emoji} {product_type.capitalize()}{color_text} — лучшее предложение на рынке!

Преимущества:
• Гарантия качества
• Быстрая доставка
• Приемлемая цена

Не упустите возможность!"""
            ],
            3: [
                f"""{emoji} {product_type.capitalize()}{color_text} — то, что вы искали!

Стильный дизайн, удобство использования, долговечность. {product_type.capitalize()} прослужит вам долго.

✨ Почему выбирают нас:
• Высокое качество материалов
• Доступные цены
• Быстрая доставка
• Гарантия качества

Заказывайте сейчас — количество ограничено!"""
            ]
        }

        available_templates = templates.get(length_mult, templates[2])
        idx = self._get_unused_index(len(available_templates), used_key)
        return available_templates[idx]

    def _detect_category_and_type(self, description: str, objects: list) -> tuple:
        """Определяет категорию и тип товара"""
        desc_lower = description.lower()
        all_text = desc_lower + ' ' + ' '.join(objects)

        clothing_keywords = [
            'shirt', 'sweater', 'jacket', 'pants', 'dress', 'hat', 'coat',
            't-shirt', 'tshirt', 'hoodie', 'blouse', 'skirt', 'turtleneck',
            'свитер', 'рубашка', 'куртка', 'платье', 'шапка', 'футболка', 'водолазка'
        ]

        if any(word in all_text for word in clothing_keywords):
            return 'clothing', self._get_clothing_type(all_text)

        if any(word in all_text for word in ['grill', 'barbecue', 'мангал', 'гриль', 'charcoal', 'bbq']):
            return 'grill', 'мангал'

        if any(word in all_text for word in ['sofa', 'диван', 'chair', 'стул', 'table', 'стол', 'bed', 'кровать']):
            return 'furniture', 'мебель'

        if any(word in all_text for word in ['phone', 'телефон', 'laptop', 'ноутбук', 'tv', 'телевизор']):
            return 'electronics', 'электроника'

        return 'general', 'товар'

    def _get_clothing_type(self, text: str) -> str:
        if 'turtleneck' in text or 'водолазка' in text:
            return 'водолазка'
        if 'sweater' in text or 'свитер' in text:
            return 'свитер'
        if 'shirt' in text or 'рубашка' in text or 'футболка' in text or 't-shirt' in text:
            return 'футболка'
        if 'jacket' in text or 'куртка' in text:
            return 'куртка'
        if 'dress' in text or 'платье' in text:
            return 'платье'
        return 'одежда'

    def _get_color_names(self, rgb_colors: List[str]) -> List[str]:
        """Преобразует RGB коды в названия цветов"""

        # Карта точных соответствий
        exact_color_map = {
            'rgb(0,0,0)': 'черный',
            'rgb(27,27,27)': 'черный',
            'rgb(255,255,255)': 'белый',
            'rgb(254,254,253)': 'белый',
            'rgb(250,250,250)': 'белый',
            'rgb(87,87,65)': 'зеленый',
            'rgb(100,100,100)': 'серый',
            'rgb(128,128,128)': 'серый',
            'rgb(160,126,109)': 'коричневый',
            'rgb(193,165,145)': 'бежевый',
            'rgb(200,50,50)': 'красный',
            'rgb(220,60,60)': 'красный',
            'rgb(50,50,200)': 'синий',
            'rgb(60,60,220)': 'синий',
            'rgb(255,255,0)': 'желтый',
            'rgb(255,200,100)': 'оранжевый',
            'rgb(100,200,100)': 'зеленый',
            'rgb(200,150,100)': 'бежевый',
            'rgb(150,100,50)': 'коричневый',
            'rgb(200,100,150)': 'розовый'
        }

        colors = []

        for rgb in rgb_colors[:2]:
            # Сначала проверяем точное соответствие
            if rgb in exact_color_map:
                colors.append(exact_color_map[rgb])
                continue

            # Пытаемся распарсить RGB значения
            try:
                # Извлекаем числа из строки RGB
                numbers = re.findall(r'\d+', rgb)
                if len(numbers) == 3:
                    r = int(numbers[0])
                    g = int(numbers[1])
                    b = int(numbers[2])

                    # Определяем цвет по значениям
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
                    elif r > 200 and g > 150 and b < 150:
                        colors.append('оранжевый')
                    elif r > 150 and g < 100 and b > 150:
                        colors.append('розовый')
                    elif r > 150 and g > 150 and b < 200:
                        colors.append('светло-серый')
                    elif abs(r - g) < 30 and abs(g - b) < 30:
                        brightness = (r + g + b) // 3
                        if brightness > 200:
                            colors.append('светлый')
                        elif brightness < 80:
                            colors.append('темный')
                        else:
                            colors.append('серый')
                    else:
                        colors.append('цветной')
                else:
                    colors.append('цветной')
            except Exception as e:
                print(f"Ошибка парсинга цвета {rgb}: {e}")
                colors.append('цветной')

        if not colors:
            colors = ['']

        # Убираем дубликаты цветов
        unique_colors = []
        for c in colors:
            if c not in unique_colors and c:
                unique_colors.append(c)

        return unique_colors[:2] if unique_colors else ['']

    def _get_title(self, category: str, product_type: str, color: str) -> str:
        color_prefix = f"{color} " if color and self.current_include_colors else ""

        titles = {
            'grill': [f"{color_prefix}{product_type.capitalize()}", f"{product_type.capitalize()} для шашлыка"],
            'clothing': [f"{color_prefix}{product_type.capitalize()}", f"{product_type.capitalize()} премиум-класса"],
            'general': [f"{color_prefix}{product_type.capitalize()}", f"Качественный {product_type}"]
        }

        return random.choice(titles.get(category, titles['general']))

    def _from_custom_prompt(self, template: str, product_type: str, color: str, objects: list) -> str:
        result = template
        result = result.replace('{category}', product_type)
        result = result.replace('{colors}', color)
        result = result.replace('{objects}', ', '.join(objects[:2]) if objects else product_type)
        return result
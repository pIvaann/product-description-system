"""
Сервис компьютерного зрения.
Отвечает за распознавание объектов, цветов и категорий на изображении.
"""
import torch
import numpy as np
from PIL import Image
from typing import List, Dict, Any
from sklearn.cluster import KMeans
from transformers import BlipProcessor, BlipForConditionalGeneration
from transformers import CLIPProcessor, CLIPModel
import re
from collections import Counter

class VisionService:
    def __init__(self):
        """Инициализация моделей"""
        print("🔄 Загрузка моделей компьютерного зрения...")

        # Загружаем BLIP для генерации описания изображения
        self.blip_processor = BlipProcessor.from_pretrained(
            "Salesforce/blip-image-captioning-base"
        )
        self.blip_model = BlipForConditionalGeneration.from_pretrained(
            "Salesforce/blip-image-captioning-base"
        )

        # Загружаем CLIP для классификации категорий
        self.clip_model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32")
        self.clip_processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")

        # Расширенный список категорий для классификации
        self.categories = [
            "sofa", "chair", "table", "bed",
            "grill", "barbecue", "stove",
            "shirt", "pants", "dress", "hat", "shoes", "sweater", "jacket",
            "phone", "laptop", "tv", "monitor",
            "book", "notebook",
            "ball", "racket", "sports equipment",
            "pan", "pot", "kitchen utensil",
            "car", "bicycle", "vehicle",
            "plant", "flower",
            "food", "meal"
        ]

        print("✅ Модели компьютерного зрения загружены!")

    async def extract_features(self, image_path: str) -> Dict[str, Any]:
        """Извлекает все признаки из изображения"""
        image = Image.open(image_path).convert('RGB')

        base_description = await self.generate_caption(image)
        clip_category = await self.detect_category(image)
        colors = self.extract_dominant_colors(image)
        clip_objects = await self.detect_objects(image)

        # Определяем категорию по BLIP описанию
        blip_category = self._get_category_from_blip(base_description)

        # Выбираем лучшую категорию (приоритет у BLIP)
        final_category = self._resolve_category(clip_category, blip_category, clip_objects, base_description)

        # Определяем объекты из BLIP описания
        blip_objects = self._get_objects_from_blip(base_description)

        # Объединяем объекты из CLIP и BLIP
        all_objects = list(set(clip_objects + blip_objects))

        return {
            "base_description": base_description,
            "category": final_category,
            "colors": colors,
            "objects": all_objects[:5]
        }

    def _get_category_from_blip(self, description: str) -> str:
        """Извлекает категорию из BLIP описания"""
        desc_lower = description.lower()

        # ОДЕЖДА
        if any(word in desc_lower for word in ['shirt', 'sweater', 'jacket', 'pants', 'dress', 'hat', 'coat', 't-shirt', 'hoodie', 'tshirt']):
            return 'clothing'

        # ЕДА (только если есть явные слова еды)
        if any(word in desc_lower for word in ['food', 'meal', 'plate', 'dish', 'еда', 'блюдо']):
            return 'food'

        # ЧЕЛОВЕК (не товар)
        if any(word in desc_lower for word in ['man', 'woman', 'person', 'people']):
            return 'person'

        # МАНГАЛ
        if any(word in desc_lower for word in ['grill', 'barbecue', 'bbq']):
            return 'grill'

        # МЕБЕЛЬ
        if any(word in desc_lower for word in ['sofa', 'chair', 'table', 'bed']):
            return 'furniture'

        # ЭЛЕКТРОНИКА
        if any(word in desc_lower for word in ['phone', 'laptop', 'tv', 'computer']):
            return 'electronics'

        return 'unknown'

    def _get_objects_from_blip(self, description: str) -> List[str]:
        """Извлекает объекты из BLIP описания"""
        desc_lower = description.lower()
        objects = []

        object_keywords = {
            'shirt': ['shirt', 't-shirt', 'tshirt'],
            'sweater': ['sweater', 'pullover', 'jumper'],
            'jacket': ['jacket', 'coat'],
            'pants': ['pants', 'trousers', 'jeans'],
            'dress': ['dress'],
            'hat': ['hat', 'cap'],
            'shoes': ['shoes', 'sneakers', 'boots'],
            'grill': ['grill', 'barbecue', 'bbq'],
            'table': ['table'],
            'chair': ['chair'],
            'sofa': ['sofa', 'couch'],
            'phone': ['phone', 'smartphone', 'iphone'],
            'laptop': ['laptop', 'notebook']
        }

        for obj, keywords in object_keywords.items():
            if any(keyword in desc_lower for keyword in keywords):
                objects.append(obj)

        return objects

    def _resolve_category(self, clip_category: str, blip_category: str, objects: list, description: str) -> str:
        """Разрешает конфликт категорий"""
        desc_lower = description.lower()

        # Если BLIP сказал, что это человек — игнорируем
        if blip_category == 'person':
            if any(word in desc_lower for word in ['wearing', 'wears', 'in a']):
                for obj in ['shirt', 'sweater', 'jacket', 'dress']:
                    if obj in desc_lower:
                        return 'clothing'
            return 'unknown'

        # Если BLIP сказал, что это одежда — доверяем
        if blip_category == 'clothing':
            return 'clothing'

        # Если BLIP сказал мангал
        if blip_category == 'grill':
            return 'grill'

        # Если BLIP сказал мебель
        if blip_category == 'furniture':
            return 'furniture'

        # Если BLIP сказал электроника
        if blip_category == 'electronics':
            return 'electronics'

        # Если CLIP сказал еда, но есть объекты одежды — исправляем
        if clip_category == 'food' and any(obj in ['shirt', 'sweater', 'jacket', 'pants', 'dress'] for obj in objects):
            print(f"[Исправление] Еда → Одежда (обнаружена одежда)")
            return 'clothing'

        # Если CLIP сказал еда, но в описании есть одежда
        if clip_category == 'food' and any(word in desc_lower for word in ['shirt', 'sweater', 'jacket', 'coat']):
            print(f"[Исправление] Еда → Одежда (BLIP указал одежду)")
            return 'clothing'

        # Если CLIP сказал посуда, но это явно одежда
        if clip_category in ['pan', 'pot', 'kitchen utensil'] and any(obj in ['shirt', 'sweater'] for obj in objects):
            print(f"[Исправление] Посуда → Одежда")
            return 'clothing'

        return clip_category

    async def generate_caption(self, image: Image.Image) -> str:
        """Генерирует описание изображения с помощью BLIP"""
        inputs = self.blip_processor(image, return_tensors="pt")

        with torch.no_grad():
            out = self.blip_model.generate(
                **inputs,
                max_length=60,
                num_beams=5,
                temperature=0.7,
                repetition_penalty=2.5,
                no_repeat_ngram_size=3,
                do_sample=True,
                top_k=50,
                top_p=0.9
            )

        caption = self.blip_processor.decode(out[0], skip_special_tokens=True)
        caption = self._clean_repetitions(caption)

        return caption

    def _clean_repetitions(self, text: str) -> str:
        """Очищает текст от повторяющихся слов"""
        words = text.split()
        if len(words) < 3:
            return text

        cleaned_words = []
        prev_word = None
        repeat_count = 0

        for word in words:
            if word == prev_word:
                repeat_count += 1
                if repeat_count > 1:
                    continue
            else:
                repeat_count = 0
            cleaned_words.append(word)
            prev_word = word

        cleaned = ' '.join(cleaned_words)

        if len(cleaned) < 10:
            unique_words = []
            seen = set()
            for word in words:
                if word not in seen:
                    unique_words.append(word)
                    seen.add(word)
            cleaned = ' '.join(unique_words[:8])

        return cleaned

    async def detect_category(self, image: Image.Image) -> str:
        """Определяет категорию товара с помощью CLIP"""
        inputs = self.clip_processor(
            text=self.categories,
            images=image,
            return_tensors="pt",
            padding=True
        )

        with torch.no_grad():
            outputs = self.clip_model(**inputs)
            logits_per_image = outputs.logits_per_image
            probs = logits_per_image.softmax(dim=1)

        top3_idx = probs[0].argsort(descending=True)[:3]
        top3_categories = [(self.categories[idx], probs[0][idx].item()) for idx in top3_idx]

        print(f"Топ категории CLIP: {top3_categories}")

        return top3_categories[0][0]

    async def detect_objects(self, image: Image.Image) -> List[str]:
        """Детектирует объекты на изображении"""
        object_list = [
            "shirt", "pants", "dress", "hat", "shoes", "sweater", "jacket",
            "laptop", "smartphone", "headphones", "watch", "tablet",
            "chair", "table", "lamp", "sofa", "bed", "desk",
            "book", "pen", "notebook",
            "ball", "racket", "gloves", "bat",
            "grill", "barbecue", "stove", "pan", "pot",
            "car", "bicycle", "motorcycle",
            "plant", "flower", "tree"
        ]

        inputs = self.clip_processor(
            text=object_list,
            images=image,
            return_tensors="pt",
            padding=True
        )

        with torch.no_grad():
            outputs = self.clip_model(**inputs)
            logits_per_image = outputs.logits_per_image
            probs = logits_per_image.softmax(dim=1)

        detected = []
        for i, prob in enumerate(probs[0]):
            if prob > 0.25:
                detected.append(object_list[i])

        print(f"Обнаруженные объекты CLIP: {detected[:5]}")

        return detected[:5]

    def _are_colors_similar(self, rgb1: tuple, rgb2: tuple, threshold: int = 30) -> bool:
        """Проверяет, похожи ли два RGB цвета"""
        r1, g1, b1 = rgb1
        r2, g2, b2 = rgb2
        distance = ((r1 - r2) ** 2 + (g1 - g2) ** 2 + (b1 - b2) ** 2) ** 0.5
        return distance < threshold

    def _deduplicate_colors(self, colors: List[np.ndarray], threshold: int = 30) -> List[np.ndarray]:
        """Удаляет похожие цвета"""
        if len(colors) <= 1:
            return colors

        unique_colors = []
        for color in colors:
            color_tuple = tuple(color)
            is_duplicate = False
            for existing in unique_colors:
                if self._are_colors_similar(color_tuple, tuple(existing), threshold):
                    is_duplicate = True
                    break
            if not is_duplicate:
                unique_colors.append(color)

        return unique_colors[:3]

    def extract_dominant_colors(self, image: Image.Image, n_colors: int = 4) -> List[str]:
        """Извлекает доминирующие цвета, пытаясь исключить фон"""

        # Увеличиваем размер для лучшего анализа
        image_small = image.resize((200, 200))
        img_array = np.array(image_small)

        # Получаем цвет углов (обычно это фон)
        h, w = img_array.shape[0], img_array.shape[1]
        corner_colors = [
            tuple(img_array[0, 0]),  # левый верхний
            tuple(img_array[0, w - 1]),  # правый верхний
            tuple(img_array[h - 1, 0]),  # левый нижний
            tuple(img_array[h - 1, w - 1]),  # правый нижний
        ]

        # Определяем доминирующий цвет фона (самый частый по углам)
        from collections import Counter
        corner_counter = Counter(corner_colors)
        bg_color = corner_counter.most_common(1)[0][0]

        # Преобразуем пиксели в список
        pixels = img_array.reshape(-1, 3)

        # Применяем K-means
        kmeans = KMeans(n_clusters=n_colors, random_state=42, n_init=10)
        kmeans.fit(pixels)

        colors = kmeans.cluster_centers_.astype(int)
        counts = np.bincount(kmeans.labels_)

        # Сортируем по частоте
        sorted_indices = np.argsort(counts)[::-1]
        sorted_colors = colors[sorted_indices]

        # Убираем цвет, похожий на фон
        unique_colors = []
        for color in sorted_colors:
            color_tuple = tuple(color)
            # Проверяем, не похож ли цвет на фон
            if not self._are_colors_similar(color_tuple, bg_color, threshold=50):
                unique_colors.append(color)
            else:
                print(f"  Исключен цвет фона: {color_tuple}")

        # Если после исключения фона не осталось цветов, берем первый цвет K-means
        if not unique_colors:
            unique_colors = [sorted_colors[0]]

        # Удаляем похожие цвета между собой
        deduplicated = self._deduplicate_colors(unique_colors, threshold=40)

        # Преобразуем в RGB строки
        rgb_colors = [f"rgb({c[0]},{c[1]},{c[2]})" for c in deduplicated[:2]]

        print(f"Извлеченные цвета (исключая фон): {rgb_colors}")

        return rgb_colors

    def _are_colors_similar(self, rgb1: tuple, rgb2: tuple, threshold: int = 40) -> bool:
        """Проверяет, похожи ли два RGB цвета"""
        r1, g1, b1 = rgb1
        r2, g2, b2 = rgb2
        distance = ((r1 - r2) ** 2 + (g1 - g2) ** 2 + (b1 - b2) ** 2) ** 0.5
        return distance < threshold
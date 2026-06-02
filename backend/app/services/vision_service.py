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

        self.blip_processor = BlipProcessor.from_pretrained(
            "Salesforce/blip-image-captioning-base"
        )
        self.blip_model = BlipForConditionalGeneration.from_pretrained(
            "Salesforce/blip-image-captioning-base"
        )

        self.clip_model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32")
        self.clip_processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")

        self.categories = [
            "sofa", "chair", "table", "bed", "grill", "barbecue", "stove",
            "shirt", "pants", "dress", "hat", "shoes", "sweater", "jacket",
            "phone", "laptop", "tv", "monitor", "book", "ball", "pan", "pot"
        ]

        print("✅ Модели компьютерного зрения загружены!")

    async def extract_features(self, image_path: str) -> Dict[str, Any]:
        """Извлекает все признаки из изображения"""
        image = Image.open(image_path).convert('RGB')

        base_description = await self.generate_caption(image)
        clip_category = await self.detect_category(image)
        colors = self.extract_dominant_colors(image)
        clip_objects = await self.detect_objects(image)

        blip_category = self._get_category_from_blip(base_description)
        final_category = self._resolve_category(clip_category, blip_category, clip_objects, base_description)
        blip_objects = self._get_objects_from_blip(base_description)
        all_objects = list(set(clip_objects + blip_objects))

        return {
            "base_description": base_description,
            "category": final_category,
            "colors": colors,
            "objects": all_objects[:5]
        }

    def _get_category_from_blip(self, description: str) -> str:
        desc_lower = description.lower()
        if any(word in desc_lower for word in ['shirt', 'sweater', 'jacket', 'pants', 'dress', 'hat', 'coat']):
            return 'clothing'
        if any(word in desc_lower for word in ['man', 'woman', 'person']):
            return 'person'
        if any(word in desc_lower for word in ['grill', 'barbecue']):
            return 'grill'
        if any(word in desc_lower for word in ['sofa', 'chair', 'table', 'bed']):
            return 'furniture'
        if any(word in desc_lower for word in ['phone', 'laptop', 'tv']):
            return 'electronics'
        return 'unknown'

    def _get_objects_from_blip(self, description: str) -> List[str]:
        desc_lower = description.lower()
        objects = []
        if 'shirt' in desc_lower or 'sweater' in desc_lower:
            objects.append('clothing')
        if 'grill' in desc_lower or 'barbecue' in desc_lower:
            objects.append('grill')
        if 'sofa' in desc_lower or 'chair' in desc_lower or 'table' in desc_lower:
            objects.append('furniture')
        return objects

    def _resolve_category(self, clip_category: str, blip_category: str, objects: list, description: str) -> str:
        if blip_category == 'person':
            if 'wearing' in description.lower():
                return 'clothing'
            return 'unknown'
        if blip_category == 'clothing':
            return 'clothing'
        if blip_category == 'grill':
            return 'grill'
        if blip_category == 'furniture':
            return 'furniture'
        if blip_category == 'electronics':
            return 'electronics'
        if clip_category == 'food' and ('shirt' in description.lower() or 'sweater' in description.lower()):
            return 'clothing'
        return clip_category

    async def generate_caption(self, image: Image.Image) -> str:
        inputs = self.blip_processor(image, return_tensors="pt")
        with torch.no_grad():
            out = self.blip_model.generate(
                **inputs, max_length=60, num_beams=5, temperature=0.7,
                repetition_penalty=2.5, no_repeat_ngram_size=3, do_sample=True, top_k=50, top_p=0.9
            )
        caption = self.blip_processor.decode(out[0], skip_special_tokens=True)
        caption = self._clean_repetitions(caption)
        return caption

    def _clean_repetitions(self, text: str) -> str:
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
        inputs = self.clip_processor(text=self.categories, images=image, return_tensors="pt", padding=True)
        with torch.no_grad():
            outputs = self.clip_model(**inputs)
            logits_per_image = outputs.logits_per_image
            probs = logits_per_image.softmax(dim=1)
        top3_idx = probs[0].argsort(descending=True)[:3]
        top3_categories = [(self.categories[idx], probs[0][idx].item()) for idx in top3_idx]
        print(f"Топ категории CLIP: {top3_categories}")
        return top3_categories[0][0]

    async def detect_objects(self, image: Image.Image) -> List[str]:
        object_list = [
            "shirt", "pants", "dress", "hat", "shoes", "sweater", "jacket",
            "laptop", "smartphone", "chair", "table", "sofa", "bed",
            "grill", "barbecue", "pan", "pot", "book", "ball"
        ]
        inputs = self.clip_processor(text=object_list, images=image, return_tensors="pt", padding=True)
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

    def _are_colors_similar(self, rgb1: tuple, rgb2: tuple, threshold: int = 50) -> bool:
        r1, g1, b1 = rgb1
        r2, g2, b2 = rgb2
        distance = ((r1 - r2) ** 2 + (g1 - g2) ** 2 + (b1 - b2) ** 2) ** 0.5
        return distance < threshold

    def _deduplicate_colors(self, colors: List[np.ndarray], threshold: int = 50) -> List[np.ndarray]:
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
        return unique_colors

    def extract_dominant_colors(self, image: Image.Image, n_colors: int = 3) -> List[str]:
        """Извлекает доминирующие цвета из центральной области"""
        image_small = image.resize((200, 200))
        img_array = np.array(image_small)
        h, w = img_array.shape[0], img_array.shape[1]

        # Берем центральную область 60%
        crop_h_start = int(h * 0.2)
        crop_h_end = int(h * 0.8)
        crop_w_start = int(w * 0.2)
        crop_w_end = int(w * 0.8)
        center_area = img_array[crop_h_start:crop_h_end, crop_w_start:crop_w_end]

        if center_area.size == 0:
            center_area = img_array

        pixels = center_area.reshape(-1, 3)

        # Фильтруем слишком темные и слишком светлые пиксели
        filtered_pixels = []
        for p in pixels:
            brightness = (int(p[0]) + int(p[1]) + int(p[2])) // 3
            if 40 <= brightness <= 235:
                filtered_pixels.append(p)

        if len(filtered_pixels) < 50:
            filtered_pixels = pixels

        filtered_pixels = np.array(filtered_pixels)

        if len(filtered_pixels) > 100:
            kmeans = KMeans(n_clusters=min(n_colors, len(filtered_pixels)//10), random_state=42, n_init=10)
            kmeans.fit(filtered_pixels)
            colors = kmeans.cluster_centers_.astype(int)
            counts = np.bincount(kmeans.labels_)
            sorted_indices = np.argsort(counts)[::-1]
            sorted_colors = colors[sorted_indices]
        else:
            avg_color = np.mean(filtered_pixels, axis=0).astype(int)
            sorted_colors = [avg_color]

        # Выбираем самые насыщенные цвета
        vibrant_colors = []
        for c in sorted_colors:
            r, g, b = int(c[0]), int(c[1]), int(c[2])
            saturation = abs(r - g) + abs(g - b) + abs(r - b)
            if saturation > 40 or len(vibrant_colors) == 0:
                vibrant_colors.append([r, g, b])
            if len(vibrant_colors) >= 2:
                break

        if not vibrant_colors:
            vibrant_colors = sorted_colors[:2]

        rgb_colors = [f"rgb({c[0]},{c[1]},{c[2]})" for c in vibrant_colors[:2]]
        print(f"Цвета товара: {rgb_colors}")
        return rgb_colors
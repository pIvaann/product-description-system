import time
import uuid
from typing import Dict, Any, List
from .vision_service import VisionService
from .description_service import DescriptionGenerator

# Глобальный словарь для хранения этапов обработки
task_stages = {}


class ProductDescriptionPipeline:
    def __init__(self):
        print("🚀 Инициализация системы генерации описаний...")
        self.vision_service = VisionService()
        self.description_generator = DescriptionGenerator()
        print("✨ Система готова к работе!")

    async def process_image(
            self,
            image_path: str,
            style: str = "marketing",
            custom_prompt: str = None,
            settings: dict = None,
            generation_id: str = None
    ) -> Dict[str, Any]:
        task_id = str(uuid.uuid4())
        start_time = time.time()

        task_stages[task_id] = {"stage": "loading", "progress": 10, "message": "Загрузка изображения..."}

        try:
            task_stages[task_id] = {"stage": "analyzing", "progress": 20, "message": "Анализ изображения..."}
            features = await self.vision_service.extract_features(image_path)

            task_stages[task_id] = {"stage": "extracting", "progress": 40, "message": "Извлечение признаков..."}
            base_desc = features.get('base_description', '')
            if len(base_desc.split()) > 20:
                base_desc = ' '.join(base_desc.split()[:10])
                features['base_description'] = base_desc

            task_stages[task_id] = {"stage": "generating", "progress": 60, "message": "Генерация описания..."}
            result = await self.description_generator.generate_description(
                features,
                template_style=style,
                custom_prompt=custom_prompt,
                settings=settings,
                generation_id=generation_id
            )

            task_stages[task_id] = {"stage": "translating", "progress": 80, "message": "Перевод на русский..."}

            processing_time = time.time() - start_time
            result.update({
                "task_id": task_id,
                "processing_time": processing_time,
                "style": style,
                "status": "completed",
                "message": "✅ Описание успешно сгенерировано!"
            })

            if task_id in task_stages:
                del task_stages[task_id]

            return result

        except Exception as e:
            if task_id in task_stages:
                del task_stages[task_id]
            return {
                "task_id": task_id,
                "error": str(e),
                "status": "failed",
                "processing_time": time.time() - start_time
            }

    async def process_multiple_images(
            self,
            image_paths: list,
            style: str = "marketing",
            settings: dict = None,
            generation_id: str = None
    ) -> Dict[str, Any]:
        task_id = str(uuid.uuid4())
        start_time = time.time()

        task_stages[task_id] = {"stage": "loading", "progress": 10,
                                "message": f"Загрузка {len(image_paths)} изображений..."}

        try:
            all_features = []
            for i, path in enumerate(image_paths):
                task_stages[task_id] = {"stage": "analyzing", "progress": 20 + int(i * 30 / len(image_paths)),
                                        "message": f"Анализ изображения {i + 1} из {len(image_paths)}..."}
                features = await self.vision_service.extract_features(path)
                all_features.append(features)

            task_stages[task_id] = {"stage": "extracting", "progress": 50, "message": "Объединение признаков..."}
            combined_features = self._merge_features(all_features)

            task_stages[task_id] = {"stage": "generating", "progress": 65, "message": "Генерация описания..."}
            result = await self.description_generator.generate_description(
                combined_features,
                template_style=style,
                settings=settings,
                generation_id=generation_id
            )

            task_stages[task_id] = {"stage": "translating", "progress": 85, "message": "Перевод на русский..."}

            processing_time = time.time() - start_time
            result.update({
                "task_id": task_id,
                "processing_time": processing_time,
                "style": style,
                "status": "completed",
                "images_count": len(image_paths),
                "message": "✅ Описание успешно сгенерировано!"
            })

            if task_id in task_stages:
                del task_stages[task_id]

            return result
        except Exception as e:
            if task_id in task_stages:
                del task_stages[task_id]
            return {"task_id": task_id, "error": str(e), "status": "failed"}

    def _merge_features(self, features_list: list) -> Dict[str, Any]:
        if not features_list:
            return {}

        merged = features_list[0].copy()

        all_objects = set()
        for f in features_list:
            all_objects.update(f.get('objects', []))
        merged['objects'] = list(all_objects)

        all_colors = []
        for f in features_list:
            all_colors.extend(f.get('colors', []))
        merged['colors'] = all_colors[:5]

        descriptions = [f.get('base_description', '') for f in features_list if f.get('base_description')]
        merged['base_description'] = ' '.join(descriptions[:3])

        return merged
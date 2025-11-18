"""
图片自动分类模块
基于文件夹结构和文件名自动识别分类和标签
"""

import re
from pathlib import Path
from typing import Dict, List, Set, Optional


class ImageClassifier:
    """图片分类器类"""

    # 分类关键词映射（文件夹名 -> 分类名）
    CATEGORY_KEYWORDS = {
        'exterior': '外观设计',
        'outside': '外观设计',
        'outer': '外观设计',
        'interior': '内饰设计',
        'inside': '内饰设计',
        'cabin': '内饰设计',
        'details': '细节设计',
        'detail': '细节设计',
        'close-up': '细节设计',
        'closeup': '细节设计',
        'concepts': '概念设计',
        'concept': '概念设计',
        'sketch': '概念设计',
        'rendering': '概念设计',
    }

    # 子分类关键词（更具体的分类）
    SUBCATEGORY_KEYWORDS = {
        # 外观子分类
        'front': '前脸',
        'frontal': '前脸',
        'rear': '尾部',
        'back': '尾部',
        'side': '侧面',
        'profile': '侧面',
        'top': '顶部',
        'bottom': '底部',

        # 内饰子分类
        'dashboard': '仪表台',
        'console': '中控台',
        'seats': '座椅',
        'seat': '座椅',
        'steering': '方向盘',
        'wheel': '方向盘',

        # 细节子分类
        'lights': '灯具',
        'light': '灯具',
        'headlight': '前灯',
        'taillight': '尾灯',
        'wheels': '轮圈',
        'rim': '轮圈',
        'grille': '格栅',
        'grilles': '格栅',
        'badge': '标识',
        'logo': '标识',
    }

    # 汽车品牌识别
    CAR_BRANDS = {
        'porsche', 'bmw', 'mercedes', 'benz', 'audi', 'volkswagen', 'vw',
        'toyota', 'honda', 'nissan', 'mazda', 'subaru', 'lexus',
        'ford', 'chevrolet', 'dodge', 'jeep', 'tesla',
        'ferrari', 'lamborghini', 'maserati', 'bugatti',
        'bentley', 'rolls-royce', 'aston-martin', 'jaguar',
        'volvo', 'saab', 'peugeot', 'renault', 'citroen',
        'hyundai', 'kia', 'genesis',
    }

    # 视角关键词
    VIEW_KEYWORDS = {
        'front', 'rear', 'side', 'top', 'bottom',
        'angle', '3/4', 'perspective', 'overhead',
    }

    # 风格关键词
    STYLE_KEYWORDS = {
        'luxury', 'sport', 'sporty', 'racing', 'elegant',
        'modern', 'classic', 'vintage', 'futuristic',
        'aggressive', 'sleek', 'minimalist',
    }

    # 动力类型
    POWERTRAIN_KEYWORDS = {
        'ev', 'electric', 'hybrid', 'phev', 'ice',
        'diesel', 'gasoline', 'petrol', 'hydrogen',
    }

    def __init__(self, base_dir: Optional[str] = None):
        """
        初始化分类器

        Args:
            base_dir: 基础目录路径（用于计算相对路径）
        """
        self.base_dir = Path(base_dir) if base_dir else None

    def classify_image(self, image_info: Dict) -> Dict:
        """
        对单张图片进行分类

        Args:
            image_info: 图片信息字典（来自 scanner）

        Returns:
            包含分类和标签信息的字典
        """
        path = Path(image_info['path'])
        filename = image_info['stem'].lower()  # 不带扩展名的文件名
        relative_path = image_info.get('relative_path', '')

        # 提取分类
        category = self._extract_category(path, relative_path)
        subcategory = self._extract_subcategory(path, filename, relative_path)

        # 提取标签
        tags = self._extract_tags(filename, relative_path)

        # 提取品牌和车型
        brand = self._extract_brand(filename)
        model = self._extract_model(filename, brand)

        # 提取视角
        view = self._extract_view(filename)

        # 提取风格
        style = self._extract_style(filename)

        # 提取动力类型
        powertrain = self._extract_powertrain(filename)

        return {
            'category': category,
            'subcategory': subcategory,
            'tags': list(tags),
            'brand': brand,
            'model': model,
            'view': view,
            'style': style,
            'powertrain': powertrain,
        }

    def _extract_category(self, path: Path, relative_path: str) -> str:
        """从路径中提取主分类"""
        # 检查路径中的每个部分
        path_parts = Path(relative_path).parts if relative_path else path.parts

        for part in path_parts:
            part_lower = part.lower()
            if part_lower in self.CATEGORY_KEYWORDS:
                return self.CATEGORY_KEYWORDS[part_lower]

        # 默认分类
        return '未分类'

    def _extract_subcategory(self, path: Path, filename: str, relative_path: str) -> Optional[str]:
        """提取子分类"""
        # 先检查路径
        path_parts = Path(relative_path).parts if relative_path else path.parts

        for part in path_parts:
            part_lower = part.lower()
            if part_lower in self.SUBCATEGORY_KEYWORDS:
                return self.SUBCATEGORY_KEYWORDS[part_lower]

        # 再检查文件名
        for keyword, subcategory in self.SUBCATEGORY_KEYWORDS.items():
            if keyword in filename:
                return subcategory

        return None

    def _extract_tags(self, filename: str, relative_path: str) -> Set[str]:
        """提取标签"""
        tags = set()

        # 从文件名中分割词语（用下划线、横线、空格分割）
        words = re.split(r'[_\-\s.]+', filename.lower())

        # 检查分类关键词
        for word in words:
            if word in self.CATEGORY_KEYWORDS:
                tags.add(self.CATEGORY_KEYWORDS[word])
            if word in self.SUBCATEGORY_KEYWORDS:
                tags.add(self.SUBCATEGORY_KEYWORDS[word])

        # 检查路径中的标签
        path_parts = Path(relative_path).parts if relative_path else []
        for part in path_parts:
            part_lower = part.lower()
            if part_lower in self.CATEGORY_KEYWORDS:
                tags.add(self.CATEGORY_KEYWORDS[part_lower])
            if part_lower in self.SUBCATEGORY_KEYWORDS:
                tags.add(self.SUBCATEGORY_KEYWORDS[part_lower])

        return tags

    def _extract_brand(self, filename: str) -> Optional[str]:
        """提取汽车品牌"""
        filename_lower = filename.lower()
        words = re.split(r'[_\-\s.]+', filename_lower)

        for word in words:
            if word in self.CAR_BRANDS:
                # 首字母大写
                return word.title()

        return None

    def _extract_model(self, filename: str, brand: Optional[str]) -> Optional[str]:
        """提取车型名称"""
        if not brand:
            return None

        # 简单的车型提取逻辑：查找品牌后的词语
        words = re.split(r'[_\-\s.]+', filename.lower())

        try:
            brand_index = None
            for i, word in enumerate(words):
                if word == brand.lower():
                    brand_index = i
                    break

            if brand_index is not None and brand_index + 1 < len(words):
                # 返回品牌后的下一个词（可能是车型）
                model_candidate = words[brand_index + 1]
                # 过滤掉视角、分类等关键词
                if (model_candidate not in self.VIEW_KEYWORDS and
                    model_candidate not in self.CATEGORY_KEYWORDS and
                    model_candidate not in self.SUBCATEGORY_KEYWORDS):
                    return model_candidate.upper()
        except:
            pass

        return None

    def _extract_view(self, filename: str) -> Optional[str]:
        """提取视角"""
        words = re.split(r'[_\-\s.]+', filename.lower())

        view_mapping = {
            'front': '前视角',
            'frontal': '前视角',
            'rear': '后视角',
            'back': '后视角',
            'side': '侧视角',
            'profile': '侧视角',
            'top': '俯视角',
            'overhead': '俯视角',
            '3/4': '3/4视角',
            'angle': '斜视角',
        }

        for word in words:
            if word in view_mapping:
                return view_mapping[word]

        return None

    def _extract_style(self, filename: str) -> Optional[str]:
        """提取风格"""
        words = re.split(r'[_\-\s.]+', filename.lower())

        style_mapping = {
            'luxury': '豪华',
            'sport': '运动',
            'sporty': '运动',
            'racing': '赛车',
            'elegant': '优雅',
            'modern': '现代',
            'classic': '经典',
            'vintage': '复古',
            'futuristic': '未来',
            'aggressive': '激进',
            'sleek': '流线',
        }

        for word in words:
            if word in style_mapping:
                return style_mapping[word]

        return None

    def _extract_powertrain(self, filename: str) -> Optional[str]:
        """提取动力类型"""
        words = re.split(r'[_\-\s.]+', filename.lower())

        powertrain_mapping = {
            'ev': '纯电动',
            'electric': '纯电动',
            'hybrid': '混合动力',
            'phev': '插电混动',
            'ice': '燃油',
            'gasoline': '汽油',
            'petrol': '汽油',
            'diesel': '柴油',
            'hydrogen': '氢能源',
        }

        for word in words:
            if word in powertrain_mapping:
                return powertrain_mapping[word]

        return None

    def classify_batch(self, images: List[Dict]) -> List[Dict]:
        """
        批量分类图片

        Args:
            images: 图片信息列表

        Returns:
            添加了分类信息的图片列表
        """
        classified_images = []

        for img_info in images:
            classification = self.classify_image(img_info)
            # 合并原始信息和分类信息
            classified_info = {**img_info, **classification}
            classified_images.append(classified_info)

        return classified_images

    def get_category_statistics(self, images: List[Dict]) -> Dict:
        """
        获取分类统计信息

        Args:
            images: 已分类的图片列表

        Returns:
            统计信息字典
        """
        categories = {}
        subcategories = {}
        brands = {}
        tags_count = {}

        for img in images:
            # 统计主分类
            category = img.get('category', '未分类')
            categories[category] = categories.get(category, 0) + 1

            # 统计子分类
            subcategory = img.get('subcategory')
            if subcategory:
                subcategories[subcategory] = subcategories.get(subcategory, 0) + 1

            # 统计品牌
            brand = img.get('brand')
            if brand:
                brands[brand] = brands.get(brand, 0) + 1

            # 统计标签
            for tag in img.get('tags', []):
                tags_count[tag] = tags_count.get(tag, 0) + 1

        return {
            'categories': categories,
            'subcategories': subcategories,
            'brands': brands,
            'tags': tags_count,
        }


if __name__ == '__main__':
    # 测试代码
    classifier = ImageClassifier()

    # 测试文件名
    test_filenames = [
        'porsche_911_front_view.jpg',
        'bmw_i8_side_profile.jpg',
        'interior_luxury_dashboard.jpg',
        'headlight_led_detail.jpg',
        'concept_ev_rendering.jpg',
        'mercedes_s_class_rear.jpg',
    ]

    print("分类测试:")
    print("="*60)

    for filename in test_filenames:
        img_info = {
            'path': f'/test/{filename}',
            'stem': Path(filename).stem,
            'relative_path': filename,
        }

        result = classifier.classify_image(img_info)
        print(f"\n文件: {filename}")
        print(f"  分类: {result['category']}")
        print(f"  子分类: {result['subcategory']}")
        print(f"  品牌: {result['brand']}")
        print(f"  车型: {result['model']}")
        print(f"  视角: {result['view']}")
        print(f"  风格: {result['style']}")
        print(f"  动力: {result['powertrain']}")
        print(f"  标签: {', '.join(result['tags']) if result['tags'] else '无'}")

"""
元数据管理模块
处理图片元数据的提取、存储和管理
"""

import json
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime


class MetadataManager:
    """元数据管理器类"""

    def __init__(self, metadata_file: Optional[str] = None):
        """
        初始化元数据管理器

        Args:
            metadata_file: 元数据文件路径
        """
        self.metadata_file = Path(metadata_file) if metadata_file else None
        self.metadata: Dict[str, Dict] = {}

        # 如果文件存在，加载数据
        if self.metadata_file and self.metadata_file.exists():
            self.load()

    def load(self, metadata_file: Optional[str] = None) -> Dict:
        """
        从文件加载元数据

        Args:
            metadata_file: 元数据文件路径

        Returns:
            元数据字典
        """
        if metadata_file:
            self.metadata_file = Path(metadata_file)

        if not self.metadata_file or not self.metadata_file.exists():
            return {}

        try:
            with open(self.metadata_file, 'r', encoding='utf-8') as f:
                self.metadata = json.load(f)
            print(f"✅ 元数据加载成功: {len(self.metadata)} 个条目")
            return self.metadata

        except Exception as e:
            print(f"❌ 元数据加载失败: {e}")
            return {}

    def save(self, metadata_file: Optional[str] = None):
        """
        保存元数据到文件

        Args:
            metadata_file: 元数据文件路径
        """
        if metadata_file:
            self.metadata_file = Path(metadata_file)

        if not self.metadata_file:
            raise ValueError("未指定元数据文件路径")

        try:
            # 确保目录存在
            self.metadata_file.parent.mkdir(parents=True, exist_ok=True)

            with open(self.metadata_file, 'w', encoding='utf-8') as f:
                json.dump(
                    self.metadata,
                    f,
                    ensure_ascii=False,
                    indent=2,
                    sort_keys=False
                )

            print(f"✅ 元数据保存成功: {len(self.metadata)} 个条目")

        except Exception as e:
            print(f"❌ 元数据保存失败: {e}")

    def add_image(self, image_info: Dict):
        """
        添加图片元数据

        Args:
            image_info: 图片信息字典
        """
        # 使用相对路径或文件名作为键
        key = image_info.get('relative_path') or image_info.get('filename')

        if not key:
            print(f"⚠️  图片信息缺少键值")
            return

        # 添加时间戳
        image_info['added_at'] = datetime.now().isoformat()

        self.metadata[key] = image_info

    def add_batch(self, images: List[Dict]):
        """
        批量添加图片元数据

        Args:
            images: 图片信息列表
        """
        for img in images:
            self.add_image(img)

        print(f"✅ 批量添加元数据: {len(images)} 个条目")

    def get_image(self, key: str) -> Optional[Dict]:
        """
        获取图片元数据

        Args:
            key: 图片键（相对路径或文件名）

        Returns:
            图片元数据
        """
        return self.metadata.get(key)

    def update_image(self, key: str, updates: Dict):
        """
        更新图片元数据

        Args:
            key: 图片键
            updates: 更新的字段
        """
        if key in self.metadata:
            self.metadata[key].update(updates)
            self.metadata[key]['updated_at'] = datetime.now().isoformat()
        else:
            print(f"⚠️  未找到图片: {key}")

    def delete_image(self, key: str):
        """
        删除图片元数据

        Args:
            key: 图片键
        """
        if key in self.metadata:
            del self.metadata[key]
        else:
            print(f"⚠️  未找到图片: {key}")

    def get_all(self) -> Dict:
        """获取所有元数据"""
        return self.metadata.copy()

    def get_all_list(self) -> List[Dict]:
        """获取所有元数据（列表形式）"""
        return list(self.metadata.values())

    def filter_by_category(self, category: str) -> List[Dict]:
        """
        按分类筛选

        Args:
            category: 分类名称

        Returns:
            符合条件的图片列表
        """
        return [
            img for img in self.metadata.values()
            if img.get('category') == category
        ]

    def filter_by_tag(self, tag: str) -> List[Dict]:
        """
        按标签筛选

        Args:
            tag: 标签名称

        Returns:
            符合条件的图片列表
        """
        return [
            img for img in self.metadata.values()
            if tag in img.get('tags', [])
        ]

    def filter_by_brand(self, brand: str) -> List[Dict]:
        """
        按品牌筛选

        Args:
            brand: 品牌名称

        Returns:
            符合条件的图片列表
        """
        return [
            img for img in self.metadata.values()
            if img.get('brand', '').lower() == brand.lower()
        ]

    def search(self, query: str) -> List[Dict]:
        """
        搜索图片

        Args:
            query: 搜索关键词

        Returns:
            匹配的图片列表
        """
        query_lower = query.lower()
        results = []

        for img in self.metadata.values():
            # 搜索文件名
            if query_lower in img.get('filename', '').lower():
                results.append(img)
                continue

            # 搜索分类
            if query_lower in img.get('category', '').lower():
                results.append(img)
                continue

            # 搜索子分类
            if query_lower in str(img.get('subcategory', '')).lower():
                results.append(img)
                continue

            # 搜索品牌
            if query_lower in str(img.get('brand', '')).lower():
                results.append(img)
                continue

            # 搜索标签
            tags = img.get('tags', [])
            if any(query_lower in tag.lower() for tag in tags):
                results.append(img)
                continue

        return results

    def get_categories(self) -> Dict[str, int]:
        """
        获取所有分类及其数量

        Returns:
            分类字典 {分类名: 数量}
        """
        categories = {}

        for img in self.metadata.values():
            category = img.get('category', '未分类')
            categories[category] = categories.get(category, 0) + 1

        return categories

    def get_tags(self) -> Dict[str, int]:
        """
        获取所有标签及其数量

        Returns:
            标签字典 {标签名: 数量}
        """
        tags = {}

        for img in self.metadata.values():
            for tag in img.get('tags', []):
                tags[tag] = tags.get(tag, 0) + 1

        return tags

    def get_brands(self) -> Dict[str, int]:
        """
        获取所有品牌及其数量

        Returns:
            品牌字典 {品牌名: 数量}
        """
        brands = {}

        for img in self.metadata.values():
            brand = img.get('brand')
            if brand:
                brands[brand] = brands.get(brand, 0) + 1

        return brands

    def get_statistics(self) -> Dict:
        """
        获取统计信息

        Returns:
            统计信息字典
        """
        return {
            'total_images': len(self.metadata),
            'categories': self.get_categories(),
            'tags': self.get_tags(),
            'brands': self.get_brands(),
        }

    def clear(self):
        """清空所有元数据"""
        self.metadata = {}
        print("✅ 元数据已清空")

    def __len__(self) -> int:
        return len(self.metadata)

    def __repr__(self) -> str:
        return f"MetadataManager(file={self.metadata_file}, items={len(self.metadata)})"


if __name__ == '__main__':
    # 测试代码
    print("元数据管理器测试")
    print("="*60)

    # 创建管理器
    manager = MetadataManager()

    # 添加测试数据
    test_images = [
        {
            'filename': 'porsche_911_front.jpg',
            'relative_path': 'exterior/porsche_911_front.jpg',
            'category': '外观设计',
            'subcategory': '前脸',
            'brand': 'Porsche',
            'model': '911',
            'tags': ['外观', '前脸', 'Porsche'],
        },
        {
            'filename': 'bmw_i8_side.jpg',
            'relative_path': 'exterior/bmw_i8_side.jpg',
            'category': '外观设计',
            'subcategory': '侧面',
            'brand': 'BMW',
            'model': 'i8',
            'tags': ['外观', '侧面', 'BMW'],
        },
    ]

    manager.add_batch(test_images)

    print(f"\n总数: {len(manager)}")
    print(f"分类: {manager.get_categories()}")
    print(f"品牌: {manager.get_brands()}")

    # 搜索测试
    results = manager.search('porsche')
    print(f"\n搜索 'porsche': {len(results)} 个结果")

    # 保存测试
    test_metadata_path = '../data/test_metadata.json'
    manager.save(test_metadata_path)

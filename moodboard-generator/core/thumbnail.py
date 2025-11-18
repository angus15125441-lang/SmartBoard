"""
缩略图生成模块
支持多尺寸、自动优化、缓存机制
"""

from pathlib import Path
from typing import Dict, List, Optional, Tuple
from PIL import Image
import hashlib
import json
import os


class ThumbnailGenerator:
    """缩略图生成器类"""

    # 默认尺寸配置
    DEFAULT_SIZES = {
        'small': 200,
        'medium': 600,
        'large': 1200,
    }

    # 默认质量设置
    DEFAULT_QUALITY = 85

    def __init__(self,
                 output_dir: str,
                 sizes: Optional[Dict[str, int]] = None,
                 quality: int = DEFAULT_QUALITY,
                 use_cache: bool = True):
        """
        初始化缩略图生成器

        Args:
            output_dir: 输出目录
            sizes: 尺寸配置字典 {'small': 200, 'medium': 600, ...}
            quality: JPEG 质量 (1-100)
            use_cache: 是否使用缓存
        """
        self.output_dir = Path(output_dir)
        self.sizes = sizes or self.DEFAULT_SIZES
        self.quality = quality
        self.use_cache = use_cache

        # 创建输出目录
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # 为每个尺寸创建子目录
        for size_name in self.sizes.keys():
            (self.output_dir / size_name).mkdir(parents=True, exist_ok=True)

        # 缓存文件路径
        self.cache_file = self.output_dir / '.thumbnail_cache.json'
        self.cache = self._load_cache()

    def _load_cache(self) -> Dict:
        """加载缓存数据"""
        if not self.use_cache or not self.cache_file.exists():
            return {}

        try:
            with open(self.cache_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"⚠️  缓存加载失败: {e}")
            return {}

    def _save_cache(self):
        """保存缓存数据"""
        if not self.use_cache:
            return

        try:
            with open(self.cache_file, 'w', encoding='utf-8') as f:
                json.dump(self.cache, f, indent=2)
        except Exception as e:
            print(f"⚠️  缓存保存失败: {e}")

    def _get_file_hash(self, file_path: Path) -> str:
        """计算文件哈希值（用于缓存验证）"""
        stat = file_path.stat()
        # 使用文件路径、大小、修改时间生成哈希
        hash_string = f"{file_path}_{stat.st_size}_{stat.st_mtime}"
        return hashlib.md5(hash_string.encode()).hexdigest()

    def _is_cached(self, file_path: Path) -> bool:
        """检查文件是否已缓存且未修改"""
        if not self.use_cache:
            return False

        file_hash = self._get_file_hash(file_path)
        cached_hash = self.cache.get(str(file_path))

        return cached_hash == file_hash

    def _resize_keep_ratio(self, img: Image.Image, max_size: int) -> Image.Image:
        """
        等比例缩放图片

        Args:
            img: PIL Image 对象
            max_size: 最大尺寸（长边）

        Returns:
            缩放后的图片
        """
        # 如果图片已经小于目标尺寸，直接返回
        if max(img.size) <= max_size:
            return img.copy()

        # 计算缩放比例
        ratio = max_size / max(img.size)
        new_size = tuple(int(dim * ratio) for dim in img.size)

        # 使用高质量的 LANCZOS 重采样
        return img.resize(new_size, Image.Resampling.LANCZOS)

    def generate(self, image_path: str, force: bool = False) -> Dict[str, str]:
        """
        为单张图片生成所有尺寸的缩略图

        Args:
            image_path: 原始图片路径
            force: 强制重新生成（忽略缓存）

        Returns:
            缩略图路径字典 {'small': 'path/to/small.jpg', ...}
        """
        img_path = Path(image_path)

        # 检查缓存
        if not force and self._is_cached(img_path):
            # 返回已存在的缩略图路径
            thumbnails = {}
            for size_name in self.sizes.keys():
                thumb_path = self.output_dir / size_name / img_path.name
                if thumb_path.exists():
                    thumbnails[size_name] = str(thumb_path)

            if len(thumbnails) == len(self.sizes):
                return thumbnails

        # 打开原图
        try:
            with Image.open(img_path) as img:
                # 转换为 RGB 模式（处理 RGBA、灰度等）
                if img.mode in ('RGBA', 'LA', 'P'):
                    # 创建白色背景
                    background = Image.new('RGB', img.size, (255, 255, 255))
                    if img.mode == 'P':
                        img = img.convert('RGBA')
                    background.paste(img, mask=img.split()[-1] if img.mode in ('RGBA', 'LA') else None)
                    img = background
                elif img.mode != 'RGB':
                    img = img.convert('RGB')

                thumbnails = {}

                # 生成各个尺寸的缩略图
                for size_name, max_size in self.sizes.items():
                    thumb = self._resize_keep_ratio(img, max_size)

                    # 保存缩略图
                    thumb_path = self.output_dir / size_name / img_path.name

                    # 如果是 PNG，转为 JPG
                    if thumb_path.suffix.lower() == '.png':
                        thumb_path = thumb_path.with_suffix('.jpg')

                    thumb.save(
                        thumb_path,
                        'JPEG',
                        quality=self.quality,
                        optimize=True,
                        progressive=True  # 渐进式 JPEG
                    )

                    thumbnails[size_name] = str(thumb_path)

                # 更新缓存
                if self.use_cache:
                    self.cache[str(img_path)] = self._get_file_hash(img_path)

                return thumbnails

        except Exception as e:
            print(f"❌ 无法生成缩略图: {img_path.name} ({e})")
            return {}

    def generate_batch(self,
                      image_paths: List[str],
                      force: bool = False,
                      show_progress: bool = True) -> Dict[str, Dict[str, str]]:
        """
        批量生成缩略图

        Args:
            image_paths: 图片路径列表
            force: 强制重新生成
            show_progress: 显示进度

        Returns:
            字典 {原始路径: {尺寸: 缩略图路径}}
        """
        results = {}
        total = len(image_paths)

        print(f"\n📐 开始生成缩略图...")
        print(f"   总数: {total}")
        print(f"   尺寸: {', '.join(f'{k}={v}px' for k, v in self.sizes.items())}")
        print(f"   质量: {self.quality}")

        for i, img_path in enumerate(image_paths, 1):
            if show_progress and i % 10 == 0:
                print(f"   进度: {i}/{total} ({i*100//total}%)")

            thumbnails = self.generate(img_path, force=force)
            if thumbnails:
                results[img_path] = thumbnails

        # 保存缓存
        self._save_cache()

        print(f"✅ 缩略图生成完成: {len(results)}/{total}")
        return results

    def get_thumbnail_path(self,
                          original_path: str,
                          size: str = 'medium') -> Optional[str]:
        """
        获取缩略图路径

        Args:
            original_path: 原始图片路径
            size: 尺寸名称

        Returns:
            缩略图路径
        """
        if size not in self.sizes:
            return None

        img_path = Path(original_path)
        thumb_path = self.output_dir / size / img_path.name

        # 处理 PNG -> JPG 转换
        if thumb_path.suffix.lower() == '.png':
            thumb_path = thumb_path.with_suffix('.jpg')

        return str(thumb_path) if thumb_path.exists() else None

    def get_statistics(self) -> Dict:
        """获取统计信息"""
        stats = {
            'sizes': self.sizes,
            'quality': self.quality,
            'cache_enabled': self.use_cache,
            'cached_files': len(self.cache),
        }

        # 统计每个尺寸的文件数和总大小
        for size_name in self.sizes.keys():
            size_dir = self.output_dir / size_name
            if size_dir.exists():
                files = list(size_dir.glob('*.*'))
                total_size = sum(f.stat().st_size for f in files)

                stats[f'{size_name}_count'] = len(files)
                stats[f'{size_name}_size_mb'] = round(total_size / (1024 * 1024), 2)

        return stats

    def clear_cache(self):
        """清除缓存"""
        self.cache = {}
        if self.cache_file.exists():
            self.cache_file.unlink()
        print("✅ 缓存已清除")

    def clear_thumbnails(self, size: Optional[str] = None):
        """
        清除缩略图

        Args:
            size: 指定尺寸，None 表示清除所有
        """
        if size:
            size_dir = self.output_dir / size
            if size_dir.exists():
                for file in size_dir.glob('*.*'):
                    file.unlink()
                print(f"✅ 已清除 {size} 尺寸的缩略图")
        else:
            for size_name in self.sizes.keys():
                self.clear_thumbnails(size_name)
            self.clear_cache()


if __name__ == '__main__':
    # 测试代码
    import sys

    if len(sys.argv) > 2:
        input_dir = sys.argv[1]
        output_dir = sys.argv[2]
    else:
        input_dir = '../examples/sample_images'
        output_dir = '../examples/thumbnails'

    print("缩略图生成器测试")
    print("="*60)

    # 扫描图片
    from scanner import ImageScanner

    scanner = ImageScanner(input_dir)
    images = scanner.scan(recursive=True)

    if images:
        # 生成缩略图
        generator = ThumbnailGenerator(output_dir)
        image_paths = [img['path'] for img in images]
        results = generator.generate_batch(image_paths)

        # 显示统计
        print("\n统计信息:")
        stats = generator.get_statistics()
        for key, value in stats.items():
            print(f"  {key}: {value}")
    else:
        print("未找到图片文件")

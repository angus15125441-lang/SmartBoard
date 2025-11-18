"""
图片扫描器模块
自动扫描指定目录中的图片文件，支持多种格式和递归扫描
"""

from pathlib import Path
from typing import List, Dict, Optional, Set
from PIL import Image
import os


class ImageScanner:
    """图片扫描器类"""

    # 支持的图片格式
    SUPPORTED_FORMATS = {
        'jpg', 'jpeg', 'png', 'webp', 'gif', 'bmp', 'tiff', 'tif'
    }

    # 排除的文件模式
    EXCLUDE_PATTERNS = {
        '._*',  # macOS 隐藏文件
        'Thumbs.db',  # Windows 缩略图缓存
        '.DS_Store',  # macOS 文件夹设置
        '*.tmp',  # 临时文件
    }

    def __init__(self, input_dir: str, formats: Optional[List[str]] = None):
        """
        初始化扫描器

        Args:
            input_dir: 输入目录路径
            formats: 支持的图片格式列表，默认为所有支持的格式
        """
        self.input_dir = Path(input_dir)
        self.formats = set(formats) if formats else self.SUPPORTED_FORMATS
        self.images: List[Dict] = []

        # 确保输入目录存在
        if not self.input_dir.exists():
            raise ValueError(f"输入目录不存在: {input_dir}")
        if not self.input_dir.is_dir():
            raise ValueError(f"输入路径不是目录: {input_dir}")

    def scan(self, recursive: bool = True) -> List[Dict]:
        """
        扫描目录中的图片

        Args:
            recursive: 是否递归扫描子目录

        Returns:
            图片信息列表
        """
        self.images = []
        pattern = '**/*' if recursive else '*'

        print(f"📁 扫描目录: {self.input_dir}")
        print(f"🔍 递归模式: {'是' if recursive else '否'}")
        print(f"📋 支持格式: {', '.join(sorted(self.formats))}")

        # 扫描所有支持格式的文件
        for format_ext in self.formats:
            for img_path in self.input_dir.glob(f"{pattern}.{format_ext}"):
                # 跳过排除的文件
                if self._should_exclude(img_path):
                    continue

                # 验证并提取图片信息
                if self._is_valid_image(img_path):
                    img_info = self._extract_info(img_path)
                    if img_info:
                        self.images.append(img_info)

        print(f"✅ 找到 {len(self.images)} 张有效图片")
        return self.images

    def _should_exclude(self, path: Path) -> bool:
        """检查文件是否应该被排除"""
        filename = path.name

        # 检查隐藏文件
        if filename.startswith('.'):
            return True

        # 检查特殊文件
        if filename in {'Thumbs.db', '.DS_Store'}:
            return True

        # 检查临时文件
        if filename.endswith('.tmp'):
            return True

        return False

    def _is_valid_image(self, path: Path) -> bool:
        """
        验证文件是否为有效的图片

        Args:
            path: 文件路径

        Returns:
            是否为有效图片
        """
        try:
            with Image.open(path) as img:
                img.verify()
            return True
        except Exception as e:
            print(f"⚠️  跳过无效图片: {path.name} ({e})")
            return False

    def _extract_info(self, path: Path) -> Optional[Dict]:
        """
        提取图片信息

        Args:
            path: 图片路径

        Returns:
            图片信息字典
        """
        try:
            with Image.open(path) as img:
                # 获取文件大小
                file_size = path.stat().st_size

                # 计算相对路径
                try:
                    rel_path = path.relative_to(self.input_dir)
                except ValueError:
                    rel_path = path

                return {
                    'path': str(path.absolute()),
                    'relative_path': str(rel_path),
                    'filename': path.name,
                    'stem': path.stem,  # 不带扩展名的文件名
                    'extension': path.suffix.lower(),
                    'size': img.size,  # (width, height)
                    'width': img.size[0],
                    'height': img.size[1],
                    'format': img.format,
                    'mode': img.mode,
                    'file_size': file_size,
                    'file_size_mb': round(file_size / (1024 * 1024), 2),
                }
        except Exception as e:
            print(f"⚠️  无法提取图片信息: {path.name} ({e})")
            return None

    def get_statistics(self) -> Dict:
        """
        获取扫描统计信息

        Returns:
            统计信息字典
        """
        if not self.images:
            return {}

        total_size = sum(img['file_size'] for img in self.images)
        formats = {}

        for img in self.images:
            fmt = img['format']
            if fmt not in formats:
                formats[fmt] = 0
            formats[fmt] += 1

        return {
            'total_images': len(self.images),
            'total_size_mb': round(total_size / (1024 * 1024), 2),
            'formats': formats,
            'average_size_mb': round(total_size / len(self.images) / (1024 * 1024), 2),
        }

    def filter_by_size(self, min_width: int = 0, min_height: int = 0) -> List[Dict]:
        """
        按尺寸筛选图片

        Args:
            min_width: 最小宽度
            min_height: 最小高度

        Returns:
            符合条件的图片列表
        """
        return [
            img for img in self.images
            if img['width'] >= min_width and img['height'] >= min_height
        ]

    def filter_by_format(self, formats: List[str]) -> List[Dict]:
        """
        按格式筛选图片

        Args:
            formats: 格式列表

        Returns:
            符合条件的图片列表
        """
        formats_upper = [f.upper() for f in formats]
        return [
            img for img in self.images
            if img['format'] in formats_upper
        ]


if __name__ == '__main__':
    # 测试代码
    import sys

    if len(sys.argv) > 1:
        input_dir = sys.argv[1]
    else:
        input_dir = '../examples/sample_images'

    scanner = ImageScanner(input_dir)
    images = scanner.scan(recursive=True)

    print("\n" + "="*50)
    print("扫描结果统计:")
    stats = scanner.get_statistics()
    for key, value in stats.items():
        print(f"  {key}: {value}")

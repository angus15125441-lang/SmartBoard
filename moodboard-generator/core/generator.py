"""
HTML Moodboard 生成器
整合所有功能，生成完整的可浏览灵感墙
"""

from pathlib import Path
from typing import Dict, List, Optional
import shutil
import json
from jinja2 import Environment, FileSystemLoader, select_autoescape

from .scanner import ImageScanner
from .classifier import ImageClassifier
from .thumbnail import ThumbnailGenerator
from .metadata import MetadataManager
from .config import Config


class MoodboardGenerator:
    """Moodboard 生成器类"""

    def __init__(self,
                 input_dir: str,
                 output_dir: str,
                 config: Optional[Config] = None):
        """
        初始化生成器

        Args:
            input_dir: 输入图片目录
            output_dir: 输出目录
            config: 配置对象
        """
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir)
        self.config = config or Config()

        # 创建输出目录
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # 初始化组件
        self.scanner = None
        self.classifier = None
        self.thumbnail_generator = None
        self.metadata_manager = None

        # 图片数据
        self.images = []

    def generate(self,
                 template: str = 'automotive',
                 copy_originals: bool = True,
                 create_thumbnails: bool = True) -> bool:
        """
        生成 Moodboard

        Args:
            template: 模板名称
            copy_originals: 是否复制原始图片
            create_thumbnails: 是否生成缩略图

        Returns:
            是否成功
        """
        print("\n" + "="*60)
        print("🎨 开始生成 Automotive Moodboard")
        print("="*60)

        try:
            # 步骤 1: 扫描图片
            print("\n📁 [1/6] 扫描图片...")
            self.scanner = ImageScanner(
                str(self.input_dir),
                formats=self.config.get('scan.formats')
            )
            self.images = self.scanner.scan(
                recursive=self.config.get('scan.recursive', True)
            )

            if not self.images:
                print("❌ 未找到图片文件")
                return False

            # 步骤 2: 分类图片
            print("\n🏷️  [2/6] 分类图片...")
            self.classifier = ImageClassifier(str(self.input_dir))
            self.images = self.classifier.classify_batch(self.images)

            # 显示分类统计
            stats = self.classifier.get_category_statistics(self.images)
            print(f"   分类统计: {stats['categories']}")

            # 步骤 3: 生成缩略图
            if create_thumbnails:
                print("\n📐 [3/6] 生成缩略图...")
                thumb_dir = self.output_dir / 'images' / 'thumbnails'
                self.thumbnail_generator = ThumbnailGenerator(
                    str(thumb_dir),
                    sizes=self.config.get('thumbnails.sizes'),
                    quality=self.config.get('thumbnails.quality', 85)
                )

                image_paths = [img['path'] for img in self.images]
                thumbnail_results = self.thumbnail_generator.generate_batch(
                    image_paths,
                    show_progress=True
                )

                # 添加缩略图路径到图片信息
                for img in self.images:
                    img['thumbnails'] = thumbnail_results.get(img['path'], {})

            # 步骤 4: 复制原始图片
            if copy_originals:
                print("\n📋 [4/6] 复制原始图片...")
                self._copy_originals()

            # 步骤 5: 复制模板文件
            print("\n📄 [5/6] 复制模板文件...")
            self._copy_template_files(template)

            # 步骤 6: 生成 HTML
            print("\n🔨 [6/6] 生成 HTML...")
            self._generate_html(template)

            # 保存元数据
            self._save_metadata()

            print("\n" + "="*60)
            print("✅ Moodboard 生成完成!")
            print(f"   输出目录: {self.output_dir}")
            print(f"   打开文件: {self.output_dir / 'index.html'}")
            print("="*60)

            return True

        except Exception as e:
            print(f"\n❌ 生成失败: {e}")
            import traceback
            traceback.print_exc()
            return False

    def _copy_originals(self):
        """复制原始图片到输出目录"""
        orig_dir = self.output_dir / 'images' / 'original'
        orig_dir.mkdir(parents=True, exist_ok=True)

        for img in self.images:
            src = Path(img['path'])
            dst = orig_dir / img['filename']

            try:
                if not dst.exists():
                    shutil.copy2(src, dst)
            except Exception as e:
                print(f"⚠️  复制图片失败: {img['filename']} ({e})")

        print(f"   ✅ 已复制 {len(self.images)} 张原始图片")

    def _copy_template_files(self, template: str):
        """复制模板文件（CSS, JS）"""
        # 查找模板目录
        # 尝试多个可能的路径
        possible_paths = [
            Path(__file__).parent.parent / 'templates' / template,
            Path.cwd() / 'templates' / template,
            Path.cwd() / 'moodboard-generator' / 'templates' / template,
        ]

        template_dir = None
        for path in possible_paths:
            if path.exists():
                template_dir = path
                break

        if not template_dir:
            raise FileNotFoundError(f"模板目录不存在: {template}")

        # 复制 CSS
        css_src = template_dir / 'css'
        css_dst = self.output_dir / 'css'
        if css_src.exists():
            shutil.copytree(css_src, css_dst, dirs_exist_ok=True)
            print(f"   ✅ CSS 文件已复制")

        # 复制 JS
        js_src = template_dir / 'js'
        js_dst = self.output_dir / 'js'
        if js_src.exists():
            shutil.copytree(js_src, js_dst, dirs_exist_ok=True)
            print(f"   ✅ JS 文件已复制")

    def _generate_html(self, template: str):
        """生成 HTML 文件"""
        # 查找模板目录
        possible_paths = [
            Path(__file__).parent.parent / 'templates',
            Path.cwd() / 'templates',
            Path.cwd() / 'moodboard-generator' / 'templates',
        ]

        template_dir = None
        for path in possible_paths:
            if path.exists():
                template_dir = path
                break

        if not template_dir:
            raise FileNotFoundError("模板目录不存在")

        # 设置 Jinja2 环境
        env = Environment(
            loader=FileSystemLoader(str(template_dir)),
            autoescape=select_autoescape(['html', 'xml'])
        )

        # 添加自定义过滤器
        env.filters['tojson'] = json.dumps

        # 加载模板
        template_file = env.get_template(f'{template}/index.html')

        # 准备数据
        categories = self._get_categories()
        brands = self._get_brands()

        context = {
            'project': self.config.get('project', {}),
            'images': self.images,
            'categories': categories,
            'brands': brands,
            'ui': self.config.get('ui', {}),
        }

        # 渲染模板
        html_content = template_file.render(**context)

        # 保存 HTML
        output_file = self.output_dir / 'index.html'
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html_content)

        print(f"   ✅ HTML 文件已生成: {output_file}")

    def _get_categories(self) -> Dict[str, int]:
        """获取所有分类及其数量"""
        categories = {}
        for img in self.images:
            category = img.get('category', '未分类')
            categories[category] = categories.get(category, 0) + 1
        return categories

    def _get_brands(self) -> Dict[str, int]:
        """获取所有品牌及其数量"""
        brands = {}
        for img in self.images:
            brand = img.get('brand')
            if brand:
                brands[brand] = brands.get(brand, 0) + 1
        return brands

    def _save_metadata(self):
        """保存元数据到文件"""
        metadata_file = self.output_dir / 'data' / 'metadata.json'
        metadata_file.parent.mkdir(parents=True, exist_ok=True)

        metadata = {
            'project': self.config.get('project', {}),
            'images': self.images,
            'statistics': {
                'total_images': len(self.images),
                'categories': self._get_categories(),
                'brands': self._get_brands(),
            }
        }

        with open(metadata_file, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, ensure_ascii=False, indent=2)

        print(f"   ✅ 元数据已保存: {metadata_file}")


if __name__ == '__main__':
    # 测试代码
    import sys

    if len(sys.argv) > 2:
        input_dir = sys.argv[1]
        output_dir = sys.argv[2]
    else:
        input_dir = '../examples/sample_images'
        output_dir = '../examples/output'

    print("HTML Moodboard 生成器测试")
    print("="*60)

    # 创建配置
    config = Config()
    config.set('project.name', '测试 Moodboard')
    config.set('project.description', '这是一个测试生成的 Moodboard')

    # 生成
    generator = MoodboardGenerator(input_dir, output_dir, config)
    success = generator.generate()

    if success:
        print("\n✅ 测试成功!")
    else:
        print("\n❌ 测试失败!")

#!/usr/bin/env python3
"""
Automotive Moodboard Generator
汽车设计灵感 Moodboard 生成器 - CLI 工具
"""

import click
import sys
from pathlib import Path

# 添加 core 模块到路径
sys.path.insert(0, str(Path(__file__).parent))

from core.scanner import ImageScanner
from core.classifier import ImageClassifier
from core.thumbnail import ThumbnailGenerator
from core.generator import MoodboardGenerator
from core.config import Config, create_default_config
from core.metadata import MetadataManager


@click.group()
@click.version_option(version='1.0.0')
def cli():
    """
    🎨 Automotive Moodboard Generator

    自动扫描图片目录,生成美观可交互的 HTML 灵感墙
    """
    pass


@cli.command()
@click.option('--input', '-i', 'input_dir', required=True, type=click.Path(exists=True),
              help='输入图片目录')
@click.option('--output', '-o', 'output_dir', required=True, type=click.Path(),
              help='输出目录')
@click.option('--config', '-c', 'config_file', type=click.Path(exists=True),
              help='配置文件路径')
@click.option('--project-name', help='项目名称')
@click.option('--client', help='客户名称')
@click.option('--template', default='automotive', help='模板名称 (默认: automotive)')
@click.option('--theme', default='dark', help='主题 (dark/light)')
@click.option('--no-thumbnails', is_flag=True, help='不生成缩略图')
@click.option('--no-originals', is_flag=True, help='不复制原始图片')
def generate(input_dir, output_dir, config_file, project_name, client,
             template, theme, no_thumbnails, no_originals):
    """
    生成 Moodboard

    示例:
        python moodboard.py generate -i images/ -o moodboard/
        python moodboard.py generate -i images/ -o moodboard/ --project-name "我的项目"
    """
    # 加载配置
    if config_file:
        config = Config(config_file)
    else:
        config = Config()

    # 覆盖配置
    if project_name:
        config.set('project.name', project_name)
    if client:
        config.set('project.client', client)
    if theme:
        config.set('output.theme', theme)

    # 生成
    generator = MoodboardGenerator(input_dir, output_dir, config)
    success = generator.generate(
        template=template,
        copy_originals=not no_originals,
        create_thumbnails=not no_thumbnails
    )

    if success:
        click.echo(click.style('\n✅ Moodboard 生成成功!', fg='green'))
        click.echo(f'   打开: {Path(output_dir).absolute() / "index.html"}')
    else:
        click.echo(click.style('\n❌ 生成失败', fg='red'))
        sys.exit(1)


@cli.command()
@click.option('--input', '-i', 'input_dir', required=True, type=click.Path(exists=True),
              help='输入图片目录')
@click.option('--recursive/--no-recursive', default=True, help='是否递归扫描')
@click.option('--formats', default='jpg,jpeg,png,webp', help='图片格式 (逗号分隔)')
def scan(input_dir, recursive, formats):
    """
    扫描图片目录

    示例:
        python moodboard.py scan -i images/
        python moodboard.py scan -i images/ --formats jpg,png
    """
    format_list = [f.strip() for f in formats.split(',')]

    scanner = ImageScanner(input_dir, formats=format_list)
    images = scanner.scan(recursive=recursive)

    if images:
        click.echo(click.style(f'\n✅ 找到 {len(images)} 张图片', fg='green'))

        # 显示统计
        stats = scanner.get_statistics()
        click.echo('\n统计信息:')
        click.echo(f'  总数: {stats["total_images"]}')
        click.echo(f'  总大小: {stats["total_size_mb"]} MB')
        click.echo(f'  平均大小: {stats["average_size_mb"]} MB')
        click.echo(f'  格式分布: {stats["formats"]}')
    else:
        click.echo(click.style('\n❌ 未找到图片', fg='red'))


@cli.command()
@click.option('--input', '-i', 'input_dir', required=True, type=click.Path(exists=True),
              help='输入图片目录')
@click.option('--output', '-o', 'output_dir', required=True, type=click.Path(),
              help='缩略图输出目录')
@click.option('--sizes', default='200,600,1200', help='尺寸 (逗号分隔)')
@click.option('--quality', default=85, type=int, help='质量 (1-100)')
@click.option('--force', is_flag=True, help='强制重新生成')
def thumbnails(input_dir, output_dir, sizes, quality, force):
    """
    生成缩略图

    示例:
        python moodboard.py thumbnails -i images/ -o thumbnails/
        python moodboard.py thumbnails -i images/ -o thumbnails/ --sizes 150,400,800
    """
    # 解析尺寸
    size_list = [int(s.strip()) for s in sizes.split(',')]
    size_dict = {
        'small': size_list[0] if len(size_list) > 0 else 200,
        'medium': size_list[1] if len(size_list) > 1 else 600,
        'large': size_list[2] if len(size_list) > 2 else 1200,
    }

    # 扫描图片
    scanner = ImageScanner(input_dir)
    images = scanner.scan()

    if not images:
        click.echo(click.style('\n❌ 未找到图片', fg='red'))
        return

    # 生成缩略图
    generator = ThumbnailGenerator(output_dir, sizes=size_dict, quality=quality)
    image_paths = [img['path'] for img in images]
    results = generator.generate_batch(image_paths, force=force)

    # 显示统计
    stats = generator.get_statistics()
    click.echo(click.style('\n✅ 缩略图生成完成', fg='green'))
    click.echo('\n统计信息:')
    for key, value in stats.items():
        click.echo(f'  {key}: {value}')


@cli.command()
@click.option('--output', '-o', 'output_file', required=True, type=click.Path(),
              help='配置文件输出路径')
def init(output_file):
    """
    创建默认配置文件

    示例:
        python moodboard.py init -o config.yaml
    """
    create_default_config(output_file)
    click.echo(click.style(f'\n✅ 配置文件已创建: {output_file}', fg='green'))
    click.echo('\n下一步:')
    click.echo('  1. 编辑配置文件')
    click.echo('  2. 运行: python moodboard.py generate -i images/ -o moodboard/ -c config.yaml')


@cli.command()
@click.option('--config', '-c', 'config_file', type=click.Path(exists=True),
              help='配置文件路径')
def show_config(config_file):
    """
    显示当前配置

    示例:
        python moodboard.py show-config
        python moodboard.py show-config -c config.yaml
    """
    if config_file:
        config = Config(config_file)
    else:
        config = Config()

    import yaml
    click.echo('\n当前配置:')
    click.echo('=' * 60)
    click.echo(yaml.dump(config.to_dict(), allow_unicode=True, sort_keys=False))
    click.echo('=' * 60)


@cli.command()
@click.option('--port', '-p', default=8000, type=int, help='端口号')
@click.option('--dir', '-d', 'directory', default='.', type=click.Path(exists=True),
              help='Moodboard 目录')
def serve(port, directory):
    """
    启动本地预览服务器

    示例:
        python moodboard.py serve
        python moodboard.py serve -p 8080 -d moodboard/
    """
    import http.server
    import socketserver
    import os

    os.chdir(directory)

    Handler = http.server.SimpleHTTPRequestHandler
    Handler.extensions_map.update({
        '.js': 'application/javascript',
        '.css': 'text/css',
        '.json': 'application/json',
    })

    with socketserver.TCPServer(("", port), Handler) as httpd:
        click.echo(click.style(f'\n🚀 服务器已启动', fg='green'))
        click.echo(f'   地址: http://localhost:{port}')
        click.echo(f'   目录: {Path(directory).absolute()}')
        click.echo('\n按 Ctrl+C 停止服务器\n')

        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            click.echo(click.style('\n\n服务器已停止', fg='yellow'))


@cli.command()
def version():
    """显示版本信息"""
    click.echo('Automotive Moodboard Generator v1.0.0')
    click.echo('汽车设计灵感 Moodboard 生成器')
    click.echo('\n功能:')
    click.echo('  ✅ 自动扫描和分类图片')
    click.echo('  ✅ 智能生成缩略图')
    click.echo('  ✅ 响应式 HTML 灵感墙')
    click.echo('  ✅ 分类筛选和搜索')
    click.echo('  ✅ 灯箱查看体验')
    click.echo('  ✅ 完全本地化运行')


def main():
    """主入口函数"""
    try:
        cli()
    except Exception as e:
        click.echo(click.style(f'\n❌ 错误: {e}', fg='red'))
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()

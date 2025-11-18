"""
配置管理模块
处理项目配置文件的读取、验证和管理
"""

import yaml
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime


class Config:
    """配置管理类"""

    # 默认配置
    DEFAULT_CONFIG = {
        'project': {
            'name': 'Automotive Moodboard',
            'client': '',
            'date': datetime.now().strftime('%Y-%m-%d'),
            'description': '汽车设计灵感收集',
        },
        'scan': {
            'input_dir': 'images/',
            'recursive': True,
            'formats': ['jpg', 'jpeg', 'png', 'webp'],
            'exclude': ['*.tmp', '._*', 'Thumbs.db', '.DS_Store'],
        },
        'thumbnails': {
            'sizes': {
                'small': 200,
                'medium': 600,
                'large': 1200,
            },
            'quality': 85,
            'format': 'jpg',
            'use_cache': True,
        },
        'output': {
            'dir': 'moodboard/',
            'template': 'automotive',
            'theme': 'dark',
        },
        'features': {
            'search': True,
            'filter': True,
            'lightbox': True,
            'compare': False,
            'presentation': False,
            'comments': False,
        },
        'ui': {
            'grid_columns': 4,
            'lazy_load': True,
            'hover_effects': True,
            'animations': True,
            'show_filename': True,
            'show_category': True,
        },
    }

    def __init__(self, config_path: Optional[str] = None):
        """
        初始化配置

        Args:
            config_path: 配置文件路径
        """
        self.config_path = Path(config_path) if config_path else None
        self.config = self.DEFAULT_CONFIG.copy()

        # 如果提供了配置文件路径，加载它
        if self.config_path and self.config_path.exists():
            self.load()

    def load(self, config_path: Optional[str] = None) -> Dict:
        """
        从文件加载配置

        Args:
            config_path: 配置文件路径

        Returns:
            配置字典
        """
        if config_path:
            self.config_path = Path(config_path)

        if not self.config_path or not self.config_path.exists():
            print(f"⚠️  配置文件不存在，使用默认配置")
            return self.config

        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                user_config = yaml.safe_load(f)

            # 递归合并配置
            self.config = self._merge_config(self.DEFAULT_CONFIG, user_config)
            print(f"✅ 配置加载成功: {self.config_path}")
            return self.config

        except Exception as e:
            print(f"❌ 配置加载失败: {e}")
            print(f"   使用默认配置")
            return self.config

    def save(self, config_path: Optional[str] = None):
        """
        保存配置到文件

        Args:
            config_path: 配置文件路径
        """
        if config_path:
            self.config_path = Path(config_path)

        if not self.config_path:
            raise ValueError("未指定配置文件路径")

        try:
            # 确保目录存在
            self.config_path.parent.mkdir(parents=True, exist_ok=True)

            with open(self.config_path, 'w', encoding='utf-8') as f:
                yaml.dump(
                    self.config,
                    f,
                    default_flow_style=False,
                    allow_unicode=True,
                    sort_keys=False
                )

            print(f"✅ 配置保存成功: {self.config_path}")

        except Exception as e:
            print(f"❌ 配置保存失败: {e}")

    def _merge_config(self, default: Dict, user: Dict) -> Dict:
        """
        递归合并配置字典

        Args:
            default: 默认配置
            user: 用户配置

        Returns:
            合并后的配置
        """
        if not user:
            return default

        result = default.copy()

        for key, value in user.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._merge_config(result[key], value)
            else:
                result[key] = value

        return result

    def get(self, key_path: str, default: Any = None) -> Any:
        """
        获取配置值（支持点号路径）

        Args:
            key_path: 配置键路径，如 'project.name' 或 'ui.grid_columns'
            default: 默认值

        Returns:
            配置值
        """
        keys = key_path.split('.')
        value = self.config

        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default

        return value

    def set(self, key_path: str, value: Any):
        """
        设置配置值（支持点号路径）

        Args:
            key_path: 配置键路径
            value: 配置值
        """
        keys = key_path.split('.')
        config = self.config

        # 导航到最后一个键的父级
        for key in keys[:-1]:
            if key not in config:
                config[key] = {}
            config = config[key]

        # 设置值
        config[keys[-1]] = value

    def reset(self):
        """重置为默认配置"""
        self.config = self.DEFAULT_CONFIG.copy()
        print("✅ 配置已重置为默认值")

    def to_dict(self) -> Dict:
        """返回配置字典"""
        return self.config.copy()

    def __repr__(self) -> str:
        return f"Config(path={self.config_path})"


def create_default_config(output_path: str):
    """
    创建默认配置文件

    Args:
        output_path: 输出路径
    """
    config = Config()
    config.save(output_path)
    print(f"✅ 默认配置文件已创建: {output_path}")


if __name__ == '__main__':
    # 测试代码
    print("配置管理测试")
    print("="*60)

    # 创建默认配置
    config = Config()

    print("\n默认配置:")
    print(f"  项目名称: {config.get('project.name')}")
    print(f"  网格列数: {config.get('ui.grid_columns')}")
    print(f"  缩略图质量: {config.get('thumbnails.quality')}")

    # 修改配置
    config.set('project.name', '我的汽车设计项目')
    config.set('ui.grid_columns', 6)

    print("\n修改后:")
    print(f"  项目名称: {config.get('project.name')}")
    print(f"  网格列数: {config.get('ui.grid_columns')}")

    # 保存配置
    test_config_path = '../examples/test_config.yaml'
    config.save(test_config_path)

    # 重新加载
    config2 = Config(test_config_path)
    print(f"\n重新加载:")
    print(f"  项目名称: {config2.get('project.name')}")

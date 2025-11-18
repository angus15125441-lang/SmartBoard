# 🎨 Automotive Moodboard Generator

**汽车设计灵感 Moodboard 生成器** - 自动扫描图片目录，生成美观可交互的 HTML 灵感墙，专为汽车设计师打造。

![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.8+-green.svg)
![License](https://img.shields.io/badge/license-MIT-orange.svg)

---

## ✨ 功能特性

- ✅ **自动扫描和分类** - 智能识别文件夹结构和文件名模式
- ✅ **智能缩略图生成** - 三种尺寸自动优化，加速加载
- ✅ **响应式网格布局** - 完美适配桌面、平板、手机
- ✅ **分类筛选** - 按外观/内饰/细节/概念快速筛选
- ✅ **实时搜索** - 搜索文件名、品牌、标签
- ✅ **灯箱查看** - 全屏查看，键盘导航（← → ESC）
- ✅ **专业设计主题** - 暗色汽车设计风格
- ✅ **完全本地化** - 无需联网，数据完全私密
- ✅ **一键生成** - 简单命令即可完成所有操作

---

## 🎯 使用场景

| 场景 | 说明 |
|------|------|
| **项目 Kick-off** | 快速展示设计方向和参考图片 |
| **设计复盘** | 整理项目中的设计灵感 |
| **客户提案** | 生成专业的视觉参考墙 |
| **团队协作** | 统一的视觉语言和参考库 |
| **灵感归档** | 随时可访问的设计资料库 |

---

## 🚀 快速开始

### 1. 安装依赖

```bash
cd moodboard-generator
pip install -r requirements.txt
```

### 2. 准备图片

按照以下结构组织你的图片：

```
images/
├── exterior/          # 外观设计
│   ├── front/        # 前脸
│   ├── side/         # 侧面
│   └── rear/         # 尾部
├── interior/          # 内饰设计
│   ├── dashboard/    # 仪表台
│   └── seats/        # 座椅
├── details/           # 细节设计
│   ├── lights/       # 灯具
│   └── wheels/       # 轮圈
└── concepts/          # 概念设计
```

### 3. 生成 Moodboard

```bash
python moodboard.py generate --input images/ --output moodboard/
```

### 4. 查看结果

```bash
# 方式 1: 直接打开 HTML
open moodboard/index.html

# 方式 2: 启动本地服务器
python moodboard.py serve --dir moodboard/
# 访问 http://localhost:8000
```

---

## 📖 详细使用指南

### 命令行工具

#### 生成 Moodboard

```bash
# 基础生成
python moodboard.py generate -i images/ -o moodboard/

# 指定项目信息
python moodboard.py generate \
  -i images/ \
  -o moodboard/ \
  --project-name "Project X EV SUV" \
  --client "ABC Motors"

# 使用配置文件
python moodboard.py generate \
  -i images/ \
  -o moodboard/ \
  -c config.yaml
```

#### 扫描图片

```bash
# 扫描并显示统计
python moodboard.py scan -i images/

# 指定格式
python moodboard.py scan -i images/ --formats jpg,png,webp
```

#### 生成缩略图

```bash
# 默认尺寸 (200, 600, 1200)
python moodboard.py thumbnails -i images/ -o thumbnails/

# 自定义尺寸
python moodboard.py thumbnails \
  -i images/ \
  -o thumbnails/ \
  --sizes 150,400,800 \
  --quality 90
```

#### 本地预览

```bash
# 默认端口 8000
python moodboard.py serve -d moodboard/

# 指定端口
python moodboard.py serve -d moodboard/ -p 8080
```

#### 配置管理

```bash
# 创建默认配置
python moodboard.py init -o config.yaml

# 查看当前配置
python moodboard.py show-config -c config.yaml
```

---

## 🏷️ 自动分类规则

### A. 基于文件夹结构

系统会自动识别文件夹名称并分类：

| 文件夹名 | 分类 |
|----------|------|
| `exterior/` | 外观设计 |
| `interior/` | 内饰设计 |
| `details/` | 细节设计 |
| `concepts/` | 概念设计 |

子文件夹会被识别为子分类：
- `exterior/front/` → 外观设计 / 前脸
- `interior/dashboard/` → 内饰设计 / 仪表台

### B. 基于文件名规则

智能识别文件名中的关键词：

```
文件名示例                      识别结果
────────────────────────────────────────────────────────
porsche_911_front.jpg        → 品牌: Porsche, 车型: 911, 视角: 前视角
bmw_i8_side_profile.jpg      → 品牌: BMW, 车型: i8, 视角: 侧视角
interior_luxury_dashboard.jpg → 部位: 内饰, 风格: 豪华, 细节: 仪表台
concept_ev_rendering.jpg     → 类型: 概念, 动力: 纯电动
headlight_led_detail.jpg     → 部位: 灯具, 类型: LED, 分类: 细节
```

### C. 支持的品牌识别

系统内置了主流汽车品牌识别：
- 豪华品牌: Porsche, BMW, Mercedes, Audi, Bentley, Rolls-Royce...
- 日系品牌: Toyota, Honda, Nissan, Mazda, Subaru, Lexus...
- 美系品牌: Ford, Chevrolet, Dodge, Tesla...
- 欧系品牌: Volkswagen, Volvo, Peugeot, Renault...
- 韩系品牌: Hyundai, Kia, Genesis...

---

## ⚙️ 配置文件

### 创建配置文件

```bash
python moodboard.py init -o config.yaml
```

### 配置示例

```yaml
project:
  name: "Automotive Design Moodboard"
  client: "ABC Motors"
  description: "汽车设计灵感收集"

scan:
  input_dir: "images/"
  recursive: true
  formats: [jpg, jpeg, png, webp]

thumbnails:
  sizes:
    small: 200
    medium: 600
    large: 1200
  quality: 85

ui:
  grid_columns: 4
  hover_effects: true
  animations: true
  show_filename: true
```

完整配置选项请参考 `config.example.yaml`

---

## 🎨 界面功能

### 1. 网格展示
- 响应式布局（桌面 4-6 列，平板 2-3 列，手机 1-2 列）
- 图片悬停效果（放大、显示信息）
- 懒加载优化

### 2. 分类筛选
- 点击分类标签快速筛选
- 显示每个分类的图片数量
- 支持"全部"视图

### 3. 搜索功能
- 实时搜索（输入即搜）
- 搜索范围：文件名、品牌、分类、标签
- 高亮匹配结果

### 4. 灯箱查看
- 点击图片全屏查看
- 键盘导航：
  - `←` / `→` : 前后切换
  - `ESC` : 关闭
- 显示图片详细信息

### 5. 设置面板
- 调整网格列数 (2-8 列)
- 切换悬停效果
- 切换动画效果
- 切换文件名显示

---

## 📁 项目结构

```
moodboard-generator/
├── moodboard.py              # CLI 主程序
├── requirements.txt          # Python 依赖
├── config.example.yaml       # 配置示例
├── core/                     # 核心功能模块
│   ├── scanner.py            # 图片扫描
│   ├── classifier.py         # 自动分类
│   ├── thumbnail.py          # 缩略图生成
│   ├── metadata.py           # 元数据管理
│   ├── config.py             # 配置管理
│   └── generator.py          # HTML 生成
├── templates/                # HTML 模板
│   └── automotive/           # 汽车设计主题
│       ├── index.html
│       ├── css/style.css
│       └── js/
│           ├── gallery.js
│           ├── filter.js
│           └── lightbox.js
├── examples/                 # 示例
│   └── sample_images/        # 示例图片目录结构
└── README.md                 # 本文档
```

---

## 💡 最佳实践

### 1. 图片组织建议

**按项目组织**:
```
project_name/
├── research/          # 前期调研
├── references/        # 参考图片
└── concepts/          # 概念设计
```

**按类型组织**:
```
category/
├── exterior/
├── interior/
└── details/
```

### 2. 命名规范

建议使用清晰的命名格式：
```
brand_model_view_detail.jpg

示例:
porsche_911_front_headlight.jpg
bmw_i8_side_profile.jpg
interior_dashboard_modern.jpg
```

### 3. 工作流程

```
1. 收集图片 → 按分类放入目录
2. 运行扫描 → python moodboard.py scan -i images/
3. 生成 Moodboard → python moodboard.py generate -i images/ -o moodboard/
4. 浏览查看 → 在浏览器中打开 index.html
5. 筛选导出 → 根据需要筛选和分享
```

### 4. 性能优化

- ✅ 使用合适的图片格式（WEBP 最优，JPG 通用）
- ✅ 原图不要超过 5MB
- ✅ 启用缩略图自动生成
- ✅ 开启懒加载（默认开启）

---

## 🔧 技术栈

| 技术 | 用途 |
|------|------|
| **Python 3.8+** | 后端逻辑 |
| **Pillow** | 图片处理 |
| **Jinja2** | HTML 模板渲染 |
| **Click** | CLI 框架 |
| **PyYAML** | 配置文件 |
| **HTML/CSS/JS** | 前端界面（原生，无框架） |

---

## 🎓 常见问题 FAQ

### Q: 支持哪些图片格式？
A: 支持 JPG, JPEG, PNG, WEBP, GIF, BMP, TIFF 等常见格式。

### Q: 缩略图存放在哪里？
A: 默认存放在 `moodboard/images/thumbnails/` 目录下，分为 small, medium, large 三个子目录。

### Q: 原始图片会被修改吗？
A: 不会。原始图片保持不变，所有操作都是读取操作。

### Q: 如何添加新的分类？
A: 在图片目录中创建新文件夹即可，系统会自动识别。如需自定义分类名称，可以修改 `core/classifier.py` 中的 `CATEGORY_KEYWORDS`。

### Q: 可以部署到服务器吗？
A: 可以。生成的 moodboard 是纯静态 HTML，可以部署到任何 Web 服务器（Apache, Nginx）或静态托管服务（GitHub Pages, Netlify）。

### Q: 如何备份我的 Moodboard？
A: 整个 `moodboard/` 目录都是自包含的，直接复制该目录即可备份或分享。

---

## 📝 License

MIT License - 自由使用，欢迎贡献！

---

## 🙏 致谢

感谢所有为汽车设计行业做出贡献的设计师们！

---

**Made with ❤️ for Automotive Designers**

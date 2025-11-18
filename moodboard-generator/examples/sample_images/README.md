# 示例图片目录

这个目录展示了推荐的图片组织结构。请将你的汽车设计图片按照以下分类放入对应文件夹。

## 📁 目录结构

```
sample_images/
├── exterior/          # 外观设计图片
│   ├── front/        # 前脸/正面视角
│   ├── side/         # 侧面视角
│   └── rear/         # 尾部/后视角
│
├── interior/          # 内饰设计图片
│   ├── dashboard/    # 仪表台/中控
│   └── seats/        # 座椅设计
│
├── details/           # 细节设计图片
│   ├── lights/       # 灯具（前灯/尾灯）
│   ├── wheels/       # 轮圈/轮胎
│   └── grilles/      # 格栅/进气口
│
└── concepts/          # 概念设计/手绘稿
```

## 🎯 使用说明

### 1. 添加图片

将你的图片复制到对应的分类文件夹中：
- 外观图片 → `exterior/`
- 内饰图片 → `interior/`
- 细节特写 → `details/`
- 概念草图 → `concepts/`

### 2. 文件命名建议

使用清晰的命名格式，便于自动识别：

**格式**: `brand_model_view_detail.jpg`

**示例**:
```
porsche_911_front_headlight.jpg
bmw_i8_side_profile.jpg
mercedes_s_class_rear.jpg
interior_dashboard_luxury.jpg
headlight_led_closeup.jpg
wheel_alloy_sport.jpg
concept_ev_sketch.jpg
```

### 3. 支持的格式

- JPG / JPEG (推荐)
- PNG
- WEBP (最优压缩)
- GIF
- BMP

### 4. 图片要求

- **分辨率**: 建议 1920×1080 或更高
- **文件大小**: 单张图片不超过 5MB
- **质量**: 保持良好的视觉质量
- **命名**: 使用英文或拼音，避免特殊字符

## 🚀 生成 Moodboard

将图片准备好后，运行以下命令：

```bash
# 从项目根目录运行
cd moodboard-generator

# 生成 Moodboard
python moodboard.py generate \
  --input examples/sample_images/ \
  --output examples/output/
```

## 📊 自动分类示例

系统会根据文件夹和文件名自动分类：

| 文件路径 | 自动识别结果 |
|----------|-------------|
| `exterior/front/porsche_911.jpg` | 分类: 外观设计<br>子分类: 前脸<br>品牌: Porsche<br>车型: 911 |
| `interior/dashboard/luxury.jpg` | 分类: 内饰设计<br>子分类: 仪表台<br>风格: 豪华 |
| `details/lights/bmw_headlight.jpg` | 分类: 细节设计<br>子分类: 灯具<br>品牌: BMW |
| `concepts/ev_future.jpg` | 分类: 概念设计<br>动力: 纯电动<br>风格: 未来 |

## 💡 提示

1. **保持结构简单** - 不要创建过深的文件夹层级
2. **分类明确** - 每张图片应该有明确的归属分类
3. **批量命名** - 可以使用批量重命名工具统一文件名格式
4. **定期整理** - 随着项目进展，及时整理和分类新增图片

## 🎨 示例项目

你可以创建多个项目文件夹：

```
my_projects/
├── project_a_suv/
│   └── sample_images/
│       ├── exterior/
│       └── interior/
│
└── project_b_sedan/
    └── sample_images/
        ├── exterior/
        └── interior/
```

每个项目独立生成自己的 Moodboard。

---

**准备好图片后，运行 `python moodboard.py generate` 开始生成你的专属灵感墙！**

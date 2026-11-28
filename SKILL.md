---
name: wechat-sticker-pack
description: 根据人物、宠物或角色参考图制作微信静态表情包、专辑横幅、聊天页图标和封面，适用于 4 张试做或按指定张数交付。
---

# 微信静态表情包生成

基于参考图生成一组可以直接表达聊天情绪或动作的表情。输入和交付使用静态 PNG 或 JPG。表情优先导出 PNG，图标和封面使用 PNG。

## 制作流程

1. **确定输入与范围。** 使用用户提供的一张或多张参考图。缺少参考图时先请用户补充。未指定主题时从素材提炼，未指定数量时做 4 张试做，未指定目录时使用当前项目下的 `wechat_stickers/`。默认交付表情、横幅、聊天页图标和封面图，按用户明确排除的类别调整。
2. **先规划，再出图。** 从参考图选出整套必须保留的角色特征，例如发型、轮廓、主色和标志性配饰。给每张分配一个聊天场景、主要表情或动作，以及用于文件名的简短主题。4 张试做可以分别覆盖打招呼、回应、情绪表达和结束对话。按主题选择姿态和构图，确保各张在聊天小尺寸下也容易区分。
3. **分别生成各类素材。** 用当前环境支持参考图的图片生成工具。逐张生成表情，保持角色特征和画风一致，给脸、手势、道具和气泡留出安全边距。横幅按专辑主题单独构图，可做有故事性的场景。聊天页图标优先清晰的正面头像，封面优先有辨识度的半身像或全身像，并使用透明背景。处理前查阅 [微信静态表情资源规格](references/wechat_specs.md)。
4. **按需要加字。** 表情默认无字。用户明确需要时，使用确认过的短文案，让生成工具把文字直接放入画面。可用与角色配色协调的单个圆形或气泡标签，文字清晰，避开脸、手、主体和关键道具。横幅、图标和封面默认无字。
5. **处理并逐张复核。** 先保留可供返工的源图，再按下方命令导出。核对角色、动作、边缘和构图，在聊天小尺寸下检查文案与手势，尤其留意透明边缘、截断和错字。修正有问题的单张后，再核对整套。
6. **校验和交付。** 将计划张数传入 `--expected-stickers`。按默认格式命名时，表情从 `01` 起连续编号。默认校验三个配套目录各有一张。用户明确省略某类资源时，为对应目录传入 `--skip`。报告实际张数、成品路径和校验结果，并指出仍待解决的素材。

## 输出目录

```text
wechat_stickers/
  stickers/      # 序号_英文-slug_中文主题.png，例如 01_morning_早安.png
  banner/        # 专辑详情页横幅
  icon/          # 聊天页表情列表图标
  cover/         # 专辑封面
  sources/       # 需要保留的源图
```

## 后处理和校验命令

脚本使用 Python 3 和 Pillow。可在 Skill 根目录运行以下命令。表情、图标和封面等比适配画布，横幅按目标比例裁切。输出路径以脚本实际报告为准。

```bash
python -m pip install -r requirements.txt
python scripts/process_image.py --kind sticker --input source.png --output wechat_stickers/stickers/01_morning_早安.png
python scripts/process_image.py --kind banner --input banner.png --output wechat_stickers/banner/banner.jpg
python scripts/process_image.py --kind icon --input icon.png --output wechat_stickers/icon/icon.png
python scripts/process_image.py --kind cover --input cover.png --output wechat_stickers/cover/cover.png
python scripts/validate_pack.py --root wechat_stickers --expected-stickers 4
```

带透明背景的素材保留透明度。封面请使用已有透明背景的 PNG。纯色底图需要处理时可尝试 `--remove-border-key`。它只处理与图像边缘相连的近似底色，处理后仍需检查角色边缘。只有在用户明确省略封面时，才在校验命令后加 `--skip cover`。多个类别各加一个 `--skip`。

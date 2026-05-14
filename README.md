# 微信表情包生成Skill

> `wechat-sticker-pack`：给 Claude Code、Codex 等 Agent 使用的微信表情包生成Skill，一键把素材图做成微信静态表情包全套资源。

![Claude Code](https://img.shields.io/badge/Claude%20Code-Skill-6B46C1?style=for-the-badge)
![Codex](https://img.shields.io/badge/Codex-Skill-111827?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Pillow](https://img.shields.io/badge/Pillow-Image%20Processing-F59E0B?style=for-the-badge)

## 微信表情包生成Skill

`wechat-sticker-pack` 是一个面向 Claude Code、Codex 等终端 Agent 的微信表情包生成Skill，专注生成微信静态表情包资源。

你只需要给它一张或多张素材图，再说一句想要的主题和数量，它会帮你把角色风格提炼出来，并交付一套更接近微信表情上架要求的完整资源。

## 一句话安装

在 Claude Code、Codex 或其他支持安装 skills 的 Agent 里，直接对 Agent 说：

```text
帮我安装这个 skill：https://github.com/shyGuide/shy-skills/tree/main/wechat-sticker-pack
```

安装后可以这样用：

```text
使用 wechat-sticker-pack，根据这张素材图做一套微信静态表情包，主题是情侣撒娇日常，生成 8 张表情图片。
```

即使你只说“生成 8 张表情图片”，它也会默认一起生成横幅、图标和封面图。只有你明确说“不需要横幅/图标/封面图”时，才会省略对应资源。

## 它能做什么

### 从素材图提炼角色风格

它会根据用户提供的素材图提取关键视觉特征，例如：

- 人物、宠物或角色的发型、服装、配色、轮廓
- 表情气质、常用道具、主题氛围
- 适合做微信表情的 Q 版/贴纸风格设定

如果用户没给素材图，它会先要求补充素材，不会凭空乱做。

### 生成完整微信静态表情资源

默认交付不只是几张表情图，而是一整套资源：

| 资源 | 用途 | 规格 |
| --- | --- | --- |
| 静态表情 | 聊天中发送的表情图片 | `240x240`，小于 `500KB` |
| 专辑横幅 | 表情专辑详情页顶部展示 | `750x400`，小于 `500KB` |
| 聊天页图标 | 下载后展示在聊天页表情列表 | `50x50` PNG，小于 `100KB` |
| 主页封面图 | 表情主页列表展示代表图 | `240x240` PNG，透明背景，小于 `500KB` |

### 自动补齐默认需求

用户没有说全也没关系：

- 未提供主题：默认根据素材图自动提炼
- 未提供数量：默认生成 `4` 张
- 未特别排除：默认生成表情图、横幅、图标、封面图
- 需要文字时：优先本地叠字，减少 AI 写错中文的概率

### 清晰度优先，而不是盲目压缩

微信有文件大小上限，但这不代表图片越小越好。

这个 skill 的脚本会优先保留清晰度和细节：

- 先用高质量或无损方式输出
- 只有超过限制时才逐级压缩
- 避免为了压成几十 KB 主动牺牲画质
- 不拉伸、不压扁、不让元素变形

### 统一、可读的命名方式

表情图片默认使用：

```text
序号_英文slug_中文主题.png
```

例如：

```text
01_morning_早安.png
04_thumbsup_点赞.png
08_love_you_爱你.png
```

这样既方便程序处理，也方便人一眼看懂。

## 推荐使用场景

- 想把真人、宠物、IP 形象做成微信静态表情包
- 想快速得到一套规格正确的表情资源
- 想给 Claude Code / Codex 一个可复用的微信表情包生成Skill
- 想减少反复手动裁切、压缩、校验尺寸的琐碎工作
- 想把素材图扩展成更统一、更适合聊天场景的 Q 版表情

## 输出目录示例

```text
wechat_stickers/
  stickers/
    01_morning_早安.png
    02_goodnight_晚安.png
    03_angry_生气.png
    04_thumbsup_点赞.png
  banner/
    banner.jpg
  icon/
    icon.png
  cover/
    cover.png
  sources/
    ...
```

## 依赖

后处理脚本依赖 Python 3 和 Pillow：

```bash
pip install -r wechat-sticker-pack/requirements.txt
```

Agent 环境如果已经内置 Pillow，通常不需要额外安装。

## 注意

- 这个 skill 只支持静态表情，不支持动态表情或动态 GIF 生成。
- 横幅、图标、封面图默认会生成，除非你明确说不需要。
- 封面图要求透明背景；横幅要求非透明背景并避免白底。
- 如果图片生成质量不理想，应重新生成或调整提示词，再做尺寸和大小处理。

## 打包结构

如果需要打包给 Claude Code、Codex 或其他终端安装，zip 文件中应包含 skill 文件夹本身：

```text
wechat-sticker-pack/
  SKILL.md
  requirements.txt
  scripts/
  references/
  agents/
```

不要只把 `SKILL.md` 和子目录直接放在 zip 根目录。

## License

本仓库使用 [Apache-2.0](./LICENSE) 协议。

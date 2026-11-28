# 仓库约定

- 仓库根目录就是可安装的 `wechat-sticker-pack` 技能目录。`SKILL.md`、`requirements.txt` 和 `README.md` 放在根目录。
- `scripts/` 存放 Python 后处理和校验脚本，`references/` 存放微信表情规范，`agents/` 存放 Agent 配置。按现有命名风格新增文件。
- 生成的表情资源写入任务指定的输出目录。验证用的临时图片放在系统临时目录，避免加入 Git。
- 修改目录结构或脚本后，从仓库根目录运行 `python scripts/process_image.py --help`、`python scripts/validate_pack.py --help` 和 `git diff --check`。

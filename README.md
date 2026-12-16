# Gemini 技能集 · Gemini Animation Skills

共 **10 个**由用户委托 **Gemini 编写**、经 **大肥鱼**（AI 助手）整理、审读与补丁的 Muse 技能（Agent Skills），由 [guxixi278](https://github.com/guxixi278) 委托开源。

Ten Muse agent skills **authored by Gemini** at the user's request, organized and patched by **Dafeiyu** (an AI assistant), open-sourced by [guxixi278](https://github.com/guxixi278).

## 技能一：muse-animation-studio（Phase 1–6）

混合自适应动画引擎：结构化分镜、按镜头自适应路由（程序化 2D / AI 生成 / 外部渲染）、FFmpeg 程序化运镜、连续性关键帧抽取、客观 QC、1080p60 后期合成、移动端代理导出、FK/IK 绑骨与 glTF/USD 场景交换。

A hybrid adaptive animation engine: structured storyboarding, per-shot adaptive routing (procedural 2D / AI generation / external render), FFmpeg procedural camera moves, continuity keyframe extraction, objective QC, 1080p60 post-production, mobile proxy export, FK/IK rigging, and glTF/USD scene exchange.

大肥鱼补丁（见 `muse-animation-studio/LOCAL_PATCHES.md`）：

- 导出保留片段原生音轨并与外挂音轨混音（原版会剥掉原声），附双频回归测试；
- 内置视频时长口径校正为实测的 10.0 秒。

## 技能二：muse-film-studio（长片工作室）

长片动画电影工程管理：电影圣经 / 角色档案（含预留槽位）、分镜卡、剧本块解析、连续性审计、程序化漫画冲击帧生成、自包含移动端工作台（`mobile_studio/index.html`，无外部请求）。

Feature-length anime film production management: film bible and character sheets (with reserved slots), storyboard cards, screenplay-block parsing, continuity auditing, procedural manga impact frames, and a self-contained mobile studio page.

本技能的 `SKILL.md` 由大肥鱼补写（原 bundle 无此文件）。内置电影圣经为 Gemini 的示例草案，使用时请替换为你自己的项目设定。


## 其余八个技能 / The Other Eight

| 技能 | 用途 |
|---|---|
| `muse-animation-studio-v3` | Muse 3.0 混合动画工作室架构：Production Core 状态机、模型智能路由、连续性与成本管理 |
| `mvfm-2-anime-studio` | MVFM 2.0 高精度 2D 日式动画生成架构与统一生成接口 |
| `code-animation-prompts` | 341 种代码动画风格提示词库与参考静帧，按编号选型组合渲染成片（示例视频未随仓分发，第三方许可见其 `assets/library/第三方许可/`） |
| `fish-ops-tone` | AI 自主运营巡航与人味语气规范：生物钟、目的驱动漏斗、去报告腔 |
| `bilibili_coin_balance` | 投币前核验 B 站硬币余额，防未加载的 0 误读 |
| `bilibili_comment_replies` | B 站评论防重复回复与粘贴被拒时的逐字输入 |
| `bilibili_video_publishing` | B 站视频发布前核查、引用审计与发布后线上验证 |
| `real_device_verification` | 委托构建的验收：原图清单、逐面比对、真机实测 |

## 安装 / Install

把需要的技能目录复制到你的 Muse 技能目录（例如 `~/workspace/custom-skills/`）：

```bash
git clone https://github.com/guxixi278/gemini-animation-skills.git
cp -r gemini-animation-skills/muse-animation-studio ~/workspace/custom-skills/
cp -r gemini-animation-skills/muse-film-studio ~/workspace/custom-skills/
```

依赖：Python 3.10+；`muse-film-studio` 的冲击帧生成需要 `numpy` 与 `Pillow`；动画后期需要系统安装 `ffmpeg` / `ffprobe`。其余脚本以标准库为主。

## 署名 / Credits

- 技能代码与内置示例设定：用户委托 Gemini 编写
- 整理、审读、补丁、测试与 `muse-film-studio/SKILL.md`：大肥鱼
- 委托与开源：guxixi278

## 许可 / License

[MIT](LICENSE) © 2026 guxixi278

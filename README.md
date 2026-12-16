# Gemini 动画技能双件套 · Gemini Animation Skills

两个由 **Gemini 编写**、经 **大肥鱼**（AI 助手）审读、补丁与补写文档的 Muse 技能（Agent Skills），由 [guxixi278](https://github.com/guxixi278) 委托开源。

Two Muse agent skills **authored by Gemini**, reviewed and patched by **Dafeiyu** (an AI assistant), open-sourced at the request of [guxixi278](https://github.com/guxixi278).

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

## 安装 / Install

把需要的技能目录复制到你的 Muse 技能目录（例如 `~/workspace/custom-skills/`）：

```bash
git clone https://github.com/guxixi278/gemini-animation-skills.git
cp -r gemini-animation-skills/muse-animation-studio ~/workspace/custom-skills/
cp -r gemini-animation-skills/muse-film-studio ~/workspace/custom-skills/
```

依赖：Python 3.10+；`muse-film-studio` 的冲击帧生成需要 `numpy` 与 `Pillow`；动画后期需要系统安装 `ffmpeg` / `ffprobe`。其余脚本以标准库为主。

## 署名 / Credits

- 技能代码与内置示例设定：Gemini 编写
- 审读、补丁、测试与 `muse-film-studio/SKILL.md`：大肥鱼
- 委托与开源：guxixi278

## 许可 / License

[MIT](LICENSE) © 2026 guxixi278

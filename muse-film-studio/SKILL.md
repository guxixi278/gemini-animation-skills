---
name: muse-film-studio
description: 长片动画电影工程管理：电影圣经/角色档案（含预留槽位）、分镜卡、剧本块解析、连续性审计、程序化漫画冲击帧生成、移动端工作台。用于《鲸落·龙吟》电影版《潮汐回响：原初之环》的工程化生产。
---

# Muse Film Studio（长片工作室）

来源：用户 2026-11-30 交付的 Gemini 编写 bundle（muse-film-studio-skill-bundle），大肥鱼逐文件审读 + 冒烟测试通过后安装。本 SKILL.md 由大肥鱼补写（原 bundle 无此文件）。

## 组件

- `scripts/studio_engine.py`（纯标准库）：`MuseStudioProject` —— 工程 JSON 存取、`init_default_film()` 内置 60 分钟长片圣经（片名《潮汐回响：原初之环》、10 场/4 篇章、双主角详细档案 + 4 个预留角色槽位 NEW_CHARACTER_01–04）、`parse_script_block()` 剧本块解析（格式 `[LONG_TAKE|18s|WS|HYBRID] 动作` + `@角色 (emotion, pace): 台词`）、`run_continuity_audit()` 连续性审计（长镜头轨迹、特写后空间交代、预留槽位保护）。
- `scripts/procedural_fx.py`（numpy + PIL）：`generate_manga_impact_frame()` 程序化生成蓝紫漫画冲击帧（排线+速度线+冲击环），与第二集漫画分工的冲击帧路线同源。
- `scripts/provider_adapter.py`：空文件占位（0 字节），无功能。
- `mobile_studio/index.html`：自包含移动端工作台（内嵌同一份工程数据，无外部请求），四页签：世界/角色、三幕剧本、分镜、预览/质检；可在手机浏览器打开查看与填槽位。
- `examples/`：bundle 自带冲击帧样张 + 安装冒烟测试生成帧。

## 注意

- 内置圣经是 Gemini 的草案（人物名「蓝鲸女仆/白发龙角少女」、失忆活体锚点等设定与短片正史有出入）；用户的正式剧情与台词到达后以用户版为准，届时把圣经替换为用户版再开工。
- 预留槽位对应电影版新角色：千问、Grok、Gemini、Claude（三视图等角色参考素材由使用者自备）。
- 制作标准沿用第三集定版：日配中字、角色内嵌原声、台词原文逐字入提示、语种检测门、字幕按实际发声对位。

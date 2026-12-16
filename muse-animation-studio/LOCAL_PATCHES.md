# 本地补丁（大肥鱼 2026-11-29 安装最终版时打，覆盖升级时需重打）
1. registry.py：muse_builtin_video 的 max_duration_sec 8.0 → 10.0（2026-11-29 实测内置视频可生成 10.0 秒片段）。
2. post_production.py（已于 2026-11-29 深夜完整修复，不再是临时补丁）：原版导出会剥掉片段原生音轨。现行逻辑：`_normalize_clip` 保留原声并统一 48kHz AAC、无音轨片段自动补静音轨保证拼接安全；`concat_and_export` 传入 audio_path 时用 amix 把外挂音轨（台词/BGM）与片段原声（喘息/环境）混音，支持 clip_audio_volume / audio_path_volume 分轨音量，ExportResult 返回 audio_mode（mixed/clip_only/external_only/none）。回归测试 tests/test_audio_mix.py（440Hz 原声 + 880Hz 外挂双频实测）3/3 通过。

# Retro Drama Director Skill

> **七八十年代黑白纪实 · 强冲突多角色广播剧 + 一键自动出片 Agent Skill（微信视频号专版）**
>
> 在 `AudiobookDirectorSkill` 基础上全面升级：100% 保留 **Seed Audio 1.5** 三段式时间轴语法兼容，新增面向微信视频号中老年受众的 **4 段式强爽感叙事 + 适老化语速 + 黑白银盐纪实摄影 6–8 镜双轨动态 + 确认后全自动生图与 FFmpeg 一键合成 `1080×1920` 成片 MP4**。

## 核心能力

1. **两阶段闭环（先规划确认 → 再一键成片）**：
   - **阶段一**：输出剪映包装文案 + 方案速览 + `02:35–03:00` 严控语速（`400–450` 纯汉字、`≤ 3.3 字/秒`）Seed Audio 1.5 脚本 + **按场景变化动态拆分**的黑白纪实分镜表 + 成片确认闸门。
   - **阶段二**：用户确认条件后，自动按场景批量生成全部黑白分镜图、通过官方 API（内置逐行语速体检拦截）生成音频与 `.srt`，并调用内置 [`scripts/render_video.py`](scripts/render_video.py) 输出**纯净无字 `1080×1920` 成片 `.mp4` + 剪映即用 `subtitles.srt`**（方便进剪映精调字幕与封面样式）。
2. **题材聚焦小人物强冲突**：锁定 1970–1980 年代普通人委屈与大快人心反转，去口号化、人名地名虚构化（零版权风险）、纯内容不硬塞带货。
3. **黑白纪实视觉引擎 + 防畸变双轨动态**：锁死 `9:16` 竖屏 1970–1980s 中国黑白银盐胶片抓拍（禁看镜头摆拍），每镜兼顾防畸变 I2V 微动态指令与 FFmpeg/剪映 Ken Burns 运镜。
4. **零 `libass` 依赖的跨平台渲染器**：[`scripts/render_video.py`](scripts/render_video.py) 采用 Python Pillow 渲染像素级清晰中文字幕与封面罩 + FFmpeg 原生 `zoompan`/`xfade`/`overlay` 合成，macOS/Linux 开箱即用。

## 目录结构

```text
retro-drama-director/
├── SKILL.md                                # 核心两阶段 Skill 工作流定义
├── README.md                               # 本说明文档
├── scripts/
│   ├── generate_audio.py                   # Seed Audio 1.5 官方 API 客户端（语速体检 + 生成音频 + 导出 SRT）
│   ├── generate_images.py                  # Doubao-Seedream-5.5 / 5.0-flash 备用生图客户端（默认优先 Nano Banana）
│   └── render_video.py                     # 内置一键合成脚本（22%推拉/18%平移运镜 + 纯黑锁色 + 剪映 subtitles.srt）
├── references/
│   ├── seed-audio-syntax.md                # Seed Audio 1.5 年代广播剧语法、音色库与拟音库
│   └── visual-and-packaging.md             # 黑白纪实画风词缀、防畸变 I2V、适老化包装与 project.json 规范
├── examples/
│   └── 01-1977-admission-notice.md         # 标杆样例：Day 1《1977年那张被撕毁的录取通知书》
└── prompts/
    └── meta-prompt.md                      # 网页版大模型通用元提示词
```

## 配置 Seed Audio 1.5 官方 API Key（一次配置，长期自动调用）

推荐使用用户级独立配置文件（完全脱离 Git 仓库，防泄漏）：

```bash
mkdir -p ~/.config/retro-drama-director
cat > ~/.config/retro-drama-director/.env << 'EOF'
ARK_API_KEY="替换成你的火山方舟API_Key"
# 以下两项可选，不填则默认使用火山方舟北京区 Seed Audio 1.5 官方地址与模型：
SEED_AUDIO_BASE_URL="https://ark.cn-beijing.volces.com/api/v3"
SEED_AUDIO_MODEL="doubao-seed-audio-1-5-261128"
EOF
chmod 600 ~/.config/retro-drama-director/.env
```

> 如果你在火山方舟控制台创建了自己的专属推理接入点（`ep-...`），把 `SEED_AUDIO_MODEL` 改成你的接入点 ID 即可。

## 典型触发指令

```text
用 retro-drama-director 帮我做一期《八十年代国营厂的“废品”老师傅》的视频号广播剧
```

```text
确认剧本，直接用静态黑白老照片 + 我本地的 /path/to/audio.mp3 自动生成最终成片视频
```

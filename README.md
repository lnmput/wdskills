# WdSkills 🚀

这是一个为 Google Antigravity / Gemini Coder 打造的自定义 Agent Skills 集合项目。本项目内置了实用的电商及翻译辅助工具，并提供了一个一键安装器。

Codex本地开发采用“仓库源码 + 全局符号链接（`~/.codex/skills/` 和 `~/.agents/skills/`）”模式。Skill更新或新建完成后只需运行`make update`，详见[Skill开发与Codex更新](docs/skill-development.md)。

---

## 🛠️ 项目内置 Skills 介绍

本仓库目前包含以下核心 Agent Skills：

1. **`korean-fashion-translator` (韩语时尚翻译与优化)**
   * **功能**：自动将中文、英文或日文的时尚/服装类商品标题翻译为韩语，并针对韩国电商平台的可读性进行本土化优化。
   
2. **`extract-product-detail-json` (商品详情数据提取)**
   * **功能**：通过内置的浏览器自动访问公共电商商品页面，解析并提取完整的商品信息（如价格、主图、详情图、规格、尺码等），最终保存为符合标准 Schema 的 JSON 数据。


3. **[`old-story-video`](skills/old-story-video/README.md)（真人旧事有声连环画）**
   * 根据史料或口述制作中文竖屏故事，支持 Seed Audio 1.5 配音及静帧推拉、摇移。

---

## 📦 安装与使用方法

您不需要手动下载或克隆本仓库的代码，只需在终端中运行以下 `npx` 命令，即可启动交互式安装器：

```bash
npx @lnmput/wdskills
```

### 交互式选项说明
运行命令后，安装器会引导您进行以下选择：
1. **选择安装位置**：
   * **Global (全局)**：安装到 `~/.gemini/skills/`，使所有项目中的 Agent 均可使用这些 Skills。
   * **Workspace (工作区)**：安装到当前项目的 `./.agents/skills/`，仅对当前项目生效。
2. **选择要安装的 Skills**：
   * 使用 **键盘上下键** 移动高亮。
   * 按 **空格键** 勾选/取消勾选要安装的项。
   * 按 **回车键** 确认并执行安装。

---

## 🔄 如何更新

当本仓库的 Skills 发布新版本或修复问题后，您只需在终端运行以下命令，即可强制拉取最新版本并覆盖更新本地的 Skills：

```bash
npx @lnmput/wdskills@latest
```

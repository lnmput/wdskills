---
name: h3-video-api
description: 调用聚好帧 (H3) 视频平台 API 完成文生视频 (T2VA)、首尾帧生视频 (FL2VA)、多模态参考生视频 (Ref2VA)、实时报价、任务轮询、排队取消、成片下载及已有视频超分/60帧插帧。适用于 Agent 需要自动生成视频、估算积分、管理 H3 任务或增强本地 MP4/MOV 视频的场景。
metadata:
  version: 1.13.0
  compatibility: 兼容 Claude Code、Cursor、Codex、Antigravity、OpenClaw 等所有支持 Agent Skills 的运行环境。内置零依赖 Python 3 CLI (scripts/h3_api.py) 与完整接口手册 (references/api-reference.md)。
---

# 聚好帧 (H3) 视频平台 API Agent Skill

使用本 Skill 即可让 Agent 安全、规范、端到端地调用聚好帧 (H3) 视频生成与视频增强 API。

## 1. 环境配置与鉴权

本机优先使用 H3_API_KEY，未设置时读取 ~/.config/h3/api-key（权限 600）。仅向官方 API 发送密钥。默认生成 768P，竖屏用 --aspect-ratio 9:16。创建前先报价并核对本次付费授权。禁止 --no-quote。

- 鉴权请求头：`Authorization: Bearer $H3_API_KEY`
- 权限范围 (Scopes)：
  - `videos:read`：查询能力、报价、任务列表/进度、下载成片、查询增强进度与播放地址
  - `videos:write`：提交生成任务、提示词安全预检、取消/删除任务、上传/提交/取消视频增强
- 实时 OpenAPI 文档：`https://h3.zhongbiao.cloud/api/developer/openapi.json`

## 2. 推荐最快用法（内置零依赖 Python CLI）

若当前 Skill 目录包含 `scripts/h3_api.py`，优先直接调用该脚本（仅使用 Python 3 标准库，无需安装任何第三方依赖，自动处理报价锁定、multipart 上传、幂等键、轮询和 MP4 下载）：

```bash
# 1) 查看站点实时能力、画质档位与上传限制
python3 scripts/h3_api.py capabilities

# 2) 仅获取报价（不建任务、不扣积分）
python3 scripts/h3_api.py quote --resolution 768P --fps original --duration 5 --quality high

# 3) 文生视频：自动报价 + 提交 + 轮询 + 下载成片
python3 scripts/h3_api.py create \
  --prompt "雨夜霓虹街头的电影感跟拍镜头，地面积水倒映暖色灯牌，远处车流柔和虚化" \
  --resolution 768P --fps original --duration 5 --aspect-ratio 16:9 --quality high \
  --wait --out output.mp4

# 4) 首尾帧生视频 (FL2VA)
python3 scripts/h3_api.py create \
  --prompt "镜头从首帧平稳推进，自然过渡并定格在尾帧构图" \
  --mode fl2va --start-frame first.png --end-frame last.png \
  --resolution 768P --duration 5 --quality high --wait --out keyframe.mp4

# 5) 多模态参考生视频 (Ref2VA — 含参考视频时必须用 high 或 ultra)
python3 scripts/h3_api.py create \
  --prompt "保持参考图角色外观与参考视频动作节奏，在雨夜街头行走" \
  --mode ref2va --ref-image char-front.png --ref-video motion.mp4 --ref-audio ambience.mp3 \
  --resolution 768P --duration 5 --quality high --wait --out ref.mp4

# 6) 查询 / 取消排队任务
python3 scripts/h3_api.py status <JOB_ID>
python3 scripts/h3_api.py cancel <JOB_ID>

# 7) 已有本地视频独立超分 / 60 帧插帧
python3 scripts/h3_api.py enhance --file input.mp4 --resolution 1080p --fps 60 --wait --out enhanced.mp4
```

create --dry-run 仅报价。enhance --dry-run 只支持已有任务，拒绝上传本地文件。

## 3. Agent 必守执行规范（防踩坑 & 防误扣费）

1. **上传前查策略与能力**：先调 `GET /videos/upload-policy` 和 `GET /videos/capabilities`，确认可用规格、画质配置与实时上传限制（默认：图片 <= 10 MiB × 9、视频 <= 10 MiB / 16 秒 × 3、音频 <= 10 MiB × 3）。
2. **先报价再提交**：先调 `POST /videos/quote`，传入与实际提交完全一致的 `outputResolution`、`outputFps`（`"original"` 或 `"60"`）、`duration`（4–15 秒）、`qualityMode`（`"fast"` | `"high"` | `"ultra"`）、`count`（1–8）和参考视频实际总秒数 `referenceVideoSeconds`。
3. **提交时锁定报价与幂等键**：调用 `POST /videos` 时带上报价返回的 `outputKey`、`qualitySettingsVersion`、`pricingKey`、`pricingVersionId`，并在 HTTP Header 传入客户端生成的 UUID `Idempotency-Key`；超时重试沿用同一个 `Idempotency-Key`，绝不重复扣费。
4. **严格区分模式与 Turbo 限制**：
   - 首尾帧（`startFrame` / `endFrame`）与多模态参考（`referenceImages` / `referenceVideos` / `referenceAudios`）**互斥不可混用**。
   - `endFrame` 必须搭配 `startFrame`，不能单独上传尾帧。
   - 开启 Turbo 的档位（默认 `fast`）**不支持参考视频**；传入参考视频时必须选择非 Turbo 档位（`high` 或 `ultra`）。
5. **1080p / 2k / 60fps 统一单任务流**：创建时直接选 `outputResolution=1080p|2k` 会自动以 768P 生成后超分，选 `outputFps=60` 会自动插帧。全流程共用同一个 `job.id`，轮询 `GET /videos/{id}` 直到 `status` 进入终态（`succeeded` / `failed` / `cancelled` / `timed_out`），成功后从 `GET /videos/{id}/content` 下载最终规格 MP4。
6. **取消规则**：先检查 `job.canCancel === true`（不能仅凭 `status === "queued"` 判断）。取消成功或管线失败后，已扣积分会自动退回原余额。

## 4. 核心接口速查表

Base URL: `https://h3.zhongbiao.cloud/api`

| 方法 | 路径 | 权限 | 说明 |
| --- | --- | --- | --- |
| `GET` | `/health` | 公开 | 检查 API 与 H3 上游服务状态 |
| `GET` | `/videos/capabilities` | 公开 / 鉴权 | 可用规格、画质配置、输出选项、Ref2VA 开关 |
| `GET` | `/videos/upload-policy` | 公开 | 实时图片/视频/音频单文件、数量、时长及总大小限制 |
| `POST` | `/videos/quote` | 可选鉴权 | 获取权威积分报价（含用户折扣、活动及套餐抵扣） |
| `POST` | `/videos/moderate` | `videos:write` | 提示词安全预检（不建任务、不扣积分） |
| `POST` | `/videos` | `videos:write` | 创建 1–8 个异步视频任务（`multipart/form-data`） |
| `GET` | `/videos` | `videos:read` | 分页查询任务列表（`page` / `limit` / `status` / `mode` / `search`） |
| `GET` | `/videos/{id}` | `videos:read` | 查询单个任务进度、`canCancel`、`resultUrl` 与失败详情 |
| `GET` | `/videos/{id}/content` | `videos:read` | 下载已完成任务的最终 MP4 |
| `POST` | `/videos/{id}/cancel` | `videos:write` | 取消平台排队中（`canCancel=true`）的任务并退款 |
| `DELETE` | `/videos/{id}` | `videos:write` | 删除终态任务及其产物 |
| `GET` | `/video-enhancements/capabilities` | `videos:read` | 查询超分/插帧开放规格、系数及设备在线状态 `workerOnline` |
| `POST` | `/video-enhancements/sources` | `videos:write` | 上传待增强 MP4/MOV（<= 64 MiB、60s、60fps、偶像素 16–2560，2 小时有效） |
| `POST` | `/video-enhancements/quote` | `videos:read` | 已有视频超分/插帧报价（返回 `quote.key` 与 `totalCredits`） |
| `POST` | `/video-enhancements` | `videos:write` | 提交增强任务（需传 `quoteKey` 与 UUID `idempotencyKey`） |
| `GET` | `/video-enhancements` | `videos:read` | 轮询增强任务列表（`?sourceKind=upload` 或 `?sourceJobId=<生成任务ID>`） |
| `GET` | `/video-enhancements/{id}/playback` | `videos:read` | 获取带签名的临时下载相对地址（拼接 `https://h3.zhongbiao.cloud` 下载） |
| `POST` | `/video-enhancements/{id}/cancel` | `videos:write` | 取消排队中的增强任务并退款 |

## 5. 常见错误码与自愈策略

- `402 INSUFFICIENT_CREDITS`：余额不足，停止重试并向用户汇报 `quote.totalCredits`。
- `409 PRICE_CHANGED` / `QUALITY_SETTINGS_CHANGED`：价格或画质配置已变更，重新调用报价接口核对积分并用新 key 重新提交。
- `400 FAST_MODE_REFERENCE_VIDEO_NOT_SUPPORTED` / `TURBO_REFERENCE_VIDEO_NOT_SUPPORTED`：切为 `qualityMode="high"` 或 `"ultra"`，重新报价并提交。
- `409 JOB_NOT_CANCELLABLE` / `ALREADY_PROCESSING`：任务已被领取/开始处理，改查当前最新状态即可。
- `429 ENHANCEMENT_QUEUE_FULL`：同一账户最多 3 个排队/运行中的独立增强任务，等待完成后再提交。
- `503 WORKER_OFFLINE` / `MODEL_SERVICE_UNAVAILABLE`：上游或增强设备暂不可用，提示用户稍后重试。

完整字段定义、旧版 `steps` 兼容映射、独立增强限制与 Webhook HMAC-SHA256 验签代码请查阅 `references/api-reference.md`。

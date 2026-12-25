# 聚好帧 (H3) API 完整技术参考

- **API Base**: `https://h3.zhongbiao.cloud/api`
- **Site Origin**: `https://h3.zhongbiao.cloud`
- **OpenAPI 3.1**: `https://h3.zhongbiao.cloud/api/developer/openapi.json`
- **Auth**: `Authorization: Bearer $H3_API_KEY` (`h3_live_...`)

---

## 1. 视频生成规格与画质参数

### 报价请求 — `POST /videos/quote` (`application/json`)

| Field | Type / Values | Default | Notes |
| --- | --- | --- | --- |
| `outputResolution` | `"576P" \| "768P" \| "1080p" \| "2k"` | `"576P"` | 最终输出分辨率；2k 表示 1440p；1080p/2k 自动以 768P 生成后超分 |
| `outputFps` | `"original" \| "60"` | `"original"` | JSON 必须传字符串；original 为 24fps，60 自动插帧 |
| `duration` | integer `4..15` | `5` | 推荐生产配置 576P / 5s 或 1080p / 5s |
| `count` | integer `1..8` | `1` | 单次批量生成数量（每个任务使用不同随机种子） |
| `qualityMode` | `"fast" \| "high" \| "ultra"` | 按站点配置 | 受 capabilities.pricing.qualitySettings 控制；Turbo 档位禁止参考视频 |
| `referenceVideoSeconds` | number `>= 0` | `0` | 参考视频总时长（秒），按秒独立计费；提交时会重新探测真实时长 |
| `steps` | integer `10..20` (admin `..50`) | — | 旧版兼容参数：10 无视频→fast、10 有视频→high、20→ultra；不可与 qualityMode 冲突 |

**报价返回关键字段**:
- `quote.totalCredits`: 权威总积分（已含增强、折扣与套餐抵扣）
- `quote.outputKey`: 输出规格校验指纹（提交时传回）
- `quote.qualitySettingsVersion`: 画质配置版本（提交时传回）
- `quote.pricingKey` / `quote.pricingVersionId`: 分时价格与价格版本锁

---

### 创建任务 — `POST /videos` (`multipart/form-data`)

**Headers**:
- `Authorization: Bearer $H3_API_KEY` (requires `videos:write`)
- `Idempotency-Key: <uuid>` (强烈推荐，超时重试复用同一 UUID)

**Form Fields**:
- `prompt` (required, 3–7000 chars)
- `mode`: `"auto"` (default) | `"t2va"` | `"fl2va"` | `"ref2va"`
- `outputResolution`, `outputFps`, `outputKey`, `duration`, `aspectRatio` (`"auto" | "16:9" | "1:1" | "9:16"`), `count`, `qualityMode`, `qualitySettingsVersion`, `pricingKey`, `pricingVersionId`, `seed` (`0..4294967295`), `projectId` (UUID)
- **FL2VA Keyframes** (与参考素材互斥):
  - `startFrame`: PNG / JPEG / WebP binary (or `startAssetId` UUID)
  - `endFrame`: optional PNG / JPEG / WebP binary (requires `startFrame`, or `endAssetId` UUID)
- **Ref2VA Multimodal References** (同名字段可重复多次以保持顺序):
  - `referenceImages`: PNG / JPEG / WebP binary (or `referenceImageAssetIds` JSON UUID array)
  - `referenceVideos`: MP4 / MOV binary (or `referenceVideoAssetIds` JSON UUID array; requires non-Turbo `qualityMode`)
  - `referenceAudios`: WAV / MP3 / M4A binary (or `referenceAudioAssetIds` JSON UUID array)

**Response `202 Accepted`**:
`{ job, jobs, batchId, quote }` — 批量 count > 1 时返回多个独立任务 ID.

---

### 查询、下载与取消

- **List**: `GET /videos?page=1&limit=30&status=all&mode=all&search=`
  - `status`: `all | active | history | submitting | queued | running | succeeded | failed | cancelled | timed_out`
- **Poll**: `GET /videos/{id}`
  - Key fields: `job.status`, `job.progress`, `job.statusSource` (`"platform" | "h3"`), `job.canCancel`, `job.outputResolution`, `job.outputFps` (number `24` or `60`), `job.creditsCharged`, `job.refunded`, `job.error`, `job.failure`, `job.resultUrl`.
- **Download**: `GET /videos/{id}/content` → binary `video/mp4` (only when `status === "succeeded"`).
- **Cancel**: `POST /videos/{id}/cancel` (no body; requires `videos:write` and `job.canCancel === true`; idempotent on repeated calls).
- **Delete**: `DELETE /videos/{id}` (terminal jobs only; returns `409 JOB_ACTIVE` if still active).
- **Capacity**: `GET /videos/capacity/current` (returns current concurrency and active usage plan).

---

## 2. 已有视频超分与插帧 (`/video-enhancements`)

支持对本地上传视频或本站已生成的成片单独执行超分（1080p / 2k）或 60fps 插帧。

### 上传限制
- Formats: **MP4, MOV**
- Max size: **64 MiB**, max duration: **60s**, max frame rate: **60 fps**
- Dimensions: **even integers between 16 and 2560** (square pixels, bake rotation)
- Rate limit: up to **12 uploads / 2 hours**; `source.id` valid for **2 hours**; max **3 active** enhancement jobs per account
- Upload & quote spend **0 credits**

### 处理组合矩阵

| Mode | `resolution` | `fps` |
| --- | --- | --- |
| 仅超分 | `"1080p"` or `"2k"` | `"original"` |
| 仅插帧 | `"original"` | `"60"` |
| 超分 + 插帧 | `"1080p"` or `"2k"` | `"60"` |

### 5 步调用顺序
1. `GET /video-enhancements/capabilities` → verify `settings.enabled` and `workerOnline === true`.
2. `POST /video-enhancements/sources` (`multipart/form-data`, field `video`) → returns `source.id` (skip if enhancing an existing H3 generated video; just omit `sourceKind` and pass the generation job ID as `sourceJobId`).
3. `POST /video-enhancements/quote` → JSON `{ sourceKind: "upload", sourceJobId, resolution, fps }` → returns `quote.key` and `quote.totalCredits`.
4. `POST /video-enhancements` → JSON `{ ...selection, quoteKey: quote.key, idempotencyKey: "<uuid>" }` → returns `201 { job }`.
5. Poll `GET /video-enhancements?sourceKind=upload` (or `?sourceJobId=<genJobId>`, returns latest 30 jobs) until `status === "succeeded"`, then call `GET /video-enhancements/{id}/playback` → `{ url: "/api/video-enhancements/{id}/media?token=..." }` and download `https://h3.zhongbiao.cloud${url}` (supports single HTTP `Range: bytes=start-end`).

---

## 3. Webhook 回调与 HMAC-SHA256 验签

Supported events: `*`, `video.queued`, `video.running`, `video.succeeded`, `video.failed`, `video.cancelled`, `video.timed_out`.

**Delivery Headers**:
- `User-Agent: H3-Studio-Webhooks/1.0`
- `X-H3-Event`: e.g. `video.succeeded`
- `X-H3-Delivery`: event UUID
- `X-H3-Signature`: `t=<unix_seconds>,v1=<hex_hmac_sha256>`

**Payload Format**:
```json
{
  "id": "event-uuid",
  "type": "video.succeeded",
  "createdAt": "2026-12-07T04:00:00.000Z",
  "data": { "jobId": "..." }
}
```

**Signature Verification (Python)**:
```python
import hashlib, hmac, time

def verify_h3_webhook(raw_body: bytes, sig_header: str, secret: str, max_age_sec: int = 300) -> bool:
    parts = dict(item.split("=", 1) for item in sig_header.split(",") if "=" in item)
    ts, v1 = parts.get("t", ""), parts.get("v1", "")
    if not ts.isdigit() or abs(time.time() - int(ts)) > max_age_sec:
        return False
    expected = hmac.new(secret.encode(), f"{ts}.".encode() + raw_body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, v1)
```

Failed deliveries retry up to 6 attempts with exponential backoff (capped at 60 minutes).

---

## 4. 错误码速查表

| HTTP | Code | Meaning & Action |
| --- | --- | --- |
| `400` | `INVALID_INPUT` / `QUALITY_STEPS_CONFLICT` | Fix invalid parameter types or conflicting `qualityMode` + `steps` |
| `400` | `FAST_MODE_REFERENCE_VIDEO_NOT_SUPPORTED` / `TURBO_REFERENCE_VIDEO_NOT_SUPPORTED` | Switch `qualityMode` to `high` or `ultra` when uploading reference videos |
| `400` | `END_FRAME_REQUIRES_START_FRAME` / `REFERENCE_MEDIA_CONFLICT_WITH_KEYFRAMES` | Do not send `endFrame` alone or mix keyframes with references |
| `401` | Unauthorized / `MEDIA_TOKEN_EXPIRED` | Check Bearer key or re-request `/playback` for a fresh signed URL |
| `402` | `INSUFFICIENT_CREDITS` | Top up credits before retrying |
| `403` | `API_SCOPE_REQUIRED` | Use an API key with `videos:write` (or `videos:read`) |
| `404` | `JOB_NOT_FOUND` / `VIDEO_NOT_FOUND` | Job does not exist or belongs to another account |
| `409` | `PRICE_CHANGED` / `QUALITY_SETTINGS_CHANGED` | Re-run quote endpoint and re-submit with fresh keys |
| `409` | `JOB_NOT_CANCELLABLE` / `ALREADY_PROCESSING` | Job already started processing and cannot be cancelled |
| `413` | `UPLOAD_TOTAL_TOO_LARGE` / `VIDEO_TOO_LARGE` | Reduce media file size per `/videos/upload-policy` or 64 MiB limit |
| `422` | `UNSUPPORTED_GENERATION_PROFILE` / `JOB_INPUT_BUDGET_EXCEEDED` | Check `/videos/capabilities` enabled profiles or trim reference video seconds |
| `429` | `ENHANCEMENT_QUEUE_FULL` / `UPLOAD_LIMIT` | Wait for active enhancements (< 3) or upload window to clear |
| `503` | `MODEL_SERVICE_UNAVAILABLE` / `WORKER_OFFLINE` / `REF2VA_UNAVAILABLE` | Upstream service temporarily offline; retry later |

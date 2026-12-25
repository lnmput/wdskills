"""Reserve one image request before calling the image tool. No network access."""
import argparse
import fcntl
import json
import hashlib
import math
from pathlib import Path

def ceiling(seconds):
    if not 0 < seconds <= 180:
        raise ValueError("时长应在 0–180 秒之间且大于零")
    return 1 + min(22, math.ceil(seconds / 7.5))

def outstanding(data):
    return next((r for r in data['requests'] if r.get('state') not in ('pass','excluded')), None)

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("ledger", type=Path)
    sub = parser.add_subparsers(dest="op", required=True)
    init = sub.add_parser("init")
    init.add_argument("seconds", type=float)
    init.add_argument("plan", type=int)
    init.add_argument("--used", type=int, default=0)
    reserve = sub.add_parser("reserve")
    reserve.add_argument("purpose")
    reserve.add_argument("--count", type=int, default=1)
    reserve.add_argument("--reference", help="复杂动作的实拍参考来源与关键接触点")
    reserve.add_argument("--parallel", action="store_true", help="锚点通过后允许与无冲突待检项并行登记")
    review = sub.add_parser("review")
    review.add_argument("result", choices=["pass","fail","excluded"])
    review.add_argument("note", help="放大位置、观察结果，或弃用原因及替代方案")
    review.add_argument("--image", type=Path, help="相对本期目录的图像路径")
    review.add_argument("--index", type=int, help="并行登记时指定待检记录编号（从 1 开始）")
    sub.add_parser("status")
    args = parser.parse_args()
    with args.ledger.with_suffix(".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if args.op == "init":
            limit = ceiling(args.seconds)
            if args.ledger.exists() or not 0 <= args.plan <= limit or args.used < 0:
                parser.error(f"已有账本或计划无效，默认上限 {limit}，禁止重置")
            data = dict(seconds=args.seconds, plan=args.plan, used=args.used, requests=[])
        else:
            data = json.loads(args.ledger.read_text())
            item = outstanding(data)
            if args.op == "review":
                if args.index is not None:
                    if not 1 <= args.index <= len(data["requests"]):
                        parser.error(f"无效记录编号：{args.index}")
                    target = data["requests"][args.index - 1]
                    if target.get("state") in ("pass", "excluded"):
                        parser.error(f"记录 #{args.index} 已完成复核：{target.get('state')}")
                    item = target
                if not item or not args.note.strip():
                    parser.error("没有待检项或未填写具体记录")
                if item.get("state") == "fail" and args.result != "excluded":
                    parser.error("不合格原图仅可弃用，重画需另登记")
                if args.image:
                    root = args.ledger.resolve().parent
                    image = (root / args.image).resolve()
                    if root not in image.parents or not image.is_file() or image.suffix.lower() not in ('.jpg','.jpeg','.png','.webp') or not image.stat().st_size:
                        parser.error("请提供本期实际图片")
                    if item.get('sha256') and item['sha256'] != digest(image):
                        parser.error("不能替换待弃用图片")
                    item.update(image=str(image.relative_to(root)), sha256=digest(image))
                if args.result != "excluded" and not item.get('image'):
                    parser.error("复核须指定 --image")
                item.setdefault("history", []).append(dict(result=args.result,note=args.note))
                item["state"] = args.result
            if args.op == "reserve":
                failed = next((r for r in data['requests'] if r.get('state') == 'fail'), None)
                if failed:
                    parser.error("存在待弃用不合格图：" + failed['purpose'])
                if args.parallel and not any(r.get('state') == 'pass' for r in data['requests']):
                    parser.error("请先串行登记并通过首张锚点图")
                if item and not args.parallel:
                    parser.error("上一张尚未通过或明确弃用：" + item['purpose'])
                from episode import voice
                try:
                    voice(args.ledger.resolve().parent)
                except Exception as exc:
                    parser.error(f"无法放行绘图：{exc}")
                if args.count != 1 or not args.purpose.strip() or data["used"] + args.count > data["plan"]:
                    parser.error("无效或超出已审预算，停止绘图")
                data["used"] += args.count
                data["requests"].append(dict(purpose=args.purpose, count=1, state="pending", reference=args.reference))
        if args.op != "status":
            tmp = args.ledger.with_suffix(".tmp")
            tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2))
            tmp.replace(args.ledger)
        pending_items = [(idx, r) for idx, r in enumerate(data["requests"], 1) if r.get("state") not in ("pass", "excluded")]
        for idx, pending in pending_items:
            print(f"待处理 #{idx}", pending["purpose"], pending.get("state", "旧账未检"))
        print(f"已占用 {data['used']} / 已审 {data['plan']}，剩余 {max(0,data['plan']-data['used'])}")

if __name__ == "__main__":
    main()

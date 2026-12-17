"""Reserve one image request before calling the image tool. No network access."""
import argparse
import fcntl
import json
import math
from pathlib import Path

def ceiling(seconds):
    if not 0 < seconds <= 180:
        raise ValueError("时长应在 0–180 秒之间且大于零")
    return 1 + min(22, math.ceil(seconds / 7.5))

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
            if args.op == "reserve":
                from episode import voice
                try:
                    voice(args.ledger.resolve().parent)
                except Exception as exc:
                    parser.error(f"无法放行绘图：{exc}")
                if args.count < 1 or not args.purpose.strip() or data["used"] + args.count > data["plan"]:
                    parser.error("无效或超出已审预算，停止绘图")
                data["used"] += args.count
                data["requests"].append(dict(purpose=args.purpose, count=args.count))
        if args.op != "status":
            tmp = args.ledger.with_suffix(".tmp")
            tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2))
            tmp.replace(args.ledger)
        print(f"已占用 {data['used']} / 已审 {data['plan']}，剩余 {max(0,data['plan']-data['used'])}")

if __name__ == "__main__":
    main()

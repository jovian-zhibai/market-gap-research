#!/usr/bin/env python3
"""痛点台账：跨轮保存证据、算分、查复发、导出报告。

用法：
  pain_ledger.py add --db pains.json --quote "原话" --url "https://..." \
      --date 2026-11-20 --source "G2 差评" --segment "财务/50人以下公司/月末对账" \
      --freq 4 --intensity 4 --wtp 5 --reach 3 --build 4 [--note "备注"]
  pain_ledger.py list --db pains.json [--min-score 18]
  pain_ledger.py stats --db pains.json [--min-count 2]
  pain_ledger.py export --db pains.json [--out pains.md] [--min-score 18]

分数由五维相加得出（满分 25），不手工输入总分，避免自欺。
"""

import argparse
import json
import os
import re
import sys
from datetime import date

DIMS = ("freq", "intensity", "wtp", "reach", "build")
DIM_LABELS = {
    "freq": "频次",
    "intensity": "强度",
    "wtp": "付费意愿",
    "reach": "可达性",
    "build": "可建性",
}


def norm(text):
    return re.sub(r"[^\w\u4e00-\u9fff]+", "", (text or "").lower())


def load(db_path):
    if not os.path.exists(db_path):
        return {"items": []}
    with open(db_path, "r", encoding="utf-8") as f:
        try:
            data = json.load(f)
        except json.JSONDecodeError:
            sys.exit(f"台账文件不是合法 JSON：{db_path}")
    if not isinstance(data, dict) or "items" not in data:
        sys.exit(f"台账结构异常，缺少 items 字段：{db_path}")
    return data


def save(db_path, data):
    parent = os.path.dirname(os.path.abspath(db_path))
    os.makedirs(parent, exist_ok=True)
    with open(db_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def valid_date(s):
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def cmd_add(args):
    for dim in DIMS:
        value = getattr(args, dim)
        if value is None or not 1 <= value <= 5:
            sys.exit(f"--{dim} 必须是 1-5 的整数，当前为 {value}")
    if not valid_date(args.date):
        sys.exit(f"--date 必须为 YYYY-MM-DD，当前为 {args.date}")
    if not re.match(r"https?://", args.url or ""):
        sys.exit("--url 必须是可打开的 http/https 链接（证据必须可核验）")

    data = load(args.db)
    key_quote, key_url = norm(args.quote), norm(args.url)
    for item in data["items"]:
        if norm(item["quote"]) == key_quote or norm(item["url"]) == key_url:
            sys.exit(f"证据重复，已存在条目 #{item['id']}：{item['quote'][:40]}")

    score = sum(getattr(args, dim) for dim in DIMS)
    item = {
        "id": (max((i["id"] for i in data["items"]), default=0) + 1),
        "created": date.today().isoformat(),
        "quote": args.quote,
        "url": args.url,
        "date": args.date,
        "source": args.source,
        "segment": args.segment,
        "note": args.note or "",
        "scores": {dim: getattr(args, dim) for dim in DIMS},
        "score": score,
    }
    data["items"].append(item)
    save(args.db, data)

    verdict = "保留" if score >= 18 else "淘汰（低于 18 分）"
    print(f"已记录 #{item['id']}　总分 {score}/25　{verdict}")
    if score < 18:
        weakest = min(DIMS, key=lambda d: item["scores"][d])
        print(f"最弱维度：{DIM_LABELS[weakest]}（{item['scores'][weakest]}）")


def cmd_list(args):
    data = load(args.db)
    items = [i for i in data["items"] if i["score"] >= args.min_score]
    items.sort(key=lambda i: (-i["score"], i["date"]))
    if not items:
        print(f"没有分数 ≥ {args.min_score} 的条目。")
        return
    print(f"{'ID':<4}{'分数':<6}{'日期':<12}{'来源':<16}原话")
    print("-" * 96)
    for i in items:
        quote = i["quote"].replace("\n", " ")[:48]
        print(f"{i['id']:<4}{i['score']:<6}{i['date']:<12}{i['source'][:14]:<16}{quote}")
    print(f"\n共 {len(items)} 条（数据库中 {len(data['items'])} 条）")


def cmd_stats(args):
    data = load(args.db)
    if not data["items"]:
        print("台账为空。")
        return

    groups = {}
    for item in data["items"]:
        groups.setdefault(item["segment"], []).append(item)

    print("按痛点场景聚合（同一 segment 出现次数越多，越可能是真需求）：\n")
    rows = sorted(groups.items(), key=lambda kv: (-len(kv[1]), -max(i["score"] for i in kv[1])))
    for segment, items in rows:
        if len(items) < args.min_count:
            continue
        top = max(items, key=lambda i: i["score"])
        avg = sum(i["score"] for i in items) / len(items)
        flag = " ← 跨轮复发" if len({i["created"] for i in items}) > 1 else ""
        print(f"[{len(items)} 条] {segment}")
        print(f"   最高分 {top['score']}　均分 {avg:.1f}　来源：{', '.join(sorted({i['source'] for i in items}))}{flag}")
        print(f"   代表原话：{top['quote'][:60]}…\n")

    total = len(data["items"])
    keep = sum(1 for i in data["items"] if i["score"] >= 18)
    print(f"合计 {total} 条证据，其中 {keep} 条达到 18 分门槛（{keep * 100 // total}%）。")


def cmd_export(args):
    data = load(args.db)
    items = sorted(
        [i for i in data["items"] if i["score"] >= args.min_score],
        key=lambda i: (-i["score"], i["date"]),
    )
    lines = [
        "# 痛点台账",
        "",
        f"导出时间：{date.today().isoformat()}　门槛：{args.min_score} 分",
        "",
        f"共 {len(items)} 条（库内总计 {len(data['items'])} 条）",
        "",
        "| ID | 分数 | 日期 | 来源 | 场景 | 原话 | 链接 |",
        "|---|---|---|---|---|---|---|",
    ]
    for i in items:
        quote = i["quote"].replace("|", "\\|").replace("\n", " ")
        seg = i["segment"].replace("|", "\\|")
        lines.append(
            f"| {i['id']} | {i['score']}/25 | {i['date']} | {i['source']} | {seg} | {quote} | [原文]({i['url']}) |"
        )
    content = "\n".join(lines) + "\n"
    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"已导出 {len(items)} 条到 {args.out}")
    else:
        print(content)


def main():
    parser = argparse.ArgumentParser(description="痛点台账")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_add = sub.add_parser("add", help="新增一条证据")
    p_add.add_argument("--db", required=True)
    p_add.add_argument("--quote", required=True, help="原文照抄，不改写")
    p_add.add_argument("--url", required=True, help="可打开的原始链接")
    p_add.add_argument("--date", required=True, help="发帖/评论日期 YYYY-MM-DD")
    p_add.add_argument("--source", required=True, help="平台+页面，如 G2 差评")
    p_add.add_argument("--segment", required=True, help="谁，在什么场景下")
    for dim in DIMS:
        p_add.add_argument(f"--{dim}", type=int, required=True, help=f"{DIM_LABELS[dim]} 1-5")
    p_add.add_argument("--note", default="")
    p_add.set_defaults(func=cmd_add)

    p_list = sub.add_parser("list", help="列出达到门槛的证据")
    p_list.add_argument("--db", required=True)
    p_list.add_argument("--min-score", type=int, default=18)
    p_list.set_defaults(func=cmd_list)

    p_stats = sub.add_parser("stats", help="按场景聚合，看复发")
    p_stats.add_argument("--db", required=True)
    p_stats.add_argument("--min-count", type=int, default=2)
    p_stats.set_defaults(func=cmd_stats)

    p_export = sub.add_parser("export", help="导出 Markdown 表")
    p_export.add_argument("--db", required=True)
    p_export.add_argument("--out", default="")
    p_export.add_argument("--min-score", type=int, default=18)
    p_export.set_defaults(func=cmd_export)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()

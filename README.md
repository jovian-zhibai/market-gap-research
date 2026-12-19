# market-gap-research

**从真实抱怨与付费证据出发，找出"有人骂、有人付钱、现有方案不对症"的市场缺口，产出一个能本周验证的方向。**

A research discipline for finding underserved market gaps — evidence-first, one direction at a time.

## 它解决什么问题

大多数"找创业点子"的流程产出的是听起来聪明、但无法验证的想法。这个 skill 反过来：

- **"没人知道" ≈ "没人要"** — 无人涉足通常是坟场，不是蓝海。判定标准是"现有方案都不对症"，不是"没有竞争者"。
- **证据强度 > 点子数量** — 一个带 3 条真实原话链接的方向，胜过 3 个漂亮但无据的方向。
- **找是廉价的，卖是瓶颈** — 产出必须收敛到一个本周能执行的动作，而不是一份报告。

## 何时触发

市场调研 / 找创业点子 / 找副业方向 / 验证产品想法 / 竞品痛点分析 / 某行业还有什么没人管的需求 / 选题 / gap analysis / startup idea validation / 有没有人愿意为某功能付费。

## 结构

```
.
├── SKILL.md                          # 主流程：intake → 钱地图 → 挖痛 → 对缝 → 打分 → 验证
├── references/
│   ├── pain-sources.md               # 来源分级、检索句式、证据采集字段
│   └── scoring-and-output.md         # 25 分五维打分、方向卡片模板、否决规则、自欺清单
└── scripts/
    └── pain_ledger.py                # 痛点台账：算分、去重、按场景聚合、导出 Markdown
```

## 用法

先问 4 个问题（领域、资源与渠道、时间预算、B/C 与禁区），再跑三阶段。证据即时落台账：

```bash
python3 scripts/pain_ledger.py add --db market-research/pains.json \
  --quote "原话，照抄不改写" --url "https://..." --date 2026-11-20 \
  --source "G2 差评" --segment "谁/什么场景" \
  --freq 4 --intensity 4 --wtp 5 --reach 3 --build 4

python3 scripts/pain_ledger.py list  --db market-research/pains.json   # 列出达到 18 分门槛的证据
python3 scripts/pain_ledger.py stats  --db market-research/pains.json   # 看哪些痛点在复发
python3 scripts/pain_ledger.py export --db market-research/pains.json --out pains.md
```

分数由五维相加（频次 / 强度 / 付费意愿 / 可达性 / 可建性），满分 25，**18 分以下直接淘汰，不挽救**。

## 输出物

- `market-map.md` — 钱地图：玩家、真实报价、谁在涨谁在死、最肥的矛盾点
- `pains.json / pains.md` — 痛点台账，每条带原话、链接、日期、来源
- `ideas.md` — 方向卡片（含"什么会杀死这个方向"）+ 否决区
- 一个本周验证动作，具体到该发出的第一条消息

## 安装

把整个目录放进你的 agent skill 目录即可：

```bash
cp -R market-gap-research ~/.doubao/agent_mode/workspace/.user_skills/
```

## 已知边界

- Reddit / X / 小红书 / 抖音抓取不稳，不作主力证据源；拿不到就写"未覆盖来源"，不硬凑。
- 不承诺收益，不替代执行。方向的价值只由真实付费验证。

## License

MIT

---

> 本行由 RevHive 端到端验证 PR 添加，验证完成后关闭本 PR。

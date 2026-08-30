# venture-research

> 一个 [Claude Code](https://claude.com/claude-code) Skill:把「这个生意能不能做」变成**可辩护的结论**,再变成**可执行的方案**。

**English:** A Claude Code skill for business feasibility research. It encodes a three-stage
method — research → falsify-first verdict → execution plan — plus a single-file HTML report
template with Chart.js and a validator. Written in Chinese; the method itself is language-agnostic.

---

## 它解决什么问题

大多数调研报告的结局是"市场潜力巨大,建议谨慎推进"——对任何项目都成立,所以不含信息。

这个 skill 的核心信念:**调研的价值不在于收集了多少信息,而在于能否用少数几个关键数字杀死错误方向。**

有用的结论长这样:

> A 方向不成立——普通产品门到门物流 USD 141–260/吨,出厂价 USD 100–170/吨,**物流占货值 154–222%**。
> 但同样的物流费对高值品只占 19–35%,所以结论不是"不能出口",而是**"出厂价 > USD 800/吨的品类才能出口"**。

## 三个阶段

| 阶段 | 做什么 | 关键动作 |
|---|---|---|
| **一 · 调研** | 收集事实 | 并行成批检索 · 中英文分工 · 九类必查事实 · 每个数字带单位/日期/来源 |
| **二 · 判断** | 下结论 | **证伪优先** · 三个杀手测试 · 分拆子问题 · **把"不成立"转成阈值** |
| **三 · 落地** | 变成方案 | 仅在方向确定后 · RACI 分工 · 带数字的 Gate · 30 天清单 · 待拍板表 |

用户往往只说"帮我调研一下",但真正想要的是阶段二。**永远走到阶段二。**

## 三个杀手测试

1. **单位经济学** — 把成本换算成**占货值百分比**而不是绝对值。
   "运费 200 美元"听不出问题,"运费占货值 180%"没有辩解空间
2. **贸易数据反查** — 行业报告说市场多大,就去查该品类**实际的跨境贸易额**。
   差一个数量级 → 这是区域品类不是全球品类
3. **时间与现金消耗** — 很多项目不是不赚钱,是等不到赚钱那天

## 最容易被忽略的一轮检索

**近期政策变动。** 政策处于变动期时,按旧规则设计的整个方案会全盘作废。

一次实战中专门搜这一轮查到三条:政府采购新法把"挂靠"定为刑事犯罪、
外籍就业准证薪资门槛翻倍、建材强制认证目录扩容。
没有一条会出现在常规的"市场规模""竞争格局"检索里,但每一条都足以让方案失效。

## 内容

```
venture-research/
├── SKILL.md                      主流程(三阶段 + 常见失误)
├── references/
│   ├── research-method.md        检索策略 · 九类事实话术 · 数据源分级
│   ├── verdict-framework.md      证伪优先 · 杀手测试 · 阈值化 · 置信度标注
│   ├── execution-plan.md         十四章骨架 · RACI · Gate · 30天清单 · 待拍板表
│   └── html-report.md            HTML 规范 · 组件清单 · 图表选型 · 校验流程
├── assets/
│   └── report-template.html      可直接改的骨架(完整 CSS + 全组件 + Chart.js 配置)
└── scripts/
    ├── validate_report.py        标签配对 / 锚点 / canvas-JS 匹配 / JS 语法 / 信息密度
    └── upload_static.sh          FTP 上传(凭据走钥匙串,不硬编码)
```

## 安装

```bash
git clone https://github.com/<your-account>/venture-research.git ~/.claude/skills/venture-research
```

放进 `~/.claude/skills/` 后 Claude Code 会自动加载。项目级可放 `.claude/skills/`。

## 使用

正常提问即可,skill 会自动触发:

- 「帮我调研一下越南电子代工市场,我想去建个厂」
- 「在马来西亚生产再出口欧盟有没有优势」
- 「这个方向确定了,做一份投资建厂的详细落地执行方案」

也可以只用其中一部分:

```bash
# 校验写好的 HTML 报告
python3 ~/.claude/skills/venture-research/scripts/validate_report.py report.html

# 上传
HOST=example.com ~/.claude/skills/venture-research/scripts/upload_static.sh \
  report.html:/research/index.html
```

## 交付物长什么样

单文件 HTML,Chart.js 图表 + 密集数据表 + 来源清单。
密度基准:调研报告 ≥6 图 / ≥10 表 / ≥20 来源;执行方案 ≥3 图(含甘特)/ ≥15 表。

结论块用配色区分语义:🟢 成立 / 🔴 不成立 / 🟡 有条件成立。
不确定项**转成 30 天清单里的确认动作**,而不是转成模糊措辞。

## 免责

本 skill 生成的是商业分析,不构成投资、法律或税务建议。
涉及法规、股权架构、税务安排的结论必须由当地执业专业人士出具正式意见。

## License

MIT

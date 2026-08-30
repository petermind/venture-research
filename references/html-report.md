# 单文件 HTML 报告规范

## 目录
- [为什么是 HTML](#为什么是-html)
- [文件与依赖](#文件与依赖)
- [组件清单](#组件清单)
- [图表选型](#图表选型)
- [信息密度基准](#信息密度基准)
- [多文档互链](#多文档互链)
- [校验流程](#校验流程)
- [上传与线上实测](#上传与线上实测)

---

## 为什么是 HTML

这类报告的信息密度体现在**数据表和图表**上。
Markdown 表格超过 5 列就不可读,也画不了甘特图和堆叠柱状图。
Word/PDF 需要额外工具且不便分享。

单文件 HTML:双击即开、可上传任意静态托管、可发链接、手机能看、不需要构建。

例外:用户明确要 Word/PDF/Markdown 时照办(此时用对应的 docx/pdf skill)。

## 文件与依赖

- **单个 .html 文件**,CSS 全部内联在 `<style>` 里
- **Chart.js 走 CDN**:`https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.0/chart.umd.min.js`
- 不引入其他外部资源。字体用系统字体栈
- 中文正文字体栈:`"Microsoft YaHei","PingFang SC","Hiragino Sans GB","Helvetica Neue",Arial,sans-serif`
- 必须有 `<meta name="viewport">` 与移动端断点(`@media(max-width:880px)`)

**如果目标网络可能屏蔽 CDN**(部分企业内网、部分地区),
把 Chart.js 内联进文件,或改用纯 CSS/SVG 图表。上传后实测时会发现这个问题。

## 组件清单

`assets/report-template.html` 里有全部组件的可用实现。核心几个:

| 组件 | class | 用途 |
|---|---|---|
| 结论块 | `.verdict` / `.verdict.warn` / `.verdict.amber` | 绿=成立 / 红=不成立 / 黄=有条件。**每章至多一个** |
| 红线块 | `.redline` | 合规风险、致命约束。用得越少越有力 |
| KPI 卡组 | `.kpis > .kpi` | 章节开头放 3–4 个关键数字 |
| 数据表 | `table` | 主力载体。`td.num` 右对齐数字 |
| 状态标签 | `.tag-ok` / `.tag-no` / `.tag-mid` | 表格里的 成立/不成立/有条件 |
| 责任方标签 | `.who.w-d` / `.w-t` / `.w-b` | RACI 表里区分责任方 |
| 图表容器 | `.chartbox > .ct + .cs + .chartwrap > canvas` | 标题 + **读图提示** + 画布 |
| 时间轴 | `.timeline > .tl` | 分阶段路线图 |
| Gate 块 | `.gate` | 阶段末的决策门槛 |
| 漏斗 | `.funnel > .f.f1/.f2/.f3` | 三层结构(如营销漏斗) |
| 勾选清单 | `ul.chk` | 30 天行动清单 |
| 卡片 | `.card` / `.cols` / `.cols3` | 并列对比 |
| 导航条 | `.docnav` | 多文档互链 |
| 免责块 | `.disc` | 结尾的口径与免责说明 |

**用法纪律:**
- `.verdict` 每章至多一个。到处都是重点等于没有重点
- `.redline` 全文控制在 3–5 个
- 每张图表**必须**有 `.cs` 读图提示,一句话说明图在讲什么。
  不要让读者自己猜"这根柱子高说明好还是坏"

## 图表选型

| 要表达 | 图型 | 注意 |
|---|---|---|
| 结构占比随时间变化 | 堆叠柱状 (`stacked: true`) | 纵轴到 100%,标 `%` |
| 两个量纲对比 | 柱 + 折线双数据集 | 柱=预算/成本,折线=产出/回报 |
| 排序比较 | 横向柱 (`indexAxis:'y'`) | 类目多时用横向,标签才放得下 |
| 时间窗口 | 浮动横向柱 `data:[[起,止]]` | **甘特图的实现方式** |
| 正负对比 | 柱 + 条件着色 | `backgroundColor: c => c.raw<0 ? RED : GREEN` |
| 双轴 | `y` + `y1` | 谨慎使用,容易误导 |

**配色**(全文统一):
```js
const NAVY='#1F3A5F', NAVY2='#2C5282', ACCENT='#C0392B',
      GREEN='#1E7A46', AMBER='#B7791F', TEAL='#2C7A7B', GREY='#A0AEC0';
```
红=负面/不成立,绿=正面/成立,黄=有条件,灰=对照组。**不要为了好看破坏这个语义。**

甘特图的实现(Chart.js 没有原生甘特,用浮动横向柱):
```js
const TASKS=[['任务名', 起始月, 结束月, 颜色], ...];
new Chart(ctx,{type:'bar',
  data:{labels:TASKS.map(t=>t[0]),
    datasets:[{data:TASKS.map(t=>[t[1],t[2]]), backgroundColor:TASKS.map(t=>t[3])}]},
  options:{indexAxis:'y', plugins:{legend:{display:false},
    tooltip:{callbacks:{label:c=>' 第 '+c.raw[0]+' – '+c.raw[1]+' 个月'}}}}});
```

## 信息密度基准

一份合格的调研报告:**≥ 6 张图、≥ 10 张表、≥ 20 项来源**。
执行方案:**≥ 3 张图(含甘特)、≥ 15 张表**。

低于这个密度,通常说明调研深度不够,而不是"写得简洁"。

反过来,**不要用长段落填充**。能放进表格的信息就放进表格。
读者扫表格的速度是读段落的 5 倍。

## 多文档互链

调研报告和执行方案是两份文档时,在两份的顶部都加 `.docnav` 导航条:

```html
<div class="docnav">
  <span>本项目文档:</span>
  <a href="https://.../report/" class="on">① 市场与可行性调研</a>
  <a href="https://.../plan/">② 投资落地执行方案</a>
</div>
```

**跨目录时用绝对 URL**,相对路径会断。当前页加 `class="on"` 高亮。

## 校验流程

写完必须跑校验,不要凭感觉认为没问题:

```bash
python3 ~/.claude/skills/venture-research/scripts/validate_report.py 报告.html
```

检查项:
1. HTML 标签配对(`section`/`table`/`div`/`script`/`canvas` 等)
2. 锚点有效性(`href="#x"` 是否存在对应 `id="x"`)
3. **canvas id 与 JS `getElementById` 的匹配**(最常见的错误:改了 id 忘了改另一处)
4. JS 语法(有 node 时用 `node --check`)
5. CDN 依赖列表
6. 中文字符统计与文件大小

## 上传与线上实测

上传成功 ≠ 页面正常。**必须实测。**

```bash
curl -sS -o /dev/null -w "status=%{http_code} size=%{size_download}\n" <URL>
```

然后用浏览器打开真实 URL,执行 JS 检查每个 canvas 是否真的画出了像素:

```js
['c1','c2','c3'].map(id=>{
  const c=document.getElementById(id);
  if(!c) return id+':MISSING';
  const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;
  let n=0; for(let i=3;i<d.length;i+=4000){ if(d[i]>0) n++; }
  return id+':'+c.width+'x'+c.height+' px='+n;
})
```

`px=0` 说明图表没渲染。常见原因:
- CDN 被目标网络屏蔽 → 内联 Chart.js
- JS 报错 → 看 console
- Chart.js 版本 API 变化 → 锁定版本号
- canvas id 不匹配 → 校验脚本会提前发现

FTP/SFTP 上传可用 `scripts/upload_static.sh`(凭据从 macOS 钥匙串或 `.netrc` 读取,
不硬编码在脚本里)。

#!/usr/bin/env python3
"""校验单文件 HTML 报告。

用法:
    python3 validate_report.py 报告.html [报告2.html ...]

检查:
  1. HTML 标签配对
  2. 锚点有效性(href="#x" 是否有对应 id="x")
  3. canvas id 与 JS getElementById 是否匹配   ← 最常见的错误
  4. JS 语法(有 node 时)
  5. 外部依赖清单
  6. 信息密度(图/表/来源数量)

退出码 0 = 通过,1 = 有错误。警告不影响退出码。
"""
import re
import subprocess
import sys
import tempfile
import os

PAIRED = ["section", "table", "thead", "tbody", "tr", "div", "script",
          "style", "header", "footer", "nav", "main", "canvas", "ul", "ol"]


def check(path):
    try:
        with open(path, encoding="utf-8") as fh:
            s = fh.read()
    except OSError as exc:
        print(f"  ✗ 无法读取:{exc}")
        return 1

    errors, warnings = [], []
    print(f"\n{'='*60}\n{path}\n{'='*60}")

    # 基本信息
    nbytes = len(s.encode("utf-8"))
    cjk = len(re.findall(r"[一-鿿]", s))
    print(f"  大小 {nbytes:,} 字节 · 中文字符 {cjk:,}")

    # 1. 标签配对
    bad = []
    for tag in PAIRED:
        o = len(re.findall(r"<%s[\s>]" % tag, s))
        c = len(re.findall(r"</%s>" % tag, s))
        if o != c:
            bad.append(f"{tag}: {o} 开 / {c} 闭")
    if bad:
        errors.append("标签不配对 — " + "; ".join(bad))
    else:
        print("  ✓ 标签配对")

    # 2. 锚点
    ids = set(re.findall(r'\bid="([^"]+)"', s))
    anchors = [a for a in re.findall(r'href="#([^"]+)"', s) if a]
    missing = sorted({a for a in anchors if a not in ids})
    if missing:
        errors.append("锚点无对应 id: " + ", ".join(missing))
    elif anchors:
        print(f"  ✓ 锚点 {len(anchors)} 个全部有效")

    # 3. canvas ↔ JS
    canvases = re.findall(r'<canvas[^>]*\bid="([^"]+)"', s)
    refs = re.findall(r"getElementById\(['\"]([^'\"]+)['\"]\)", s)
    chart_refs = [r for r in refs if r in canvases or r not in ids]
    orphan_canvas = [c for c in canvases if c not in refs]
    orphan_js = [r for r in chart_refs if r not in ids]
    if orphan_canvas:
        errors.append("canvas 无 JS 引用: " + ", ".join(orphan_canvas))
    if orphan_js:
        errors.append("JS 引用了不存在的 id: " + ", ".join(sorted(set(orphan_js))))
    if canvases and not orphan_canvas and not orphan_js:
        print(f"  ✓ canvas/JS 匹配({len(canvases)} 张图)")

    # 4. JS 语法
    blocks = re.findall(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", s, re.S)
    if blocks and shutil_which("node"):
        stub = ("const Chart=function(){};Chart.getChart=()=>({});"
                "Chart.defaults={font:{}};"
                "const document={getElementById:()=>({getContext:()=>({})})};\n")
        for i, blk in enumerate(blocks):
            if not blk.strip():
                continue
            with tempfile.NamedTemporaryFile("w", suffix=".js",
                                             delete=False, encoding="utf-8") as tf:
                tf.write(stub + blk)
                tmp = tf.name
            r = subprocess.run(["node", "--check", tmp],
                               capture_output=True, text=True)
            os.unlink(tmp)
            if r.returncode != 0:
                first = (r.stderr.strip().splitlines() or ["?"])[0]
                errors.append(f"script[{i}] 语法错误: {first}")
        if not any("语法错误" in e for e in errors):
            print(f"  ✓ JS 语法({len(blocks)} 段)")
    elif blocks:
        warnings.append("未安装 node,跳过 JS 语法检查")

    # 5. 外部依赖 —— 只看会阻塞渲染的 <script src> 与 <link href>
    blocking = re.findall(r'<(?:script|link)[^>]*(?:src|href)="(https?://[^"]+)"', s)
    hosts = sorted({re.sub(r"^https?://([^/]+).*", r"\1", u) for u in blocking})
    cites = len(re.findall(r'<a[^>]*href="https?://', s))
    if hosts:
        print(f"  · 渲染依赖:{', '.join(hosts)}  (正文外链 {cites} 条)")
        warnings.append("依赖外部 CDN — 目标网络若屏蔽需内联 Chart.js")
    else:
        print(f"  ✓ 无渲染依赖,完全自包含  (正文外链 {cites} 条)")

    # 6. 信息密度
    ntable = len(re.findall(r"<table[\s>]", s))
    nchart = len(canvases)
    nsrc = len(re.findall(r"<li[^>]*>", s.split('class="srcs"')[-1])) if 'class="srcs"' in s else 0
    print(f"  · 密度:{nchart} 图 / {ntable} 表" + (f" / {nsrc} 来源" if nsrc else ""))
    if nchart < 3:
        warnings.append(f"图表偏少({nchart} 张),通常调研报告 ≥6、执行方案 ≥3")
    if ntable < 8:
        warnings.append(f"表格偏少({ntable} 张),信息密度可能不足")

    # 7. 常见遗漏
    if "viewport" not in s:
        warnings.append("缺 viewport meta,手机端会错版")
    if "@media" not in s:
        warnings.append("无移动端断点")
    ncs = s.count('class="cs"')
    if nchart and ncs < nchart:
        warnings.append(f"有 {nchart} 张图但只有 {ncs} 条读图提示 — 每张图都应说明该看哪里")
    if "【替换】" in s or "TODO" in s:
        errors.append("仍有未替换的占位符(【替换】/TODO)")

    for w in warnings:
        print(f"  ⚠ {w}")
    for e in errors:
        print(f"  ✗ {e}")
    print("  " + ("✅ 通过" if not errors else f"❌ {len(errors)} 个错误"))
    return 1 if errors else 0


def shutil_which(cmd):
    import shutil
    return shutil.which(cmd)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    return max(check(p) for p in sys.argv[1:])


if __name__ == "__main__":
    sys.exit(main())

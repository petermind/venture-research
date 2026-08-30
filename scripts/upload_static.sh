#!/usr/bin/env bash
# 上传单文件 HTML 报告到静态托管(FTP/FTPS)。
#
# 凭据不硬编码:优先读 macOS 钥匙串,其次 ~/.netrc,最后交互输入。
#
# 用法:
#   ./upload_static.sh 本地文件:远程路径 [更多...]
#
# 例:
#   HOST=example.com ./upload_static.sh \
#     report.html:/plan/abc/index.html \
#     plan.html:/plan/xyz/index.html
#
# 环境变量:
#   HOST        必填,FTP 主机名或 IP
#   KEYCHAIN    可选,钥匙串条目名(默认 "$HOST FTP")
#   FTP_USER    可选,跳过钥匙串直接指定用户名
#   YES=1       跳过确认

set -uo pipefail

[ $# -eq 0 ] && { sed -n '2,20p' "$0" | sed 's/^# \{0,1\}//'; exit 2; }
: "${HOST:?请设置 HOST 环境变量}"
KEYCHAIN="${KEYCHAIN:-$HOST FTP}"

# ---------- 取凭据 ----------
USER_NAME="${FTP_USER:-}"; PASSWORD=""
if [ -z "$USER_NAME" ] && command -v security >/dev/null 2>&1; then
  PASSWORD=$(security find-generic-password -s "$KEYCHAIN" -w 2>/dev/null || true)
  USER_NAME=$(security find-generic-password -s "$KEYCHAIN" 2>/dev/null \
              | awk -F'"' '/"acct"/{print $4}' || true)
  [ -n "$PASSWORD" ] && echo "凭据来源:钥匙串「$KEYCHAIN」(用户 $USER_NAME)"
fi
if [ -z "$PASSWORD" ] && [ -f "$HOME/.netrc" ] && grep -q "$HOST" "$HOME/.netrc"; then
  echo "凭据来源:~/.netrc"
  NETRC="$HOME/.netrc"
fi
if [ -z "${NETRC:-}" ] && [ -z "$PASSWORD" ]; then
  read -r -p "FTP 用户名 ($HOST): " USER_NAME
  read -r -s -p "FTP 密码: " PASSWORD; echo
  echo "提示:存进钥匙串可免去每次输入 —"
  echo "  security add-generic-password -s \"$KEYCHAIN\" -a \"$USER_NAME\" -w"
fi
if [ -z "${NETRC:-}" ]; then
  NETRC=$(mktemp); trap 'rm -f "$NETRC"' EXIT
  printf 'machine %s login %s password %s\n' "$HOST" "$USER_NAME" "$PASSWORD" > "$NETRC"
  chmod 600 "$NETRC"
fi

# ---------- 预检 ----------
echo "============================================"
echo " 上传目标:$HOST"
missing=0
for pair in "$@"; do
  f="${pair%%:*}"; r="${pair#*:}"
  printf "   %-24s → %s\n" "$f" "$r"
  [ -f "$f" ] || { echo "   ✗ 缺少文件:$f"; missing=1; }
done
echo "============================================"
[ "$missing" = 1 ] && exit 1

if [ "${YES:-}" != "1" ] && [ -t 0 ]; then
  read -r -p "确认上传?(y/N): " GO
  case "$GO" in y|Y|yes|YES) ;; *) echo "已取消。"; exit 0;; esac
fi

# ---------- 上传 ----------
ok=0; fail=0
for pair in "$@"; do
  f="${pair%%:*}"; r="${pair#*:}"
  printf "  %-24s %6s  " "$f" "$(du -h "$f" | cut -f1)"
  if curl -sS --fail --ftp-create-dirs --ftp-pasv \
       --connect-timeout 20 --max-time 300 \
       -T "$f" "ftp://${HOST}${r}" --netrc-file "$NETRC" 2>/tmp/ftperr.$$; then
    echo "✓ 成功"; ok=$((ok+1))
  else
    echo "✗ 失败 — $(head -1 /tmp/ftperr.$$)"; fail=$((fail+1))
  fi
  rm -f /tmp/ftperr.$$
done
echo "--------------------------------------------"
echo "完成:成功 $ok 个,失败 $fail 个"
echo
echo "⚠ 上传成功不等于页面正常。请打开真实 URL,并在控制台执行:"
cat <<'JS'
  ['c1','c2'].map(id=>{const c=document.getElementById(id);
    if(!c)return id+':MISSING';
    const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;
    let n=0;for(let i=3;i<d.length;i+=4000){if(d[i]>0)n++;}
    return id+':px='+n;})
JS
echo "  返回 px=0 说明图表没渲染(CDN 被屏蔽 / JS 报错 / id 不匹配)。"
[ "$fail" -gt 0 ] && exit 1 || exit 0

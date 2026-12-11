#!/usr/bin/env bash
# ============================================================
#  520pro · CI-003 landing_gate 安装器（幂等 + --check）
#  ------------------------------------------------------------
#  职责：把 hooks/pre-push（源，已含 CI-003 接线段）装进
#        .git/hooks/pre-push，使 push 前对最新 DLV 单跑四件事机检
#        （单入库 / commit 可达 / 落点 contains / instr_sha 可达），rc!=0 拒推。
#  幂等：安装态是源钩的字节副本，重复装内容不变；--check 只校验不写。
#  标准：同 AppV2 018 / iAn 099——装法统一走本脚本，不在钩子内联判断。
# ============================================================
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
SRC="$ROOT/hooks/pre-push"
DST="$ROOT/.git/hooks/pre-push"
GATE="$ROOT/protocol/bin/landing_gate.py"
MARK="# >>> CI-003 landing_gate >>>"

usage() {
  echo "用法: bash protocol/bin/install_prepush.sh [--check]"
  echo "  （无参）  幂等安装：源钩 hooks/pre-push → .git/hooks/pre-push"
  echo "  --check   只校验：源钩含接线 + 安装态与源字节一致 + gate 存在"
}

# 校验安装态（不改文件）：源含标记、gate 在、安装态与源一致
check_install() {
  local ok=1
  [ -f "$SRC" ] && grep -qF "$MARK" "$SRC" 2>/dev/null || { echo "✗ 源钩 hooks/pre-push 缺 CI-003 接线段"; ok=0; }
  [ -f "$GATE" ] || { echo "✗ protocol/bin/landing_gate.py 缺失"; ok=0; }
  [ -f "$DST" ] || { echo "✗ .git/hooks/pre-push 未安装"; ok=0; }
  if [ -f "$SRC" ] && [ -f "$DST" ] && ! cmp -s "$SRC" "$DST"; then
    echo "✗ .git/hooks/pre-push 与源 hooks/pre-push 不一致（重装）"; ok=0
  fi
  return $((1-ok))
}

if [ "${1:-}" = "--check" ]; then
  if check_install; then echo "CI003-PREPUSH-CHECK=OK"; exit 0; else echo "CI003-PREPUSH-CHECK=FAIL"; exit 1; fi
fi
if [ "${1:-}" = "-h" ] || [ "${1:-}" = "--help" ]; then usage; exit 0; fi

# 幂等安装：源 → 安装态（内容恒为源的字节副本）
[ -f "$SRC" ] || { echo "✗ 源钩 $SRC 不存在"; exit 3; }
grep -qF "$MARK" "$SRC" || { echo "✗ 源钩未含 CI-003 接线段，先改源钩"; exit 3; }
mkdir -p "$(dirname "$DST")"
cp -f "$SRC" "$DST" && chmod +x "$DST" || { echo "✗ 安装失败"; exit 3; }
if check_install; then
  echo "✓ CI-003 pre-push 已装（幂等，与源字节一致）：$DST"
  exit 0
else
  echo "✗ 安装后校验失败"; exit 3
fi

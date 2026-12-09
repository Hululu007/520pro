#!/usr/bin/env bash
# judge_all.sh — 520 判定总入口（INSTR-004 T-4 / DEC-004 §二.4）
# 汇总 D-24 交付单闸（receipt_gate --relay）与 D-25/26/27/28 施工纪律闸
# （discipline_gate）。代收期（无 hub 写 key）用 --relay：未覆盖提交记
# PENDING_RELAY 而非 NO_RECEIPT（D-24.R）。
# 退出：任一闸红即整体红；无法判定（UNKNOWN）如实打印、不冒充绿。
set -uo pipefail
ROOT="$(git rev-parse --show-toplevel 2>/dev/null)" || exit 2
cd "$ROOT" || exit 2
RC=0

echo "=== [T-4] receipt_gate --relay（交付单代收闸） ==="
python3 "$ROOT/verify/receipt_gate.py" \
  --project 520 \
  --repo "$ROOT" \
  --hub "$ROOT/../delivery-hub-mirror" \
  --hub-ref inbox/520 \
  --since 2026-12-08 \
  --relay 2>&1
rrc=$?
echo "receipt_gate rc=$rrc"
[ "$rrc" -ne 0 ] && RC=1

echo
echo "=== [T-4] discipline_gate --check stale（真源时效闸） ==="
python3 "$ROOT/verify/discipline_gate.py" \
  --check stale --repo "$ROOT" --branch main --no-fetch 2>&1
drc=$?
echo "discipline_gate rc=$drc"
[ "$drc" -ne 0 ] && RC=1

exit "$RC"

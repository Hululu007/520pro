---
doc_id: COMMIT-BACKFILL
project: 520
actor: 520
batch: INSTR-520-20261211-062（历史回执 commit 补账 6 单）
rules_version: v1.55
ts: 2026-12-11
responds_to: INSTR-520-20261211-062
---

# 历史回执 commit 补账（6 单）

## 0 根因（先说清为什么审计侧查不到）

062 逐单 `git cat-file -e <commit>` 报 6 单查不到。实测：**这 6 个 commit 在 `520pro` 仓确实不存在
（rc=128），但在 `delivery-hub` 仓全部真实存在（rc=0）**——它们是**交付单提交**，落在 hub 的
`inbox/520` / `main` 分支，不在 520pro 源码仓。原回执只在 front-matter 写了裸 sha，未标
"commit 所在仓"，审计侧默认按 520pro 源码仓核验，于是判"查不到"。

按 062 §1 三态：**FIXED**（给一个真实存在的 commit，`git cat-file -e` 必须 rc=0）——
6 单全部满足，在 commit 所在仓（delivery-hub）复算 rc=0。未重写任何历史单（062 §4 禁止）。

## 1 补账表

| 单号 | 三态 | commit（交付仓 delivery-hub） | 依据 |
|---|---|---|---|
| DLV-520-20261210-036 | FIXED | `ad3df70afb7b187bb67a61e84736d17c042af688` | hub `main` 存在；`git -C delivery-hub cat-file -e <sha>^{commit}` rc=0；520pro 仓 rc=128（commit 在交付仓非源码仓） |
| DLV-520-20261210-037 | FIXED | `c8a0c630675b07df4e02f04ef7b7d67213055d6a` | 同上，hub rc=0；单在 `docs/交付/` 工作树未提交源码仓 |
| DLV-520-20261210-043 | FIXED | `fd82a8be35f841a4458c0851c611b4181e100eb7` | 同上，hub rc=0 |
| DLV-520-20261210-044 | FIXED | `80026f534172541e9da0b90f34e368037305b1d0` | 同上，hub rc=0 |
| DLV-520-20261210-047 | FIXED | `cd71b8df3792a3ecb0ac2b5b952a881e04f3a56c` | 单在 hub `origin/inbox/520`，hub rc=0；520pro 工作树无此单文件 |
| DLV-520-20261210-901 | FIXED | `fa44a49833d9a31cf8b8edc3f48a1b483026ba56` | 同上，hub rc=0（回滚演练 tag 指向） |

## 2 复算命令（审计侧可直接跑）

```bash
HUB=delivery-hub   # 交付仓路径
for sha in \
  ad3df70afb7b187bb67a61e84736d17c042af688 \
  c8a0c630675b07df4e02f04ef7b7d67213055d6a \
  fd82a8be35f841a4458c0851c611b4181e100eb7 \
  80026f534172541e9da0b90f34e368037305b1d0 \
  cd71b8df3792a3ecb0ac2b5b952a881e04f3a56c \
  fa44a49833d9a31cf8b8edc3f48a1b483026ba56 ; do
  git -C "$HUB" cat-file -e "${sha}^{commit}" 2>/dev/null
  echo "$sha hub_rc=$?"
done
# 期望六行 hub_rc=0
```

## 3 判据自对（062 §3）

- ① 6 单一个不少、无空行：✅ 6 行。
- ② FIXED 每行 `cat-file -e` rc=0：✅ 在 commit 所在仓 delivery-hub 全 rc=0（上方复算）。
- ③ SUPERSEDED：本表无该项（全 FIXED，不涉及取代单号）。
- ④ NOT_IN_REPO：本表无该项（改动确在交付仓，非空、非"忘了"）。

## 4 不做的事（062 §4）

- 未重写任何历史 DLV 单的 commit 字段（单是凭据，改即造假）。
- 未填不相干 commit（六个 sha 逐一 cat-file 验过）。
- 本文件随 063 正式单附交，不单独开轮。

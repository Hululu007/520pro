# 520 常驻入口 · 开工契约

> 依据：INSTR-520-20261209-017 §三（首命令=拉令）、D-32.7 附（v1.17 开工词/查词表）、INSTR-520-20261210-019 §一/三/四/五（判据前置）。
> 落点：`AGENTS.md`（本仓根，随仓持久，不依赖沙箱家目录）。
> 路径用占位符 `<hub仓根>` / `<仓库根>`：运行时替换为本机实际仓根（可用 `git rev-parse --show-toplevel` 定位）。**不写死个人绝对路径**——`secret_scan --strict` 拒个人绝对路径入版本库（换机断链防护），与"命令写死绝对路径"冲突已登记在交付回执，不私自绕闸。

## 一 开工词（开工 / 施工 / 继续 / 接着干 / 开始）

**第一条命令就是拉令**——不思考、不读旧锚点、不建任务分工、不说"没有待办"：

```bash
HUB="<hub仓根>"   # 本机 hub 仓根，运行时替换
bash <(git -C "$HUB" show origin/main:protocol/bin/bootstrap.sh) 520
```

无仓时先按 D-35 clone，再跑上面这条。

拉令后**一行报三数**，不许写叙述：

```
hub main=<sha> ｜ 最新令=<INSTR-ID 或 DLV-ID> ｜ 自仓 HEAD=<sha>
```

**拉令失败处理顺序**（不许跳步，不许直接回"无可施工待办"）：

1. `git rev-parse` fatal → 判"无仓"，按 D-35 走 clone；
2. clone 成功但仍 fetch 失败 → 贴**错误原文**，最多重试 2 次；
3. 两次都失败 → 写 `UNKNOWN` 并停，不许猜待办。

## 二 开工第二条命令（019 §一 · 判据前置）

```bash
bash "$HUB"/protocol/bin/preflight.sh "<仓库根>/docs/交付/PROGRESS.json" <项ID> "<仓库根>"
```

preflight 会做：`cmd:` 判据真跑一次并打 `改前 rc`；`file:line` 判据直接打印那行代码；evidence 为空打 `NO_EVIDENCE`；该项已 PASS 劝你别开。**此刻还不许改代码。**

## 三 三行复述（019 §三 · 每次开工都发，三十秒）

```
做什么：<一句话>
算完的标准：<preflight 打出来的判据原文>
产物路径：docs/交付/logs/<DLV-ID>/
```

## 四 停手三条（019 §五）

同一判据连红 3 次停；15 分钟无命令产出停；同一错重试 2 次仍红 → `UNKNOWN` + 原文，停。

## 五 边界

只动自有仓与 `docs/交付/`；不改 `protocol/`；不改 `/etc/hosts`；不自发产物区文件。

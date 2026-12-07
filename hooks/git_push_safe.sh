#!/usr/bin/env bash
# git_push_safe.sh —— 退役薄壳（v0.8.92）：旧重试/退避/SSH443/终验逻辑整体移交
# ~/.codebuddy/push.sh（统一推闸 v2，520 与 iAn 共用同一份，禁各自改）。
# 保留本路径是为兼容既有调用（技能薄壳 / 文档引用），不再实现第二套推送逻辑（M1/M2）。
# 用法: bash hooks/git_push_safe.sh [remote] [branch] [--status]
# 退出码: 0=PASS 1=FAIL 2=UNKNOWN（与 push.sh 一致，三态不折叠）
set -u
exec bash "${HOME}/.codebuddy/push.sh" "$@"

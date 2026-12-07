#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""rule_wire.py — guard_cmd 规则接线（L3）检查器（总册【1】b /【2】）。

L3 定义：规则声明 S1（guard_cmd 声称拦截）必须真正注册到 hook 通道。
判据：settings.json 的 PreToolUse 下，Bash 与 Write|Edit 两个 matcher
      均存在 command 含 'guard_cmd' 的 hook → L3 ✓；否则 ✗。
环境变量 WIRE_SETTINGS 可覆盖 settings 路径（仅供反判据隔离测试；真实运行不设）。
输出 JSON 到 stdout，供收工闸/看板消费。
"""
import json
import os
import sys

NEED = {'Bash', 'Write|Edit'}


def load_settings(path=None):
    p = (path or os.environ.get('WIRE_SETTINGS')
         or os.path.join(os.path.expanduser('~'), '.codebuddy', 'settings.json'))
    with open(p, encoding='utf-8') as f:
        return p, json.load(f)


def find_registrations(settings):
    """返回 [(event, matcher, command)]，仅含 guard_cmd 的注册行。"""
    out = []
    for event, blocks in (settings.get('hooks') or {}).items():
        if not isinstance(blocks, list):
            continue
        for blk in blocks:
            matcher = blk.get('matcher', '') if isinstance(blk, dict) else ''
            for h in (blk.get('hooks') or []) if isinstance(blk, dict) else []:
                cmd = h.get('command', '') if isinstance(h, dict) else ''
                if 'guard_cmd' in str(cmd):
                    out.append((event, matcher, cmd))
    return out


def judge(path=None):
    p, s = load_settings(path)
    regs = find_registrations(s)
    matched = {m for (e, m, _) in regs if e == 'PreToolUse' and m in NEED}
    l3 = '✓' if NEED.issubset(matched) else '✗'
    return {
        'settings_path': p,
        'registrations': [{'event': e, 'matcher': m, 'command': c} for e, m, c in regs],
        'need': sorted(NEED),
        'matched': sorted(matched),
        'L3': l3,
        'verdict': 'WIRED' if l3 == '✓' else 'NOT_WIRED',
    }


if __name__ == '__main__':
    try:
        r = judge(sys.argv[1] if len(sys.argv) > 1 else None)
        print(json.dumps(r, ensure_ascii=False, indent=1))
        sys.exit(0 if r['L3'] == '✓' else 1)
    except Exception as e:
        print(json.dumps({'error': str(e), 'L3': '✗', 'verdict': 'CANNOT'}, ensure_ascii=False))
        sys.exit(2)

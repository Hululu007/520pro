#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# impl: B-20 S4   ← 闸C 版本三值：VERSION / ENV_ID(version+head) / BOOT_MANIFEST(version) 声明=实际
"""gate_version_triple.py — 闸C（总册 8.4 / P0-0d 拆两档）版本三值对齐判据。

两档（P0-0d 修"闸自废"）：
  档1（仓内必判，缺一即 CANNOT）：VERSION / ENV_ID.json(version+head) / MANIFEST.json(version)
       + ENV_ID.head 必须等于 tag `520/v<VERSION>`^{} 的提交（三者互指同一提交）。
  档2（跨仓单项 UNKNOWN，不整闸短路）：BOOT_MANIFEST.json(version/commit) 在 zhiyuan-app/boot/，
       缺失只记 unknowns 单项，不阻断档1 verdict。

P0-0d 修自废根因：旧版 BOOT 不可读 → 整闸 CANNOT → head/tag 永远没被核；且只核 head
"可 git 解析"，从不核 head 是否等于 tag^{}，故 ENV_ID.head 写旧值也绿。本版两者皆堵。

环境变量（隔离测试用）：
  GVT_VERSION / GVT_ENVID / GVT_MANIFEST / GVT_BOOT / GVT_REPO / GVT_TAG
退出码：0=绿(PASS) 1=红(BLOCK) 2=无法判定(CANNOT)
"""
import json
import os
import subprocess
import sys

ROOT = os.environ.get('GVT_REPO') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOT_DEFAULT = '/workspace/zhiyuan-app/boot/BOOT_MANIFEST.json'


def _p(key, default):
    return os.environ.get(key) or os.path.join(ROOT, default)


def _txt(p):
    try:
        return open(p, encoding='utf-8').read().strip().splitlines()[0]
    except (OSError, IndexError):
        return ''


def _json(p):
    try:
        return json.load(open(p, encoding='utf-8'))
    except Exception:
        return None


def _git(*args):
    r = subprocess.run(['git', '-C', ROOT, *args], capture_output=True, text=True)
    return r.returncode, r.stdout.strip(), r.stderr.strip()


def check():
    vp = _p('GVT_VERSION', 'VERSION')
    ep = _p('GVT_ENVID', 'ENV_ID.json')
    mp = _p('GVT_MANIFEST', 'MANIFEST.json')
    bp = os.environ.get('GVT_BOOT') or BOOT_DEFAULT

    fails, unknowns, pins = [], [], {}
    ver = _txt(vp)
    ev, mj = _json(ep), _json(mp)

    # ── 档1：仓内三值，缺一即整闸 CANNOT（无法判定，不冒充通过）──
    if not ver:
        unknowns.append('VERSION 不可读')
    if not ev:
        unknowns.append('ENV_ID.json 不可读')
    if not mj:
        unknowns.append('MANIFEST.json 不可读')
    if unknowns:
        return 'CANNOT', [], unknowns, pins

    evv, eh = ev.get('version'), ev.get('head')
    mmv = mj.get('version')
    pins.update({'VERSION': ver, 'ENV_ID.version': evv, 'ENV_ID.head': eh, 'MANIFEST.version': mmv})

    if not (ver == evv == mmv):
        fails.append('仓内版本三值不等：VERSION=%s ENV_ID=%s MANIFEST=%s' % (ver, evv, mmv))

    # head 必须可 git 解析
    if not eh:
        fails.append('ENV_ID.head 缺失')
    else:
        rc, _, _ = _git('cat-file', '-e', '%s^{commit}' % eh)
        if rc != 0:
            fails.append('ENV_ID.head %s 不可 git 解析' % eh[:12])

    # ★ 自废根因封堵：head 必须等于 tag 520/v<VERSION>^{}，三者互指同一提交
    tag = os.environ.get('GVT_TAG') or ('520/v%s' % ver)
    pins['tag'] = tag
    rc, tag_sha, _ = _git('rev-parse', '%s^{}' % tag)
    if rc != 0 or not tag_sha:
        fails.append('tag %s^{} 不可解析（版本 tag 未打或名字错）' % tag)
    else:
        pins['tag^{}'] = tag_sha
        if not eh or eh != tag_sha:
            fails.append('ENV_ID.head(%s) != tag^{}(%s)：三者未互指同一提交'
                         % ((eh or '')[:12], tag_sha[:12]))

    # ── 档2：BOOT_MANIFEST 跨仓，缺失只记单项 UNKNOWN，不整闸短路 ──
    bootd = _json(bp)
    if not bootd:
        unknowns.append('BOOT_MANIFEST.json 不可读（档2 跨仓单项，不阻断档1）')
    else:
        bv, bc = bootd.get('version'), bootd.get('commit')
        pins['BOOT.version'] = bv
        pins['BOOT.commit'] = bc
        # 档2 跨仓（zhiyuan-app/boot/），本轮只接入不施工该仓 → 版本/commit 分叉记单项 UNKNOWN，
        # 不进 fails、不阻断档1（与"BOOT 缺失不整闸短路"同一口径，P0-0d）。
        if bv != ver:
            unknowns.append('BOOT.version(%s) 与 VERSION(%s) 不等（档2 跨仓未同步，不阻断档1）' % (bv, ver))
        if bc and eh and not bc.startswith(eh[:7]) and not eh.startswith(bc[:7]):
            unknowns.append('ENV_ID.head(%s) 与 BOOT.commit(%s) 分叉（档2 跨仓，不阻断档1）'
                            % (eh[:12], bc[:12]))

    verdict = 'BLOCK' if fails else 'PASS'
    return verdict, fails, unknowns, pins


if __name__ == '__main__':
    try:
        verdict, fails, unknowns, pins = check()
        print(json.dumps({'gate': 'C-version-triple', 'verdict': verdict,
                          'fails': fails, 'unknowns': unknowns, 'pins': pins}, ensure_ascii=False))
        sys.exit(0 if verdict == 'PASS' else (1 if verdict == 'BLOCK' else 2))
    except Exception as e:
        print(json.dumps({'gate': 'C-version-triple', 'verdict': 'CANNOT',
                          'error': str(e)}, ensure_ascii=False))
        sys.exit(2)

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# impl: B-20 S4   ← 闸C 版本三值：VERSION / ENV_ID(version+head) / BOOT_MANIFEST(version) 声明=实际
"""gate_version_triple.py — 闸C（总册 8.4）版本三值对齐判据。

三值：VERSION、ENV_ID.json(version/head)、BOOT_MANIFEST.json(version)。
另核 MANIFEST.json.version 与 git HEAD（test_handoff/印记一致性连带，M5）。
任改一处 → 红；反判据用环境变量指向隔离副本验证。

环境变量（隔离测试用）：
  GVT_VERSION / GVT_ENVID / GVT_MANIFEST / GVT_BOOT / GVT_REPO
退出码：0=绿 1=红 2=无法判定
"""
import json
import os
import subprocess
import sys

ROOT = os.environ.get('GVT_REPO') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _p(key, default):
    return os.environ.get(key) or os.path.join(ROOT, default)


def _txt(p):
    try:
        return open(p, encoding='utf-8').read().strip()
    except OSError:
        return ''


def _json(p):
    try:
        return json.load(open(p, encoding='utf-8'))
    except Exception:
        return None


def check():
    vp, ep, mp, bp = (_p('GVT_VERSION', 'VERSION'), _p('GVT_ENVID', 'ENV_ID.json'),
                      _p('GVT_MANIFEST', 'MANIFEST.json'),
                      os.environ.get('GVT_BOOT') or '/workspace/zhiyuan-app/boot/BOOT_MANIFEST.json')
    ver = _txt(vp)
    ev, mj, bootd = _json(ep), _json(mp), _json(bp)
    fails, unknowns = [], []
    if not ver:
        unknowns.append('VERSION 不可读')
    if not ev:
        unknowns.append('ENV_ID.json 不可读')
    if not mj:
        unknowns.append('MANIFEST.json 不可读')
    if not bootd:
        unknowns.append('BOOT_MANIFEST.json 不可读')
    if unknowns:
        return 'CANNOT', [], unknowns
    evv, eh = ev.get('version'), ev.get('head')
    mmv, bv, bc = mj.get('version'), bootd.get('version'), bootd.get('commit')
    if not (ver == evv == mmv == bv):
        fails.append('版本三值不等：VERSION=%s ENV_ID=%s MANIFEST=%s BOOT=%s' % (ver, evv, mmv, bv))
    if not eh:
        fails.append('ENV_ID.head 缺失')
    else:
        r = subprocess.run('git -C %s cat-file -e %s^{commit}' % (ROOT, eh),
                           shell=True, capture_output=True)
        if r.returncode != 0:
            fails.append('ENV_ID.head %s 不可 git 解析' % eh[:12])
    if bc and eh and not bc.startswith(eh[:7]) and not eh.startswith(bc[:7]):
        fails.append('ENV_ID.head(%s) 与 BOOT.commit(%s) 分叉' % (eh[:12], bc[:12]))
    return ('PASS' if not fails else 'BLOCK'), fails, []


if __name__ == '__main__':
    try:
        verdict, fails, unknowns = check()
        print(json.dumps({'gate': 'C-version-triple', 'verdict': verdict,
                          'fails': fails, 'unknowns': unknowns}, ensure_ascii=False))
        sys.exit(0 if verdict == 'PASS' else (1 if verdict == 'BLOCK' else 2))
    except Exception as e:
        print(json.dumps({'gate': 'C-version-triple', 'verdict': 'CANNOT',
                          'error': str(e)}, ensure_ascii=False))
        sys.exit(2)

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/scan_secrets.py —— 入库前强制密钥扫描 (门禁)。

高置信度规则 + 已知安全常量白名单。0 命中才算通过。
退出码: 0 = CLEAN, 1 = 有泄漏

规则说明:
  - 每条规则只存 "匹配形态"（正则骨架），不存任何真实密钥的字面值。
  - 真实值的唯一来源是 `.env`（已被 .gitignore 排除，永不入库）。
  - 检测到的命中一律脱敏输出，只显示前 4 位 + 长度，避免日志二次泄漏。
"""
import hashlib
import io
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 真实值曾经出现过的地方：只保留 SHA-256 前 16 位的“指纹”，
# 用指纹比对可命中同值再次出现，但仓库里不再存放原文。
KNOWN_LEAK_FINGERPRINTS = {
    '711cd391b953eb30': 'vps-password',
    '2023d1a150ac8585': 'hysteria2-password',
    'fce762089dc9d2e2': 'tuic-password',
    '045ac592a1717898': 'reality-private-key',
    '809770b251a2158a': 'reality-public-key',
    '3c87ac715dfff31c': 'reality-uuid',
}

RULES = [
    ('NVIDIA NIM key', re.compile(r'nvapi-[A-Za-z0-9_\-]{20,}')),
    ('DeepSeek/OpenAI key', re.compile(r'\bsk-[A-Za-z0-9]{20,}')),
    ('Anthropic key', re.compile(r'\bsk-ant-[A-Za-z0-9_\-]{20,}')),
    ('JWT', re.compile(r'\beyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}')),
    ('GitHub PAT', re.compile(r'\bgh[pousr]_[A-Za-z0-9]{20,}')),
    ('AWS key', re.compile(r'\bAKIA[0-9A-Z]{16}\b')),
    ('Caddy gateway key', re.compile(r'ofm-[A-Za-z0-9_\-]{20,}')),
    # 编排器 Bearer token: 43 位 urlsafe base64 (secrets.token_urlsafe(32))
    ('CS_TOKEN', re.compile(r'(?<![A-Za-z0-9_\-])[A-Za-z0-9_\-]{43}(?![A-Za-z0-9_\-])')),
]

# 设计上的公开常量, 不是真密钥 (只放确实公开的标识，不放密钥字面值)
ALLOW_TOKENS = {
    'u2mcp-mobile-2026',      # MCP bearer (写死在配置里, 非敏感)
}


def fingerprint(s):
    return hashlib.sha256(s.encode('utf-8')).hexdigest()[:16]


def redact(val):
    return '%s…(%d)' % (val[:4], len(val))


def scan():
    hits = []
    scanned = 0
    for root, dirs, files in os.walk(REPO):
        dirs[:] = [d for d in dirs if d not in ('.git', '__pycache__', 'queue')]
        for f in files:
            p = os.path.join(root, f)
            try:
                with io.open(p, 'rb') as fh:
                    raw = fh.read().decode('utf-8', 'replace')
            except Exception:
                continue
            scanned += 1
            rel = os.path.relpath(p, REPO)

            for name, pat in RULES:
                for m in pat.finditer(raw):
                    val = m.group(0)
                    if val in ALLOW_TOKENS:
                        continue
                    ln = raw[:m.start()].count('\n') + 1
                    hits.append((rel, ln, name, redact(val)))

            # 以“指纹”方式比对曾经泄露过的真实值（仓库内不存原文）
            for line_no, line in enumerate(raw.splitlines(), 1):
                for token in re.findall(r'[A-Za-z0-9_\-+/=]{8,}|[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}', line):
                    fp = fingerprint(token)
                    if fp in KNOWN_LEAK_FINGERPRINTS:
                        hits.append((rel, line_no, 'Known leaked secret (%s)' % KNOWN_LEAK_FINGERPRINTS[fp], redact(token)))
    return scanned, hits


if __name__ == '__main__':
    scanned, hits = scan()
    print('scanned files: %d' % scanned)
    print()
    if not hits:
        print('*** CLEAN: no real secrets found in repo ***')
        sys.exit(0)
    print('!!! %d SECRET HIT(S) !!!' % len(hits))
    for rel, ln, name, val in hits:
        print('  %-46s line %-5s %-28s %s' % (rel, ln, name, val))
    sys.exit(1)

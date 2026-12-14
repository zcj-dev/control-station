#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tests/test_scan_secrets.py —— scan_secrets.py 的离线自测（标准库 unittest）。

覆盖:
  - 规则能命中典型密钥形态 (sk-/ghp_/nvapi-/AKIA...)
  - 已知泄露值的指纹比对机制有效（用合成值注入指纹，不放任何真实密钥）
  - 公开常量白名单不误报
  - 命中输出已脱敏 (不含原文)
  - 干净目录返回 CLEAN
"""
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))

import scan_secrets as s


class TestScanSecrets(unittest.TestCase):

    def test_rule_matches_typical_keys(self):
        cases = {
            'NVIDIA NIM key': 'nvapi-' + 'A' * 30,
            'DeepSeek/OpenAI key': 'sk-' + 'A' * 24,
            'GitHub PAT': 'ghp_' + 'A' * 24,
            'AWS key': 'AKIA' + 'ABCDEFGHIJ012345',
        }
        for name, sample in cases.items():
            pat = dict(s.RULES)[name]
            self.assertIsNotNone(pat.search(sample), name)

    def test_fingerprint_mechanism_detects_known_leak(self):
        # 用合成值演示：指纹进入登记表后，scan 就会命中该值
        fake = 'synthetic-secret-value-for-test'
        fp = s.fingerprint(fake)
        s.KNOWN_LEAK_FINGERPRINTS[fp] = 'test-secret'
        try:
            with tempfile.TemporaryDirectory() as d:
                with open(os.path.join(d, 'leak.txt'), 'w', encoding='utf-8') as f:
                    f.write('value = ' + fake + '\n')
                old = s.REPO
                try:
                    s.REPO = d
                    scanned, hits = s.scan()
                finally:
                    s.REPO = old
            self.assertEqual(scanned, 1)
            self.assertTrue(any('test-secret' in h[2] for h in hits))
        finally:
            s.KNOWN_LEAK_FINGERPRINTS.pop(fp, None)

    def test_public_allow_token_not_reported(self):
        self.assertIn('u2mcp-mobile-2026', s.ALLOW_TOKENS)

    def test_redact_hides_original(self):
        secret = 'synthetic-abcdef'
        out = s.redact(secret)
        self.assertNotIn(secret, out)
        self.assertIn('(16)', out)

    def test_scan_reports_hit_for_planted_key(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'leak.txt')
            with open(p, 'w', encoding='utf-8') as f:
                f.write('token = sk-' + 'B' * 24 + '\n')
            old = s.REPO
            try:
                s.REPO = d
                scanned, hits = s.scan()
            finally:
                s.REPO = old
            self.assertEqual(scanned, 1)
            self.assertTrue(any('DeepSeek/OpenAI key' in h[2] for h in hits))

    def test_scan_clean_on_repo(self):
        scanned, hits = s.scan()
        self.assertGreater(scanned, 0)
        self.assertEqual(hits, [])


if __name__ == '__main__':
    unittest.main(verbosity=2)

"""Offline fixture, evidence and release regression checks; no LLM execution."""
import json
from pathlib import Path
import re
import shutil
import tempfile
import unittest
import test_install as original
from test_install import I, BASE, AGENT, RULE, SKILL

GENERIC = '.claude/skills/investigate/SKILL.md'


class UpgradeTests(unittest.TestCase):
    # Reuse helpers without inheriting and duplicating old test cases.
    setUp = original.InstallerTests.setUp
    run_cli = original.InstallerTests.run_cli
    write = original.InstallerTests.write
    snapshot = original.InstallerTests.snapshot

    def old_install(self):
        shutil.copytree(BASE / 'tests/fixtures/v1.0-installed/.claude', self.root / '.claude')

    def test_upgrade_real_v1_manifest_and_retains_config(self):
        self.old_install()
        before = self.snapshot()
        self.write('AGENTS.md', 'unchanged')
        self.run_cli('check', expected=1)
        self.run_cli('install', '--dry-run')
        self.assertEqual(before | {'AGENTS.md': b'unchanged'}, self.snapshot())
        self.run_cli('install')
        self.run_cli('check')
        manifest = json.loads((self.root / I.STATE).read_text())
        self.assertEqual(I.VERSION, manifest['version'])
        self.assertEqual({'server':'graph-local','turns':42,'tools':['search_graph','trace_path']}, manifest['config'])
        self.assertIn('name: investigate\n', (self.root / GENERIC).read_text())
        self.assertIn('name: investigate-codebase\n', (self.root / SKILL).read_text())
        self.run_cli('uninstall')
        self.assertEqual({'AGENTS.md': b'unchanged'}, self.snapshot())

    def test_upgrade_refuses_unowned_new_skill(self):
        self.old_install()
        self.write(GENERIC, 'existing user skill')
        before = self.snapshot()
        for action in ('install', 'check'):
            self.run_cli(action, expected=2)
            self.assertEqual(before, self.snapshot())
        self.run_cli('uninstall')
        self.assertEqual({GENERIC: b'existing user skill'}, self.snapshot())

    def test_upgrade_refuses_changed_old_file(self):
        self.old_install()
        self.write(RULE, 'changed')
        before = self.snapshot()
        self.run_cli('install', expected=2)
        self.assertEqual(before, self.snapshot())

    def test_old_uninstall_without_upgrade(self):
        self.old_install()
        self.run_cli('uninstall')
        self.assertEqual({}, self.snapshot())

    def test_new_command_collision(self):
        self.write('.claude/commands/investigate.md', 'existing')
        before = self.snapshot()
        self.run_cli('install', expected=2)
        self.assertEqual(before, self.snapshot())

    def test_generic_alias_tool_and_delegation_contract(self):
        self.run_cli('install', '--native-only')
        agent = (self.root / AGENT).read_text()
        self.assertIn('tools: Read, Grep, Glob\n', agent)
        self.assertIn('Markdown knowledge bases', agent)
        self.assertIn('targeted (default) or exhaustive', agent)
        self.assertIn('offset and explicit limit', agent)
        self.assertIn('coverage ledger', agent)
        self.assertIn('never infer precedence', agent)
        rule = (self.root / RULE).read_text()
        self.assertIn('Markdown KBs', rule)
        self.assertIn('partition by file/section/range', rule)
        first = (self.root / GENERIC).read_text()
        self.assertEqual(first.replace('name: investigate\n', 'name: investigate-codebase\n', 1), (self.root / SKILL).read_text())
        self.assertIn('agent: Investigator\n', first)
        self.assertNotIn('allowed-tools:', first)
        self.assertNotIn('@SKILL_NAME@', first)


class KnowledgeFixtureTests(unittest.TestCase):
    root = BASE / 'tests/fixtures/harness'
    suite = json.loads((BASE / 'tests/kb-cases.json').read_text())

    def test_all_golden_evidence_exact(self):
        for e in self.suite['evidence']:
            with self.subTest(path=e['path'], start=e['start']):
                lines = (self.root / e['path']).read_text().split('\n')
                self.assertGreaterEqual(e['start'], 1)
                self.assertLessEqual(e['end'], len(lines))
                self.assertEqual(e['excerpt'], '\n'.join(lines[e['start']-1:e['end']]))
        for c in self.suite['cases']:
            self.assertTrue(c['expected'])
            for i in c['required_evidence']:
                self.assertIn(i, range(len(self.suite['evidence'])))

    def test_large_text_and_late_evidence(self):
        p = self.root / 'kb/runbooks/large.md'
        self.assertGreater(p.stat().st_size, 256*1024)
        lines = p.read_text().splitlines()
        self.assertGreater(len(lines), 6000)
        self.assertEqual('Confirm the handover.', lines[-1])
        self.assertGreater(self.suite['evidence'][7]['start'], 6000)
        self.assertIn('--------------', self.suite['evidence'][6]['excerpt'])

    def test_inventory_cap_and_partition(self):
        p = self.root / 'kb/inventory'
        self.assertEqual(121, len(list(p.rglob('*.md'))))
        self.assertEqual(7, len(list(p.iterdir())))
        self.assertTrue(all(len(list(x.glob('*.md'))) <= 20 for x in p.iterdir()))

    def test_oversized_line_and_ignored_path(self):
        lines = (self.root / 'kb/runbooks/long-line.txt').read_text().splitlines()
        self.assertGreater(len(lines[1]), 256*1024)
        self.assertEqual('FINAL_RECORD_MARKER: after oversized record', lines[2])
        self.assertIn('ignored/', (self.root / 'kb/.gitignore').read_text())
        self.assertTrue((self.root / 'kb/ignored/supplement.md').exists())

    def test_document_example_exact(self):
        text = (BASE / 'docs/kb-example-output.md').read_text()
        pattern = r'E\d+ — `([^`]+):(\d+)-(\d+)`[^\n]*\n\n(`{3,})(?:markdown|yaml|text)\n(.*?)\n\4(?=\n|$)'
        matches = re.findall(pattern, text, re.S)
        self.assertEqual(5, len(matches))
        for path, start, end, _, excerpt in matches:
            lines = (self.root / path).read_text().split('\n')
            self.assertEqual('\n'.join(lines[int(start)-1:int(end)]), excerpt)


if __name__ == '__main__':
    unittest.main()

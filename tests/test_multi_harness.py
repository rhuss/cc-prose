import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'prose/scripts/init_style_config.py'


def load_resolver():
    spec = importlib.util.spec_from_file_location('style_paths', ROOT / 'prose/scripts/resolve_style_config.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.resolve_paths


class StylePathsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name) / 'home'
        self.project = Path(self.temp.name) / 'project'
        self.project.mkdir()
        self.home.mkdir()

    def put(self, path, content='fixture'):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
        return str(path.resolve())

    def test_empty_sources_do_not_create_files(self):
        before = list(Path(self.temp.name).rglob('*'))
        self.assertEqual(load_resolver()(self.project, self.home), {
            'global_config': {}, 'project_config': {}, 'project_voice': None, 'voices': {}})
        self.assertEqual(before, list(Path(self.temp.name).rglob('*')))

    def test_config_layers_and_directory_fallback(self):
        legacy = self.put(self.home / '.claude/copyedit/config/stoplist.txt')
        project = self.put(self.project / '.copyedit/wordlist.txt')
        result = load_resolver()(self.project, self.home)
        self.assertEqual(result['global_config'], {'stoplist.txt': legacy})
        self.assertEqual(result['project_config'], {'wordlist.txt': project})
        preferred = self.put(self.home / '.claude/style/config.yaml')
        local = self.put(self.project / '.style/config.yaml')
        result = load_resolver()(self.project, self.home)
        self.assertEqual(result['global_config'], {'config.yaml': preferred})
        self.assertEqual(result['project_config'], {'config.yaml': local})

    def test_profile_precedence_and_legacy_only_names(self):
        self.put(self.home / '.claude/prose/voices/shared.yaml', 'old')
        old = self.put(self.home / '.claude/prose/voices/legacy.yaml')
        new = self.put(self.home / '.claude/style/voices/shared.yaml', 'new')
        self.put(self.project / '.prose/voice.yaml', 'old')
        project = self.put(self.project / '.style/voice.yaml', 'new')
        result = load_resolver()(self.project, self.home)
        self.assertEqual(result['voices'], {'legacy': old, 'shared': new})
        self.assertEqual(result['project_voice'], project)

    def test_created_style_guide_does_not_ask_for_we(self):
        # "We" needs a voice basis, and a style guide is not one.
        env = dict(os.environ, HOME=str(self.home))
        for mode, directory in [('--init', self.project / '.style'),
                                ('--init-global', self.home / '.claude/style')]:
            subprocess.run([sys.executable, str(SCRIPT), mode], cwd=self.project, env=env,
                           stdin=subprocess.DEVNULL, capture_output=True, check=True)
            guide = (directory / 'styleguide.md').read_text()
            self.assertIn('- Address reader as "you" for instructions\n- Use contractions naturally', guide)
            self.assertNotRegex(guide, r'(?i)\bwe\b')

    def test_initializer_repeated_stdin_closed_preserves_files(self):
        env = dict(os.environ, HOME=str(self.home))
        for mode, directory in [('--init', self.project / '.style'),
                                ('--init-global', self.home / '.claude/style')]:
            for attempt in range(2):
                run = subprocess.run([sys.executable, str(SCRIPT), mode], cwd=self.project,
                                     env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True)
                self.assertEqual(run.returncode, 0, run.stderr)
                if attempt == 0:
                    (directory / 'stoplist.txt').write_bytes(b'preserve exactly\n')
                    (directory / 'wordlist.txt').unlink()
            self.assertEqual((directory / 'stoplist.txt').read_bytes(), b'preserve exactly\n')
            self.assertTrue((directory / 'wordlist.txt').is_file())
        self.assertEqual(len(list((self.home / '.claude/style/voices').glob('*.yaml'))), 8)

    def test_script_symlink_resolves_bundled_templates(self):
        link = self.project / 'init.py'
        link.symlink_to(SCRIPT)
        run = subprocess.run([sys.executable, str(link), '--init-global'], cwd=self.project,
                             env=dict(os.environ, HOME=str(self.home)), capture_output=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertTrue((self.home / '.claude/style/voices/technical.yaml').is_file())

    def test_missing_templates_reports_reinstall_without_writes(self):
        broken = self.project / 'broken/scripts/init_style_config.py'
        broken.parent.mkdir(parents=True)
        shutil.copyfile(SCRIPT, broken)
        run = subprocess.run([sys.executable, str(broken), '--init-global'], cwd=self.project,
                             env=dict(os.environ, HOME=str(self.home)), capture_output=True, text=True)
        self.assertNotEqual(run.returncode, 0)
        self.assertIn('Reinstall cc-prose', run.stderr)
        self.assertFalse((self.home / '.claude/style').exists())

    def test_resolver_cli_outside_repository(self):
        expected = self.put(self.home / '.claude/style/stoplist.txt')
        run = subprocess.run([sys.executable, str(ROOT / 'prose/scripts/resolve_style_config.py')],
                             cwd=self.project, env=dict(os.environ, HOME=str(self.home)),
                             capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(json.loads(run.stdout)['global_config']['stoplist.txt'], expected)


class PackagingTests(unittest.TestCase):
    def test_manifest_and_marketplace_sources(self):
        claude = json.loads((ROOT / 'prose/.claude-plugin/plugin.json').read_text())
        codex = json.loads((ROOT / 'prose/.codex-plugin/plugin.json').read_text())
        market = json.loads((ROOT / '.agents/plugins/marketplace.json').read_text())
        self.assertEqual((codex['name'], codex['version']), (claude['name'], claude['version']))
        self.assertEqual(codex['skills'], './skills/')
        self.assertEqual(market['plugins'][0]['source']['path'], './prose')
        self.assertEqual(json.loads((ROOT / 'package.json').read_text())['version'], codex['version'])

    def test_six_thin_wrappers_delegate_to_existing_commands(self):
        for action in ('write', 'rewrite', 'voice', 'check', 'init', 'update-humanizer'):
            skill = ROOT / 'prose/skills' / action / 'SKILL.md'
            text = skill.read_text()
            self.assertIn(f'name: {action}', text)
            self.assertIn(f'../../commands/{action}.md', text)
            self.assertTrue((skill.parent / f'../../commands/{action}.md').resolve().is_file())
            self.assertLess(len(text.splitlines()), 20)

    def test_all_skills_load_common_guide(self):
        for skill in (ROOT / 'prose/skills').glob('*/SKILL.md'):
            text = skill.read_text()
            self.assertIn('../../docs/harnesses.md', text, str(skill))
            self.assertTrue((skill.parent / '../../docs/harnesses.md').resolve().is_file())
        guide = (ROOT / 'prose/docs/harnesses.md').read_text()
        self.assertIn('resolve_style_config.py', guide)
        self.assertIn('~/.claude/style/', guide)

    def test_maintenance_does_not_require_claude_copy_or_env(self):
        tracking = json.loads((ROOT / 'prose/.humanizer-sync').read_text())
        self.assertEqual(set(tracking), {
            'upstream_repo', 'last_sync_commit', 'last_sync_version', 'last_sync_date', 'upstream_file',
            'snapshot_file', 'catalog_file', 'local_file', 'local_version', 'based_on'})
        self.assertRegex(tracking['last_sync_commit'], r'^[0-9a-f]{7,40}$')
        for field in ('last_sync_version', 'local_version'):
            self.assertRegex(tracking[field], r'^\d+\.\d+\.\d+$')
        self.assertEqual(tracking['based_on'], f"based on upstream {tracking['last_sync_version']}")
        for field in ('snapshot_file', 'catalog_file', 'local_file'):
            self.assertTrue((ROOT / tracking[field]).is_file(), field)
        self.assertIn(f"version: \"{tracking['last_sync_version']}\"", (ROOT / tracking['snapshot_file']).read_text())
        humanizer = (ROOT / tracking['local_file']).read_text()
        self.assertIn(f"version: {tracking['local_version']}\n", humanizer)
        self.assertIn(f'based_on: "{tracking["based_on"]}"', humanizer)
        version = tracking['last_sync_version']
        self.assertIn(f'(https://github.com/blader/humanizer) {version} (MIT)', humanizer)
        self.assertIn(f'[humanizer {version}]', (ROOT / tracking['catalog_file']).read_text())
        sync = (ROOT / 'prose/commands/update-humanizer.md').read_text()
        self.assertIn('writable cc-prose checkout', sync)
        self.assertNotIn('cp prose/skills/humanizer', sync)
        self.assertIn('--dry-run', sync)
        self.assertIn('including initial-baseline creation', sync)
        self.assertNotIn('local_additions', sync)
        for field in tracking:
            self.assertIn(f'"{field}"', sync)
        for text in ('Upstream', 'unmapped', 'Differs from upstream', 'approv'):
            self.assertIn(text, sync)
        self.assertNotIn('$PLUGIN_ROOT', (ROOT / 'prose/commands/init.md').read_text())


@unittest.skipUnless(shutil.which('jq'), 'jq is not installed')
class UpstreamCheckTests(unittest.TestCase):
    """scripts/check-upstream-changes.sh in a temporary layout, without network access."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        for folder in ('scripts', 'prose', 'bin', 'upstream'):
            (self.root / folder).mkdir()
        shutil.copy(ROOT / 'scripts/check-upstream-changes.sh', self.root / 'scripts')
        self.env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
        self.env['PATH'] = f"{self.root / 'bin'}{os.pathsep}{self.env['PATH']}"

    def track(self, commit):
        (self.root / 'prose/.humanizer-sync').write_text(
            json.dumps({'last_sync_commit': commit, 'last_sync_date': '2026-12-22'}))

    def stub_gh(self, body):
        stub = self.root / 'bin/gh'
        stub.write_text('#!/bin/sh\n' + body)
        stub.chmod(0o755)

    def check(self):
        run = subprocess.run(['bash', str(self.root / 'scripts/check-upstream-changes.sh')],
                             env=self.env, capture_output=True, text=True)
        return run.returncode, run.stdout + run.stderr

    def upstream(self):
        """A local repository that replaces the GitHub address. Returns its commit ids, newest last."""
        repo = self.root / 'upstream'

        def git(*args):
            return subprocess.run(['git', '-c', 'user.name=T', '-c', 'user.email=t@example.com', *args], cwd=repo,
                                  env=self.env, check=True, capture_output=True, text=True).stdout.strip()
        git('init', '-q', '-b', 'main')
        commits = []
        for text in ('one', 'two'):
            (repo / 'SKILL.md').write_text(text)
            git('add', '.')
            git('commit', '-q', '-m', f'change {text}')
            commits.append(git('rev-parse', 'HEAD'))
        self.env.update(GIT_CONFIG_COUNT='1', GIT_CONFIG_KEY_0=f'url.{repo.as_uri()}.insteadOf',
                        GIT_CONFIG_VALUE_0='https://github.com/blader/humanizer.git')
        return commits

    def test_abbreviated_id_matches_by_prefix(self):
        self.stub_gh('echo 772ddef' + 'a' * 33 + '\n')
        for commit in ('772ddef', '772ddefaaaa', '772ddef' + 'a' * 33):
            self.track(commit)
            code, out = self.check()
            self.assertEqual(code, 0, out)
            self.assertIn('No upstream changes', out)

    def test_changes_are_reported_for_an_abbreviated_id(self):
        self.track('772ddef')
        compare = {'total_commits': 1, 'commits': [{'sha': 'b' * 40, 'commit': {'message': 'new pattern'}}],
                   'files': [{'filename': 'SKILL.md', 'status': 'modified', 'additions': 3, 'deletions': 1, 'changes': 4}]}
        (self.root / 'compare.json').write_text(json.dumps(compare))
        self.stub_gh('case "$2" in\n'
                     f'  */compare/772ddef...main) cat "{self.root}/compare.json" ;;\n'
                     '  */commits/main) echo ' + 'b' * 40 + ' ;;\n  *) exit 1 ;;\nesac\n')
        code, out = self.check()
        self.assertEqual(code, 0, out)
        self.assertIn('new pattern', out)
        self.assertIn('Additions: +3', out)

    def test_invalid_ids(self):
        self.stub_gh('echo ' + 'a' * 40 + '\n')
        for commit in ('772dde', 'a' * 41, '772DDEF', 'not-an-id', ''):
            self.track(commit)
            code, out = self.check()
            self.assertEqual(code, 1, commit)
            self.assertNotIn('No upstream changes', out)

    def test_git_fallback_accepts_an_abbreviated_id(self):
        self.stub_gh('exit 1\n')
        old, new = self.upstream()
        self.track(new[:7])
        code, out = self.check()
        self.assertEqual(code, 0, out)
        self.assertIn('No upstream changes', out)
        self.track(old[:7])
        code, out = self.check()
        self.assertEqual(code, 0, out)
        self.assertIn('Commits since last sync: 1', out)
        self.assertIn('change two', out)


if __name__ == '__main__':
    unittest.main()

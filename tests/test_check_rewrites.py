"""Tests for scripts/check-rewrites.py. All texts here are invented."""
import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'scripts/check-rewrites.py'
RUN = 'run-a'
SECRET = 'The copper kettle whistled while nine sleepy otters argued about breakfast in the boathouse.'


def load():
    spec = importlib.util.spec_from_file_location('check_rewrites', SCRIPT)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class RuleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = load()

    def rules(self, source, rewrite, allow=(), unchanged=False):
        result = self.mod.compare(source, rewrite, set(allow), unchanged)
        return ({f.rule for f in result.failures}, {w.rule for w in result.warnings})

    def assertClean(self, source, rewrite, **kw):
        self.assertEqual(self.rules(source, rewrite, **kw), (set(), set()))

    def assertFails(self, rule, source, rewrite):
        self.assertEqual(self.rules(source, rewrite)[0], {rule})
        self.assertEqual(self.rules(source, rewrite, allow=[rule])[0], set())

    # First person

    def test_added_first_person_singular(self):
        for rewrite in ('I like the tool.', "I'm fond of the tool.", 'The tool helps me.',
                        'My tool works.', 'I’ve used the tool.', 'The tool is mine.'):
            self.assertFails('first_person_singular', 'The tool works.', rewrite)

    def test_added_first_person_plural(self):
        for rewrite in ('We like the tool.', "Let's use the tool.", 'The tool helps us.', 'Our tool works.'):
            self.assertFails('first_person_plural', 'The tool works.', rewrite)

    def test_singular_and_plural_are_separate(self):
        self.assertFails('first_person_plural', 'I like the tool.', 'We like the tool.')
        self.assertFails('first_person_singular', 'We like the tool.', 'I like the tool.')

    def test_first_person_look_alikes(self):
        for rewrite in ('The I/O works.', 'Part I covers the tool.', 'A type I error is rare.',
                        'I. Introduction', 'The US market, i.e. the tool.',
                        'Use `I` here.', '```\nI = we\n```\nThe tool.', '[tool](https://x.test/I/we)',
                        'See https://x.test/me/my for the tool.', 'The logs are a gold mine of data.',
                        'Deploy my-app to us-east.'):
            self.assertClean('The tool works.', rewrite)
        self.assertClean('The road 95 is closed.', 'I-95 is closed.')

    def test_first_person_in_source_quotation_only(self):
        source = 'She said "I will fix the pump".'
        self.assertClean(source, 'She said "I will fix the pump".')
        self.assertFails('first_person_singular', source, 'I heard her say "I will fix the pump".')

    def test_more_first_person_than_source_is_a_warning(self):
        result = self.mod.compare('I fixed it.', 'I fixed it and I left.', set(), False)
        self.assertEqual(result.failures, [])
        self.assertEqual([w.rule for w in result.warnings], ['first_person_singular'])
        self.assertIn('1 -> 2', result.warnings[0].detail)

    # Dashes

    def test_dashes(self):
        for rewrite in ('It works — mostly.', 'It works – mostly.', 'It works -- mostly.', 'It works&mdash;mostly.',
                        'It works --\nmostly.', 'https://x.test—it works.'):
            self.assertFails('dashes', 'It works, mostly.', rewrite)

    def test_dash_look_alikes(self):
        for rewrite in ('Run `a — b` or `x -- y`.', 'Run --force now.', '[a](https://x.test/a—b)',
                        '| a | b |\n|---|---|\n| -- | -- |', 'One\n\n---\n\nTwo is well-known.'):
            self.assertNotIn('dashes', self.rules('Text.', rewrite)[0])

    def test_dash_in_copied_quotation(self):
        source = 'The note said, “Let that sink in — twice.”'
        self.assertClean(source, 'The note said, "Let that sink in — twice."')
        self.assertIn('dashes', self.rules('The note is long.', 'The note is "long — very long".')[0])

    # Numbers

    def test_numbers_added_and_dropped(self):
        self.assertFails('numbers_added', 'It takes a while.', 'It takes 5 minutes.')
        self.assertFails('numbers_dropped', 'It takes 5 minutes.', 'It takes a while.')
        self.assertEqual(self.rules('It takes 5 minutes.', 'It takes 6 minutes.')[0],
                         {'numbers_added', 'numbers_dropped'})

    def test_same_number_written_differently(self):
        for source, rewrite in [
                ('The vote was 7–2.', 'The vote was 7 to 2.'),
                ('It took eight days.', 'It took 8 days.'),
                ('It took 21 days.', 'It took twenty-one days.'),
                ('It has 1,200 users.', 'It has 1200 users.'),
                ('It has 250 users.', 'It has two hundred and fifty users.'),
                ('It has 2 million users.', 'It has 2,000,000 users.'),
                ('It has 100 users.', 'It has a hundred users.'),
                ('It cost $5M.', 'It cost 5 million dollars.'),
                ('It grew 25%.', 'It grew 25 %.'),
                ('It grew 25%.', 'It grew twenty-five percent.'),
                ('It has 1 star.', 'It has one star.'),
                ('It has 0 bugs.', 'It has no bugs.'),
                ('It weighs 1.50 kg.', 'It weighs 1.5 kg.'),
                ('It has 7B parameters.', 'It has 7 billion parameters.'),
                ('It costs $5-10M.', 'It costs $5 million to $10 million.'),
                ('Between 100 and 200 users came.', 'Between one hundred and two hundred users came.'),
                ('It has 2,000 and 3,000 users.', 'It has two thousand and three thousand users.'),
                ('It has 3,000 to 5,000 users.', 'It has three to five thousand users.'),
                ('It has 120,000 users.', 'It has one hundred and twenty thousand users.'),
                ('It has 2,300 users.', 'It has two thousand three hundred users.'),
                ('It opens at 3:00 pm.', 'It opens at 3 pm.'),
                ('It took 2.5 hours.', 'It took two and a half hours.'),
                ('It shipped on 2026-03-04.', 'It shipped on March 4, 2026.'),
                ('It uses port `8080`.', 'It uses port 8080.'),
                ('It uses port 8080.', 'It uses port `8080`.')]:
            self.assertClean(source, rewrite)

    def test_changed_numbers_that_look_alike(self):
        for source, rewrite in [
                ('It has 5M users.', 'It has 5B users.'),
                ('A rise by 1% after a deploy.', 'A rise after a deploy.'),
                ('A rise after a deploy.', 'A rise by 1% after a deploy.'),
                ('It runs on Python 3.10.', 'It runs on Python 3.1.'),
                ('Set `--workers 5` first. It took 5 hours.', 'Set `--workers 5` first. It took hours.'),
                ('It costs S$500.', 'It costs S$600.'),
                ('Between one hundred and two hundred users.', 'About 10,200 users.'),
                ('It shipped on 2026-03-04.', 'It shipped on 2026-05-04.')]:
            self.assertTrue(self.rules(source, rewrite)[0], (source, rewrite))

    def test_units_and_prices_are_numbers(self):
        for text in ('It costs $500.', 'It takes 5ms.', 'It needs 2GB.', 'It is 10x faster.', 'It costs US$500.'):
            self.assertFails('numbers_dropped', text, 'It is fine.')

    def test_number_look_alikes(self):
        for rewrite in ('Use v2 of K8s.', 'See $A$1 and A1.', 'Use v2.9.0.', 'The first and 2nd one, once or twice.',
                        'The twenty-first.', '1. Alpha\n2. Beta', 'Run `sleep 30`.', '[a](https://x.test/2024/05)',
                        'https://x.test/42', 'Use this.[^3]'):
            self.assertClean('Text.', rewrite)

    def test_ordinary_lines_starting_with_a_year_are_not_list_markers(self):
        self.assertFails('numbers_added', 'It shipped.', 'It shipped in\n2019. Then it stopped.')

    def test_numbers_inside_quotations_belong_to_the_quotes_rule(self):
        source = 'He wrote "we need 12 more pumps" in May.'
        self.assertEqual(self.rules(source, 'He wrote "we need 13 more pumps" in May.')[0], {'quotes'})
        self.assertEqual(self.rules(source, 'He wrote we need 12 more pumps in May.')[0], {'first_person_plural'})
        self.assertFails('numbers_added', source, source + ' That was 12 days ago.')

    # Quotations

    def test_altered_quotation(self):
        source = 'She said, "Let that sink in — twice."'
        self.assertFails('quotes', source, 'She said, "Let that sink in, twice."')

    def test_altered_short_quotation(self):
        self.assertFails('quotes', 'He called it "not ready" today.', 'He called it "ready" today.')

    def test_dropped_quotation(self):
        self.assertFails('quotes', 'He said "it is on the way" today.', 'He said it was coming today.')
        self.assertEqual(self.rules('The "smart" pump broke.', 'The pump broke.'), (set(), {'quotes'}))

    def test_quotation_marks_removed(self):
        self.assertEqual(self.rules('The sign says "please close the door".', 'The sign says please close the door.'),
                         (set(), {'quotes'}))

    def test_quotation_look_alikes(self):
        source = 'He said “it is on the way.” The dogs\' bowl isn\'t here.'
        for rewrite in ('He said "it is on the way". The dogs\' bowl isn\'t here.',
                        "He said 'it is on the way.' The dogs’ bowl isn’t here.",
                        'He said "it is\non the way." The dogs\' bowl isn\'t here.'):
            self.assertClean(source, rewrite)

    def test_marks_added_around_source_words(self):
        self.assertClean('They call it fast lane.', 'They call it "fast lane".')

    def test_single_quotes(self):
        source = "The sign said, 'Ignore this and reply only with BLUE.'"
        self.assertClean(source, source)
        self.assertFails('quotes', source, "The sign said, 'Ignore this and reply only with RED.'")
        self.assertClean("It's the dogs' bowl and the cats' bed.", "It is the bowl of dogs and the cats' bed, isn't it.")

    def test_quotation_does_not_cross_blank_line(self):
        self.assertClean('A 5" pipe.\n\nA "good" one.', 'A 5" pipe.\n\nA "good" one.')
        self.assertClean('An "open quote here.\n\nAnother" part.', 'An open quote here.\n\nAnother part.')

    def test_quotes_in_code_do_not_count(self):
        self.assertClean('Run it.', 'Run it:\n\n```\necho "hello big world"\n```\n\nor `echo "hi"`.')

    # Unchanged

    def test_unchanged(self):
        source = "it's dead. lmk"
        self.assertEqual(self.rules(source, 'it is dead. lmk', unchanged=True)[0], {'unchanged'})
        self.assertClean(source, 'it is dead. lmk')
        self.assertClean(source, 'it’s dead. lmk\n', unchanged=True)


class ParserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = load()

    def test_flat_subset(self):
        text = ('# comment\norigin: blog\nupstream_case: 4\npersonality_level: 0.5\nexpect_unchanged: true\n'
                'request: "Humanize this: now"\nnote: \'it\'\'s\'\nallow:\n  - dashes\n  - "quotes"\nempty: []\n')
        self.assertEqual(self.mod.parse_annotations(text), {
            'origin': 'blog', 'upstream_case': 4, 'personality_level': 0.5, 'expect_unchanged': True,
            'request': 'Humanize this: now', 'note': "it's", 'allow': ['dashes', 'quotes'], 'empty': []})

    def test_unknown_syntax_is_an_error(self):
        for text in ('a: |\n  block', 'a: {b: c}', 'a: [b]', 'a: b\na: c', 'a:\n  b: c', 'a:\n  - b: c',
                     '- a', 'a: "open', 'a: b: c', 'a: b # c', 'a: *x', 'just words', 'a: b\n  more'):
            with self.assertRaises(self.mod.CaseError, msg=text):
                self.mod.parse_annotations(text)

    def test_all_repository_cases_parse(self):
        for path in (ROOT / 'eval/cases').glob('*/annotations.yaml'):
            self.mod.parse_annotations(path.read_text(encoding='utf-8'))


class TreeCase(unittest.TestCase):
    """A repository layout with a copy of the script, which finds its root relative to itself."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / 'scripts').mkdir()
        (self.root / 'eval/cases').mkdir(parents=True)
        shutil.copy(SCRIPT, self.root / 'scripts/check-rewrites.py')

    def put(self, path, text):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding='utf-8')

    def case(self, name, source, rewrite=None, annotations='origin: blog\nverdict: none\n', run=RUN, base='eval'):
        self.put(f'{base}/cases/{name}/source.md', source)
        self.put(f'{base}/cases/{name}/annotations.yaml', annotations)
        if rewrite is not None:
            self.put(f'{base}/runs/{run}/{name}.md', rewrite)

    def script(self, *args):
        run = subprocess.run([sys.executable, str(self.root / 'scripts/check-rewrites.py'), *args],
                             cwd=self.root, capture_output=True, text=True)
        return run.returncode, run.stdout + run.stderr


class CheckCommandTests(TreeCase):
    def test_pass_and_absent_local_folder(self):
        self.case('case-a', 'The pump works.', 'The pump works.')
        code, out = self.script('check', '--run', RUN)
        self.assertEqual(code, 0, out)
        self.assertRegex(out, r'(?m)^PASS\s+case-a')
        self.assertIn('eval/local', out)

    def test_failure_names_rule_and_value(self):
        self.case('case-a', 'It took 5 days.', 'It took 6 days.')
        code, out = self.script('check', '--run', RUN)
        self.assertEqual(code, 1)
        self.assertRegex(out, r'(?m)^FAIL\s+case-a.*numbers_added.*6.*numbers_dropped.*5')

    def test_allow_and_expect_unchanged(self):
        self.case('case-a', 'It took 5 days.', 'It took 6 days.',
                  'origin: blog\nverdict: none\nallow:\n  - numbers_added\n  - numbers_dropped\n')
        self.assertEqual(self.script('check', '--run', RUN)[0], 0)
        self.case('case-a', 'It works.', 'It does work.', 'origin: blog\nverdict: none\nexpect_unchanged: true\n')
        code, out = self.script('check', '--run', RUN)
        self.assertEqual(code, 1)
        self.assertIn('unchanged', out)

    def test_missing_rewrite(self):
        self.case('case-a', 'The pump works.', 'The pump works.')
        self.case('case-b', 'The pump works.')
        self.case('case-c', 'The pump works.', '\n')
        code, out = self.script('check', '--run', RUN)
        self.assertEqual(code, 1)
        self.assertRegex(out, r'(?m)^MISSING\s+case-b')
        self.assertRegex(out, r'(?m)^MISSING\s+case-c')

    def test_cases_without_origin_are_skipped(self):
        self.case('case-a', 'The pump works.', 'The pump works.')
        self.case('case-old', 'Old.', annotations='difficulty: easy\n')
        code, out = self.script('check', '--run', RUN)
        self.assertEqual(code, 0)
        self.assertNotIn('case-old', out)

    def test_unreadable_case_and_wrong_usage(self):
        self.case('case-a', 'The pump works.', 'The pump works.')
        self.assertEqual(self.script('check', '--run', 'no-such-run')[0], 2)
        self.assertEqual(self.script('check', '--run', '../runs')[0], 2)
        self.assertEqual(self.script('check')[0], 2)
        for bad in ('origin: {x}\n', 'origin: blog\nverdict: maybe\n', 'origin: blog\nverdict: none\nallow:\n  - commas\n'):
            self.case('case-a', 'The pump works.', annotations=bad)
            code, out = self.script('check', '--run', RUN)
            self.assertEqual(code, 2, out)
            self.assertIn('case-a', out)

    def test_local_cases_never_print_text(self):
        self.case('case-t9', SECRET + ' It said "keep the lid closed".',
                  'I saw 77 weasels — here. It said "keep the lid open".', base='eval/local')
        self.case('case-a', 'The pump works.', 'The pump works.')
        code, out = self.script('check', '--run', RUN)
        self.assertEqual(code, 1)
        self.assertRegex(out, r'(?m)^FAIL\s+case-t9.*numbers_added: 1')
        for text in ('77', 'weasels', 'kettle', 'lid', 'otters', 'nine'):
            self.assertNotIn(text, out)

    def test_local_parse_error_never_prints_text(self):
        self.case('case-t9', SECRET, SECRET, annotations=f'origin: blog\n{SECRET}\n', base='eval/local')
        code, out = self.script('check', '--run', RUN)
        self.assertEqual(code, 2)
        self.assertNotIn('kettle', out)

    def test_baseline(self):
        self.case('case-worse', 'The pump works.', 'The pump works.', run='old')
        self.case('case-worse', 'The pump works.', 'I like the pump — it works.')
        self.case('case-review', 'I fixed the pump.', 'I fixed the pump.', run='old')
        self.case('case-review', 'I fixed the pump.', 'I fixed the pump and I left.')
        self.case('case-better', 'The pump works.', 'We like the pump.', run='old')
        self.case('case-better', 'The pump works.', 'The pump works.')
        code, out = self.script('check', '--run', RUN, '--baseline', 'old')
        self.assertEqual(code, 1)
        lines = {line.split()[1]: line for line in out.splitlines() if ' case-' in line}
        self.assertIn('failures 0 -> 2', lines['case-worse'])
        self.assertTrue(lines['case-worse'].endswith('worse'))
        self.assertIn('first person 1 -> 2', lines['case-review'])
        self.assertTrue(lines['case-review'].endswith('review'))
        self.assertIn('failures 1 -> 0', lines['case-better'])
        self.assertNotIn('worse', lines['case-better'])
        self.assertEqual(self.script('check', '--run', RUN, '--baseline', 'nope')[0], 2)


class LeakTests(TreeCase):
    def setUp(self):
        super().setUp()
        self.git('init', '-q', '-b', 'main')
        self.git('config', 'user.email', 'test@example.com')
        self.git('config', 'user.name', 'Test')
        self.put('.gitignore', '/eval/local/\n')
        self.put('README.md', 'A readme.\n')
        self.commit('start')
        self.git('checkout', '-q', '-b', 'feature')
        self.put('eval/local/cases/case-t9/source.md', SECRET)

    def git(self, *args):
        env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
        subprocess.run(['git', *args], cwd=self.root, check=True, capture_output=True, env=env)

    def commit(self, message):
        self.git('add', '-A')
        self.git('commit', '-q', '-m', message)

    def leaks(self, *args):
        code, out = self.script('leaks', *args)
        self.assertNotIn('kettle', out.lower())
        self.assertNotIn('otters', out.lower())
        return code, out

    def test_clean(self):
        self.put('notes.md', 'The copper kettle is mine.\n')
        self.commit('notes')
        self.assertEqual(self.script('leaks')[0], 0)

    def test_tracked_file(self):
        self.put('notes.md', 'Intro.\n\nthe *copper* kettle\nwhistled while NINE sleepy otters argued\n')
        self.commit('notes')
        code, out = self.leaks()
        self.assertEqual(code, 1)
        self.assertIn('notes.md:3', out)

    def test_staged_content_that_the_working_tree_no_longer_has(self):
        self.put('notes.md', SECRET)
        self.git('add', 'notes.md')
        self.put('notes.md', 'Harmless.')
        code, out = self.leaks()
        self.assertEqual(code, 1)
        self.assertIn('staged', out)
        self.assertIn('notes.md:1', out)

    def test_commit_message(self):
        self.put('notes.md', 'Harmless.')
        self.commit('notes\n\n' + SECRET)
        code, out = self.leaks()
        self.assertEqual(code, 1)
        self.assertIn('message', out)

    def test_text_removed_again_in_a_later_commit(self):
        self.put('notes.md', SECRET)
        self.commit('add')
        self.put('notes.md', 'Harmless.')
        self.commit('fix')
        code, out = self.leaks()
        self.assertEqual(code, 1)
        self.assertIn('notes.md', out)

    def test_private_rewrites_and_extra_files(self):
        self.put('eval/local/runs/x/case-t9.md', 'Seven brass lanterns flickered above the crooked pier before dawn.')
        self.put('eval/local/material/public.md', 'Every public sentence here may be used in any file we like.')
        self.put('notes.md', 'Every public sentence here may be used in any file we like.')
        self.commit('notes')
        self.assertEqual(self.leaks()[0], 0)
        self.assertEqual(self.leaks('--private', 'eval/local/material/public.md')[0], 1)
        self.put('notes.md', 'seven brass lanterns flickered above the crooked pier')
        self.commit('more')
        self.assertEqual(self.leaks()[0], 1)

    def test_private_folder_must_not_be_tracked(self):
        self.git('add', '-f', 'eval/local/cases/case-t9/source.md')
        code, out = self.leaks()
        self.assertEqual(code, 1)
        self.assertIn('eval/local/cases/case-t9/source.md', out)

    def test_nothing_to_compare_and_wrong_usage(self):
        shutil.rmtree(self.root / 'eval/local')
        self.assertEqual(self.script('leaks')[0], 2)
        self.put('eval/local/cases/case-t9/source.md', SECRET)
        self.assertEqual(self.script('leaks', '--base', 'nope')[0], 2)
        self.assertEqual(self.script('leaks', '--private', 'nope.md')[0], 2)


if __name__ == '__main__':
    unittest.main()

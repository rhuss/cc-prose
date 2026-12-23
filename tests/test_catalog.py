"""Structure of the pattern catalog, and how the skills use it."""
import importlib.util
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / 'prose/knowledge-base/patterns.md'
UPSTREAM = ROOT / 'prose/knowledge-base/upstream/humanizer-SKILL.md'

FIELDS = ['Group', 'Upstream', 'Strength', 'Differs from upstream', 'Detect', 'Keep', 'Fix', 'When generating']
OPTIONAL = 'Differs from upstream'
STRONG, WEAK = 'strong', 'weak alone'
ENTRIES = {
    'not-x-but-y': ('A', '1', STRONG),
    'one-line-closers': ('A', '2', STRONG),
    'deep-sayings': ('A', '3', STRONG),
    'staged-run-up': ('A', '4', STRONG),
    'arguing-with-no-one': ('A', '5', STRONG),
    'forced-triads': ('B', '6', STRONG),
    'repeated-openings': ('B', '7', STRONG),
    'dashes': ('B', '8', STRONG),
    'stacked-qualifiers': ('B', '9', WEAK),
    'hyphenated-pairs': ('B', '10', WEAK),
    'passive-voice': ('B', '11', WEAK),
    'ai-vocabulary': ('C', '12', WEAK),
    'inflated-significance': ('C', '13', STRONG),
    'vague-connection': ('C', '14', STRONG),
    'shallow-ing': ('C', '15', STRONG),
    'sales-language': ('C', '16', STRONG),
    'borrowed-authority': ('C', '17', STRONG),
    'avoiding-is': ('C', '18', STRONG),
    'generic-scene': ('C', '2, 13', WEAK),
    'decorative-bold': ('D', '19', STRONG),
    'decorative-headings': ('D', '20', STRONG),
    'curly-quotes': ('D', '21', WEAK),
    'chatbot-residue': ('E', '22', STRONG),
    'knowledge-limits': ('E', '23', STRONG),
    'repeated-heading': ('E', '24', STRONG),
    'writing-about-document': ('E', '25', WEAK),
    're-explaining': ('F', '26', STRONG),
    'hook-openers': ('L', 'local', STRONG),
    'fake-temporal-anchors': ('L', 'local', STRONG),
    'filler-phrases': ('L', 'local', WEAK),
    'synonym-cycling': ('L', 'local', WEAK),
    'false-ranges': ('L', 'local', WEAK),
}
DIFFERS = {'not-x-but-y', 'one-line-closers', 'staged-run-up', 'forced-triads', 'dashes', 'inflated-significance',
           'ai-vocabulary', 'vague-connection', 'borrowed-authority', 'generic-scene'}


def sections(text):
    parts = re.split(r'(?m)^## (.+)$', text)
    return dict(zip(parts[1::2], parts[2::2]))


def parse_entries(text):
    """Return [(slug, title, group heading letter, [(field, text)])]. Raise on lines outside the format."""
    entries, group, fields = [], None, None
    for number, line in enumerate(text.splitlines(), 1):
        heading = re.fullmatch(r'## (.+)', line)
        entry = re.fullmatch(r'### ([a-z0-9-]+): (.+)', line)
        field = re.fullmatch(r'- \*\*([^*]+):\*\* (.+)', line)
        if heading:
            letter = re.match(r'([A-Z])\. ', heading.group(1))
            group, fields = letter and letter.group(1), None
        elif line.startswith('###'):
            if not entry or not group:
                raise ValueError(f'line {number}: heading level 3 is for entries only')
            fields = []
            entries.append((entry.group(1), entry.group(2), group, fields))
        elif fields is not None and line.strip():
            if field:
                fields.append((field.group(1), field.group(2)))
            elif line.startswith('  ') and fields:
                fields[-1] = (fields[-1][0], fields[-1][1] + '\n' + line.strip())
            else:
                raise ValueError(f'line {number}: text outside a field')
    return entries


class CatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = CATALOG.read_text(encoding='utf-8')
        cls.entries = parse_entries(cls.text)
        cls.fields = {slug: dict(fields) for slug, _, _, fields in cls.entries}
        cls.sections = sections(cls.text)

    def test_slugs_are_unique_and_complete(self):
        slugs = [slug for slug, *_ in self.entries]
        self.assertEqual(len(slugs), len(set(slugs)))
        self.assertEqual(set(slugs), set(ENTRIES))

    def test_field_order(self):
        for slug, _, _, fields in self.entries:
            names = [name for name, _ in fields]
            expected = [f for f in FIELDS if f != OPTIONAL or OPTIONAL in names]
            self.assertEqual(names, expected, slug)

    def test_group_upstream_and_strength(self):
        for slug, _, heading_group, _ in self.entries:
            fields = self.fields[slug]
            self.assertEqual((fields['Group'], fields['Upstream'], fields['Strength']), ENTRIES[slug], slug)
            self.assertEqual(fields['Group'], heading_group, slug)

    def test_deliberate_differences_are_marked(self):
        marked = {slug for slug, fields in self.fields.items() if OPTIONAL in fields}
        self.assertEqual(marked, DIFFERS)

    def test_every_upstream_pattern_is_mapped(self):
        upstream = re.findall(r'(?m)^### (\d+)\. ', UPSTREAM.read_text(encoding='utf-8'))
        self.assertEqual([int(n) for n in upstream], list(range(1, 27)))
        mapped = {n for fields in self.fields.values() for n in re.findall(r'\d+', fields['Upstream'])}
        self.assertEqual(mapped, set(upstream))

    def test_general_sections(self):
        names = list(self.sections)
        self.assertEqual(names[:5], ['Protect', 'Voice basis', 'Severity', 'Not reliable on their own',
                                     'Human writing signals'])
        self.assertEqual([n[0] for n in names[5:]], list('ABCDEFL'))
        self.assertNotRegex(self.sections['Not reliable on their own'], r'(?i)\bdash')

    def test_severity_rule(self):
        severity = self.sections['Severity']
        for text in ('CRITICAL', 'HIGH', 'MEDIUM', 'LOW', '`chatbot-residue`', '`knowledge-limits`', 'stoplist',
                     'three or more', 'counts once'):
            self.assertIn(text, severity)

        for row in (r'CRITICAL \| `chatbot-residue`, `knowledge-limits`, and every stoplist word outside quotations',
                    r'HIGH \| every other `strong` pattern', r'MEDIUM \| a `weak alone` pattern with at least one other',
                    r'LOW \| a `weak alone` pattern that is alone'):
            self.assertRegex(severity, r'(?m)^\| ' + row)

    def test_protect_and_voice_basis(self):
        protect, basis = self.sections['Protect'], self.sections['Voice basis']
        self.assertIn('precedence over every pattern and every voice setting', protect)
        for label in ('Quotations', 'Facts', 'Certainty', 'Actions', 'Nothing invented', 'Code and data',
                      'Writing samples', 'Differs from upstream'):
            self.assertRegex(protect, rf'(?m)^- \*\*{label}:\*\* \S')
        for text in ('**An explicit voice profile:**', '**A writing sample**', '**A request**', '**The source**',
                     'is not a basis. It sets formality and rhythm only', 'except `dashes`'):
            self.assertIn(text, basis)

    def test_house_rules(self):
        self.assertIn('does not lift the ban', self.fields['dashes']['Keep'])
        self.assertIn("We didn't lose the backups. We lost the", self.fields['not-x-but-y']['Keep'])
        entry = self.fields['not-x-but-y']
        self.assertTrue(entry['Keep'].startswith(
            'A correction of something that was stated, or of what the reader is likely to assume.'))
        self.assertIn('only when it corrects something that was stated or that the reader is likely to assume.',
                      entry[OPTIONAL])
        self.assertIn('whole text', self.fields['forced-triads']['Detect'])
        self.assertIn('7 to 2', self.fields['dashes']['Fix'])
        self.assertRegex(self.fields['dashes']['Keep'], r'(?i)sample')
        for filler in ("Here's the twist", "Here's the kicker"):
            self.assertIn(filler, self.fields['staged-run-up']['Detect'])

    def test_one_owner_per_phrase(self):
        for phrase in ('Honestly?', 'Look', "Here's the thing"):
            self.assertIn(phrase, self.fields['hook-openers']['Detect'])
            self.assertNotIn(f'"{phrase}', self.fields['staged-run-up']['Detect'])
        self.assertIn('one-word question', self.fields['hook-openers']['Detect'])
        for slug, owner in (('one-line-closers', '`generic-scene`'), ('inflated-significance', '`generic-scene`'),
                            ('staged-run-up', '`hook-openers`')):
            self.assertIn(owner, self.fields[slug][OPTIONAL])

    def test_fixes_add_nothing(self):
        for invented in ('43 minutes', 'baasto', 'swap with a partner', 'if you know', 'when you know',
                         'according to a 2019 survey'):
            self.assertNotIn(invented, self.text)
        self.assertNotRegex(self.text, r'(?i)have opinions|let some mess in')

    def test_fix_examples_pass_the_rewrite_check(self):
        spec = importlib.util.spec_from_file_location('check_rewrites_for_catalog', ROOT / 'scripts/check-rewrites.py')
        check = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(check)
        examples = re.findall(r'  - Before: (.+)\n  - After: (.+)', self.text)
        self.assertGreater(len(examples), 20)
        for before, after in examples:
            self.assertEqual(check.compare(before, after).failures, [], before)


HUMANIZER = ROOT / 'prose/skills/humanizer/SKILL.md'
CATALOG_LINK = '../../knowledge-base/patterns.md'


class HumanizerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = HUMANIZER.read_text(encoding='utf-8')
        cls.frontmatter = cls.text.split('---')[1]

    def test_version(self):
        # The exact values are compared with the tracking file in test_multi_harness.py
        major = int(re.search(r'(?m)^version: (\d+)\.\d+\.\d+$', self.frontmatter).group(1))
        self.assertGreaterEqual(major, 3)
        self.assertRegex(self.frontmatter, r'(?m)^  based_on: "based on upstream \d+\.\d+\.\d+"$')

    def test_reads_the_catalog_and_has_no_pattern_list(self):
        self.assertIn(CATALOG_LINK, self.text)
        self.assertTrue((HUMANIZER.parent / CATALOG_LINK).resolve().is_file())
        self.assertRegex(self.text, r'(?i)reinstall')
        self.assertNotRegex(self.text, r'(?m)^###? \d+\. ')
        for word in ('delve', 'tapestry', 'Words to watch', 'Phrases to watch'):
            self.assertNotIn(word, self.text)
        self.assertNotRegex(self.text, r'\b(?:24|33|34) (?:\w+ )?(?:categories|patterns)')

    def test_section_order(self):
        names = re.findall(r'(?m)^## (.+)$', re.sub(r'(?s)```.*?```', '', self.text))
        expected = ['Harness portability', 'Start with the reader', 'Protect', 'Voice basis',
                    'Voice Calibration (Optional)', 'Voice Profile Parameter Validation',
                    'Voice Profile Format Detection', 'Measurements-Only Profile Handling',
                    'Applying Voice Profile Parameters', 'How to edit', 'Self-audit', 'Measurement validation',
                    'What to return', 'Example', 'Reference']
        self.assertEqual(names, expected)

    def test_no_personality_injection(self):
        for text in ('PERSONALITY AND SOUL', 'Have opinions', 'Let some mess in', 'soulless', '"X causes Y"',
                     '503 errors', 'evenly neutral', 'Add qualifiers where appropriate'):
            self.assertNotIn(text, self.text)

    def test_self_audit_limit(self):
        audit = sections(self.text)['Self-audit']
        self.assertIn('only when the draft has 500 words or more, not counting code blocks', audit)
        self.assertNotIn('500 words', sections(self.text)['Measurement validation'].split('whether')[0])

    def test_workflow_rules(self):
        parts = sections(self.text)
        self.assertIn('before every pattern, every voice setting', parts['Protect'])
        self.assertIn('follow the source and its genre', parts['Voice basis'])
        self.assertEqual(re.findall(r'(?m)^(\d)\. \*\*', parts['How to edit']), list('12345'))
        self.assertIn('Only the finished text', parts['What to return'])
        self.assertIn('Edit that file and give a short report', parts['What to return'])

    def test_whole_text_is_said_in_the_voice_of_the_writer(self):
        steps = dict(re.findall(r'(?m)^(\d)\. (.+)$', sections(self.text)['How to edit']))
        self.assertTrue(steps['2'].endswith(
            'A message or a text of a few sentences that already reads well may come back unchanged.'))
        self.assertTrue(steps['3'].startswith(
            '**Rewrite.** Follow **Fix** for the affected passages. In an article, a post or notes, then go through the '
            'rest sentence by sentence as well. Say each sentence the way this writer would say it out loud to this '
            'reader, with plain verbs and with whoever acts as the subject. Leave it alone only if that is already how '
            'the writer would say it. This changes the wording and nothing else: every point, image and joke stays, and '
            'no new idea comes in, not even as a transition. '))
        self.assertIn('A statement about something that exists or happened stays a statement of fact. If the original '
                      'says what a thing does, do not write what it would, could or might do.', steps['5'])
        rewrite = (ROOT / 'prose/commands/rewrite.md').read_text(encoding='utf-8')
        self.assertNotIn('Rewrite only the affected passages', rewrite)

    def test_voice_parameters_are_still_there(self):
        for text in ('| 0.0-0.3', '| 0.4-0.6', '| 0.7-1.0', '| hedged |', '| blunt |', 'opening_style', 'transition_style',
                     'avg_length', 'emotional_range', 'self_correction', 'specificity', 'sentence_starters',
                     '`characteristics.confidence`', 'hedge_density_per_1000', 'Auto-migrated voice profile'):
            self.assertIn(text, self.text)

    def test_not_longer_than_the_old_humanizer(self):
        lines = len(self.text.splitlines()) + len(CATALOG.read_text(encoding='utf-8').splitlines())
        self.assertLessEqual(lines, 881)


class OtherSkillsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        def read(path):
            return (ROOT / 'prose' / path).read_text(encoding='utf-8')
        cls.validator = read('skills/pre-validator/SKILL.md')
        cls.generator = read('skills/content-generator/SKILL.md')
        cls.architect = read('skills/voice-architect/SKILL.md')
        cls.autodetect = read('knowledge-base/voice-autodetect.md')
        cls.commands = {name: read(f'commands/{name}.md') for name in ('write', 'check', 'rewrite')}

    @staticmethod
    def part(text, start, end):
        return text[text.index(start):text.index(end, text.index(start) + 1)]

    def test_skills_use_the_catalog_only(self):
        for text in (self.validator, self.generator):
            self.assertIn(CATALOG_LINK, text)
            self.assertRegex(text, r'(?i)reinstall')
            for word in ('delve', 'tapestry', 'breathtaking', 'nestled', 'indelible', 'due to the fact that',
                         'AI Vocabulary Words', 'Significance Inflation', 'False-Positive List'):
                self.assertNotIn(word, text)

    def test_no_category_counts(self):
        for text in (self.validator, self.generator, *self.commands.values()):
            self.assertNotRegex(text, r'\b(?:24|33|34)\b[^\n]{0,20}(?:categor|pattern)')
            self.assertNotRegex(text, r'\(\d+ categories\)')

    def test_validator_severity(self):
        phase = self.part(self.validator, '### Phase 1', '### Phase 2')
        for text in ('Severity', '`strong`', '`weak alone`', 'HIGH', 'MEDIUM', 'LOW', 'CRITICAL', 'three or more',
                     'counts once', '**Keep**', 'Human writing signals'):
            self.assertIn(text, phase)
        for text in ('Isolation-Aware', 'Cluster', 'default severity'):
            self.assertNotIn(text, self.validator)

    def test_validator_keeps_phases_report_and_scoring(self):
        for number, name in enumerate(('AI Pattern Scan', 'Stoplist Word Check', 'Style Compliance', 'Flow Quality',
                                       'Consistency Check', 'Voice Consistency', 'Readability Metrics'), 1):
            self.assertIn(f'### Phase {number}: {name}', self.validator)
        self.assertIn('| AI Patterns | 25 | -5 per CRITICAL, -2 per HIGH, -1 per MEDIUM, -0 per LOW |', self.validator)
        self.assertIn('## Human Writing Signals Detected', self.validator)

    def test_validator_detected_voice(self):
        phase = self.part(self.validator, '### Phase 6', '### Phase 7')
        self.assertRegex(phase, r'(?i)auto-detected voice[^\n]*formality and rhythm only')

    def test_validator_does_not_score_what_the_generator_avoids(self):
        # The generator side of the rule. If it changes, the validator has to follow.
        self.assertIn('Use "I" and "we" only with a voice basis', self.generator)
        self.assertIn('not by announcing what comes next', self.generator)

        style = self.part(self.validator, '### Phase 3', '### Phase 4')
        self.assertIn('**Voice:**\n- [ ] Active voice >80%\n\n', style)
        flow = self.part(self.validator, '### Phase 4', '### Phase 5')
        self.assertIn('**Reader Guidance:**\n- [ ] The order guides the reader, and longer texts have headings\n\n', flow)
        for phase in (style, flow):
            self.assertNotRegex(phase, r'(?i)signpost|preview|summar|announc|\bwe\b')

        self.assertIn('''**Never take points off, in any category, for these unless they were asked for:**
- Missing "we", or an uneven balance of "you" and "we". Missing first person counts only when an explicit voice profile \
has `first_person: true`, and the balance only when that profile also sets a ratio. Both count under Voice.
- Missing signposts, previews or announcements of what comes next. They count under Flow Quality, and only when the user \
or the project's style rules ask for them.
- A missing summary. It counts under Flow Quality, and only when the user or the project's style rules ask for one.

The content-generator leaves these out on purpose. Unless they were asked for, do not suggest adding them. First person \
that an explicit profile forbids still counts under Voice.
''', self.part(self.validator, '## Scoring Algorithm', '## Integration'))

    def test_validator_pronoun_ratio_needs_a_profile(self):
        self.assertIn('- [ ] Pronoun usage matches profile (the "you" to "we" ratio only if the profile sets one and has '
                      '`first_person: true`)\n', self.part(self.validator, '### Phase 6', '### Phase 7'))
        self.assertIn('| You/We Ratio (only with a ratio and `first_person: true`) |', self.validator)

    def test_named_voice_comes_before_the_project_voice(self):
        humanizer = HUMANIZER.read_text(encoding='utf-8')
        for text in (humanizer, self.generator):
            order = [text.index(name) for name in ('1. **Inline sample**', '2. **Named voice profile**',
                                                   '3. **Configured voice profile**')]
            self.assertEqual(order, sorted(order))
            self.assertIn('next available voice source (named voice, configured voice profile, ', text)
            self.assertIn('applies when the request has no sample and names no voice.', text)
        self.assertIn('use a voice the user names in the request. Otherwise use the configured project voice, and only '
                      'then auto-detection.', self.generator)
        self.assertIn('If there is no sample, no named voice and no configured voice', self.generator)
        self.assertIn('A profile named in the request comes before the configured one.', self.validator)
        self.assertIn('Apply the voice named in the request, otherwise the configured one', self.commands['write'])
        harnesses = (ROOT / 'prose/docs/harnesses.md').read_text(encoding='utf-8')
        self.assertIn('A voice that the user names in the request comes first. Otherwise select an active project voice',
                      harnesses)

    def test_generator_audit(self):
        audit = self.part(self.generator, '### Step 6b', '### Step 6c')
        self.assertIn('only when the text has 500 words or more', audit)
        self.assertNotIn('evenly neutral', self.generator)
        measurement = self.part(self.generator, '### Step 6c', '### Step 7')
        self.assertIn('whether or not the audit ran', measurement)
        self.assertNotIn('after the self-audit subagent returns', self.generator)
        present = self.part(self.generator, '### Step 7', '## Example Workflow')
        self.assertRegex(present, r'(?i)only when an audit ran')

    def test_generator_has_no_personality_injection(self):
        for text in ('Inject personality', 'Inject Personality', 'Let some mess in', 'Have opinions', 'genuinely',
                     'Let that sink in', 'deliberately added', 'isolation-aware', 'isolated tell',
                     'Demand specific examples', '(40%)', 'Use hedging qualifiers freely'):
            self.assertNotIn(text, self.generator)
        self.assertIn('Voice basis', self.generator)
        self.assertRegex(self.generator, r'(?i)formality and rhythm only')

    def test_voice_docs(self):
        self.assertRegex(self.autodetect, r'(?i)formality and rhythm only')
        self.assertIn('signature phrases', self.autodetect.lower())
        self.assertRegex(self.architect, r'(?i)formality and rhythm only')
        for text in ('Injecting personality', 'Personality Injection', 'Clean writing without personality reads like AI',
                     'What gets me is', 'Let that sink in', "Here's the thing", 'That matters.'):
            self.assertNotIn(text, self.architect)

    def test_detected_voice_never_replaces_the_configured_one(self):
        harnesses = (ROOT / 'prose/docs/harnesses.md').read_text(encoding='utf-8')
        self.assertIn('A detected voice never replaces a configured one. Older voice files may still contain '
                      '`auto_detect: true`. The option has no effect: ignore it and use the rest of the file.', harnesses)
        self.assertIn('Older files may still contain `auto_detect: true`. It has no effect, and the configured voice '
                      'applies.', self.autodetect)
        self.assertEqual(self.autodetect.count('auto_detect'), 1)
        self.assertIn('2. Concrete voice configured for the project → Use configured voice\n3. Strong keyword match',
                      self.autodetect)
        for text in (self.autodetect, self.architect):
            self.assertIn('voice: "auto"', text)
            self.assertNotRegex(text, r'(?i)auto-fallback|override based on context|primary voice')
        self.assertNotIn('auto_detect', self.architect)


class SyncReportTests(unittest.TestCase):
    def test_all_former_categories_are_mapped(self):
        report = (ROOT / 'docs/sync-reports/sync-2026-12-22.md').read_text(encoding='utf-8')
        rows = re.findall(r'(?m)^\| (\d+) \| [^|]+ \| `([a-z0-9-]+)`[^|]* \| ([^|]+) \|$', report)
        self.assertEqual([int(number) for number, _, _ in rows], list(range(1, 35)))
        # The report is history: later syncs may change an Upstream field, but slugs are stable.
        for number, slug, _ in rows:
            self.assertIn(slug, ENTRIES, number)


if __name__ == '__main__':
    unittest.main()

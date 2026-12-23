#!/usr/bin/env python3
"""Mechanical check of humanizer rewrites, and a leak test for unpublished texts.

    python3 scripts/check-rewrites.py check --run <name> [--baseline <name>]
    python3 scripts/check-rewrites.py leaks [--base <branch>] [--private <path>]...

The rules are described in specs/007-shared-pattern-catalog/contracts/check-rewrites.md.
Texts below eval/local/ are private: output about them has rule names and counts only.
"""
import argparse
from collections import namedtuple
from fractions import Fraction
import os
from pathlib import Path
import re
import subprocess
import sys
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
LOCAL = 'eval/local/'
SHINGLE = 8

RULES = ('first_person_singular', 'first_person_plural', 'dashes', 'numbers_added', 'numbers_dropped', 'quotes',
         'hypotheticals_added')
VERDICTS = ('current', 'upstream', 'tie', 'none')
ORIGINS = ('blog', 'upstream-tests')

Finding = namedtuple('Finding', 'rule detail count')
Result = namedtuple('Result', 'failures warnings first_person')


class CaseError(Exception):
    """An unreadable case or wrong usage. The message never contains text from a file."""


# --- annotations.yaml -------------------------------------------------------

def parse_scalar(raw, line_no):
    if raw[0] == '"':
        match = re.fullmatch(r'"((?:[^"\\]|\\["\\])*)"', raw)
        if not match:
            raise CaseError(f'line {line_no}: unsupported double-quoted value')
        return re.sub(r'\\(["\\])', r'\1', match.group(1))
    if raw[0] == "'":
        match = re.fullmatch(r"'((?:[^']|'')*)'", raw)
        if not match:
            raise CaseError(f'line {line_no}: unsupported single-quoted value')
        return match.group(1).replace("''", "'")
    if raw == '[]':
        return []
    if raw[0] in '[]{}|>&*!%@`#,?' or raw.startswith('- ') or ': ' in raw or ' #' in raw or raw.endswith(':'):
        raise CaseError(f'line {line_no}: unsupported syntax, quote the value')
    if raw in ('true', 'false'):
        return raw == 'true'
    if re.fullmatch(r'-?\d+', raw):
        return int(raw)
    if re.fullmatch(r'-?\d+\.\d+', raw):
        return float(raw)
    return raw


def parse_annotations(text):
    """Parse `key: scalar` and `key:` followed by `- item` lines. Anything else is an error."""
    data = {}
    open_list = None
    for line_no, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.lstrip().startswith('#'):
            continue
        item = re.fullmatch(r' *- +(\S.*?) *', line)
        if item and open_list is not None:
            data[open_list].append(parse_scalar(item.group(1), line_no))
            continue
        field = re.fullmatch(r'([A-Za-z_][A-Za-z0-9_]*):(?: +(\S.*?))? *', line)
        if not field:
            raise CaseError(f'line {line_no}: unsupported syntax')
        key, raw = field.groups()
        if key in data:
            raise CaseError(f'line {line_no}: duplicate key')
        if raw is None:
            data[key], open_list = [], key
        else:
            data[key], open_list = parse_scalar(raw, line_no), None
    return data


# --- Text preparation -------------------------------------------------------

def blank(match):
    """Replace a match by a space, but keep its line breaks so that line numbers stay right."""
    return ' ' + '\n' * match.group(0).count('\n')


FENCE = re.compile(r'^[ \t>]*(`{3,}|~{3,})[^\n]*\n(?:.*?^[ \t>]*\1[`~]*[ \t]*$|.*\Z)', re.M | re.S)
INLINE_CODE = re.compile(r'(?<!`)(`+)(?!`)((?:(?!\n[ \t>]*\n).)+?)(?<!`)\1(?!`)', re.S)
LINK_TARGET = re.compile(r'\]\((?:<[^>\n]*>|(?:[^()\s]|\([^()\s]*\))*)(?:\s+"[^"\n]*")?\)')
LINK_DEFINITION = re.compile(r'^[ \t]*\[[^\]^][^\]]*\]:[ \t]*\S+(?:[ \t]+["\'(].*)?[ \t]*$', re.M)
LINK_REFERENCE = re.compile(r'(?<=\])\[[^\]\n]*\]|\[\^[^\]\n]+\]')
BARE_URL = re.compile(r'<?\b(?:https?://|www\.)[^\s)>\]"\'”’—–]+>?')
SINGLE_START = r"(?<![A-Za-z0-9])['‘](?!(?:\d0s|tis|twas|em|cause|til|n)\b)(?=\S)"
SINGLE_QUOTE = re.compile(
    SINGLE_START + r"((?:[^'‘’\n]|\n(?![ \t>]*\n)|(?<=[A-Za-z0-9])['’](?=[A-Za-z0-9]))+)(?<=\S)['’](?![A-Za-z0-9])")
DOUBLE_QUOTE = re.compile(r'(?<![A-Za-z0-9])["“](?=\S)((?:[^"“”\n]|\n(?![ \t>]*\n))+)(?<=\S)["”](?![A-Za-z0-9])')


def strip_markup(text, keep_inline_code=False):
    text = FENCE.sub(blank, text)
    if keep_inline_code:
        text = INLINE_CODE.sub(lambda m: re.sub(r'["\'“”‘’]', '', m.group(0)), text)
    else:
        text = INLINE_CODE.sub(blank, text)
    text = LINK_TARGET.sub(']', text)
    text = LINK_DEFINITION.sub(blank, text)
    text = LINK_REFERENCE.sub(blank, text)
    return BARE_URL.sub(blank, text)


def unwrap_prose(source, rewrite):
    """Remove code fences that a worker put around its text, so that the rules see that text."""
    if not re.match(r'\s*(?:`{3,}|~{3,})', source):
        whole = re.fullmatch(r'\s*(`{3,}|~{3,})[^\n]*\n(.*)\n[ \t]*\1\s*', rewrite, re.S)
        if whole:
            rewrite = whole[2]
    source_code = plain(' '.join(m[0] for m in FENCE.finditer(source)))
    source_words = set(re.findall(r'\w+', FENCE.sub(blank, source).lower()))

    def unwrap(match):
        _, _, body = match[0].partition('\n')
        lines = body.split('\n')
        closed = re.fullmatch(r'[ \t>]*(?:`{3,}|~{3,})[ \t]*', lines[-1]) is not None
        body = '\n'.join(lines[:-1] if closed else lines)
        if plain(body) in source_code:
            return match[0]
        words = re.findall(r'\w+', body.lower())
        is_prose = len(words) >= 5 and sum(w in source_words for w in words) * 2 > len(words)
        return '\n' + body + '\n' if is_prose or not closed else match[0]

    return FENCE.sub(unwrap, rewrite)


def quote_spans(text):
    spans = [(m.start(), m.end(), m.group(1)) for m in DOUBLE_QUOTE.finditer(text)]
    for match in SINGLE_QUOTE.finditer(text):
        inside = any(start < match.start() < end for start, end, _ in spans)
        if not inside and len(match.group(1).split()) >= 3:
            spans.append((match.start(), match.end(), match.group(1)))
    # A double quotation inside a longer single one belongs to the outer one.
    return sorted(s for s in spans if not any(o[0] < s[0] and s[1] < o[1] for o in spans))


def plain(text):
    """Text for comparing quotations: one style of marks, no emphasis, single spaces."""
    text = re.sub(r'["“”‘’]', "'", text)
    text = re.sub(r'\n[ \t]*(?:>[ \t]?)+', '\n', text).replace('*', '')
    return re.sub(r'\s+', ' ', text).strip()


def quote_text(text):
    return plain(text).strip(' .,;:!?…\'_')


def contains(text, words):
    return re.search(r'(?<![A-Za-z0-9])' + re.escape(words) + r'(?![A-Za-z0-9])', text) is not None


def without_quotations(text, keep=lambda quotation: False):
    parts, position = [], 0
    for start, end, quotation in quote_spans(text):
        if not keep(quotation):
            parts += [text[position:start], ' ' + '\n' * quotation.count('\n')]
            position = end
    return ''.join(parts) + text[position:]


# --- Rules ------------------------------------------------------------------

ROMAN_ONE = re.compile(
    r"\b(?:Part|Chapter|Section|Volume|Vol\.|Book|Act|Appendix|Phase|Stage|Type|Class|Level|Tier|Grade|Title|Article|War)"
    r" I\b(?!['’])|\b(?:type|phase|class|stage|grade) I (?:errors?|trials?|stud(?:y|ies)|diabetes|clinical)\b")
LIST_ROMAN = re.compile(r'^[ \t>#]*I[.)](?=\s)', re.M)
MINE_NOUN = re.compile(r'\b(?:an?|the|this|that|each|every|old|open|gold|silver|coal|salt|copper|iron|land|data) mine\b', re.I)
WORD_START, WORD_END = r'(?<![A-Za-z0-9/])(?<![A-Za-z0-9]-)', r'(?![A-Za-z0-9/]|-[A-Za-z0-9])'  # not my-app, us-east-1
SINGULAR = re.compile(
    WORD_START + r"(?:I(?!\.[A-Za-z])|i(?=['’](?:m|ve|ll|d)\b| [a-z])|[Mm]e|(?:[Mm]y|MY)(?:self)?|[Mm]ine)" + WORD_END)
PLURAL = re.compile(
    WORD_START + r"(?:[Ww]e|WE|[Uu]s|[Oo]ur|OUR|[Oo]urs|[Oo]urselves|[Ll]et['’]s)" + WORD_END)
HYPOTHETICAL = re.compile(r"\b(?:would|could|might)(?:n['’]t)?\b", re.I)
DASH = re.compile(r'[—–―]|&[mn]dash;|(?<=[^\s|])[ \t]+-{2,3}(?:[ \t]+(?=[^\s|])|[ \t]*\n(?=[ \t]*[^\s|-]))')


def first_person(text):
    text = MINE_NOUN.sub(' ', LIST_ROMAN.sub(' ', ROMAN_ONE.sub(' ', text)))
    return len(SINGULAR.findall(text)), len(PLURAL.findall(text))


UNITS = {word: value for value, word in enumerate(
    'one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen '
    'seventeen eighteen nineteen'.split(), 1)}
TENS = {word: value * 10 for value, word in enumerate(
    'twenty thirty forty fifty sixty seventy eighty ninety'.split(), 2)}
MULTIPLIERS = {'hundred': 100, 'thousand': 1000, 'million': 10 ** 6, 'billion': 10 ** 9}
SMALL = r'(?:(?:' + '|'.join(TENS) + r')(?:-(?:' + '|'.join(list(UNITS)[:9]) + r'))?|(?:' + \
    '|'.join(sorted(UNITS, key=len, reverse=True)) + r'))'
MULTIPLIER = r'(?:' + '|'.join(MULTIPLIERS) + r')'
ORDINAL_TAIL = r'(?!-(?:first|second|third|fourth|fifth|sixth|seventh|eighth|ninth)\b)'
NUMBER_WORDS = re.compile(
    rf'\b(?:(?:{SMALL}|a) {MULTIPLIER}\b(?: {MULTIPLIER}\b|(?<=hundred) and {SMALL}(?= (?:thousand|million|billion)\b)'
    rf'| and {SMALL}\b(?! {MULTIPLIER}\b)| {SMALL}\b(?: {MULTIPLIER}\b)?)*|{SMALL}\b)(?P<half> and a half\b)?'
    + ORDINAL_TAIL, re.I)
BETWEEN = re.compile(rf'(\b(?:between|both) [a-z -]*?\b{MULTIPLIER}) and ', re.I)
DIGITS = r'(?:\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)*)'
NUMBER = re.compile(
    rf'(?P<money>[$€£])?(?P<digits>{DIGITS})(?:(?P<ordinal>st|nd|rd|th)\b|(?P<half> and a half\b)'
    rf'|(?P<scale>(?i:k|bn|m)|B)(?![A-Za-z0-9])|[ -](?P<word>(?i:{MULTIPLIER}))\b)?')
# "5-10M" and "$5 to $10 million": the first number has the scale of the second
RANGE = re.compile(rf'({DIGITS})((?:-|–| to )[$€£]?{DIGITS})((?i:k|bn)|[MB]|[ -](?i:{MULTIPLIER}))(?![A-Za-z0-9])')
WORD_RANGE = re.compile(rf'\b({SMALL})( to | or |-)({SMALL}) ({MULTIPLIER})\b', re.I)
NOT_A_NUMBER = re.compile(
    r'(?<![A-Za-z0-9$])\$[A-Z]{1,3}\$?\d+\b'                 # $A$1
    r'|(?<![A-Za-z0-9])[A-Za-z_]+\d[A-Za-z0-9_]*(?:\.\d+)*')  # v2.9.0, K8s, A1
VERSION = re.compile(r'(?<=[a-z] )(?<![A-Za-z0-9.])\d+\.\d*0(?![\d.]*\d)')
MONTHS = ('January February March April May June July August September October November December').split()
MONTH = '(?:' + '|'.join(MONTHS) + ')'
ISO_DATE = re.compile(r'(?<![\d-])(\d{4})-(0[1-9]|1[0-2])-(\d{2})(?![\d-])')
MONTH_DATE = re.compile(rf'\b({MONTH})(?= \d)|(?<=\d )({MONTH})\b')
LIST_MARKER = re.compile(r'^[ \t>]*\d{1,3}[.)](?=[ \t])', re.M)


def words_to_number(phrase):
    total = group = 0
    for word in re.split(r'[ -]', phrase.lower()):
        if word in MULTIPLIERS:
            factor = MULTIPLIERS[word]
            if factor == 100:
                group = (group or 1) * 100
            else:
                total += (group or 1) * factor
                group = 0
        elif word in UNITS or word in TENS:
            group += UNITS.get(word) or TENS[word]
    return total + group


def numbers(text):
    """Values in the text, from two up when written as a word."""
    text = LIST_MARKER.sub(' ', text)
    text = re.sub(r'\s+', ' ', NOT_A_NUMBER.sub(' ', text))
    text = ISO_DATE.sub(lambda m: f'{int(m[3])} {MONTHS[int(m[2]) - 1]} {m[1]}', text)
    text = re.sub(r'(?<=\d):00\b', '', text)
    text = BETWEEN.sub(r'\1, ', text)
    text = WORD_RANGE.sub(r'\1 \4\2\3 \4', text)
    text = RANGE.sub(r'\1\3\2\3', text)
    found = {f'{m[1] or m[2]}' for m in MONTH_DATE.finditer(text)}

    def take_version(match):
        """After a name, 3.10 is a version and not the same as 3.1."""
        word = re.search(r'([A-Za-z]+) $', text[:match.start()])
        if not word or not (word[1][0].isupper() or word[1] in ('version', 'release')):
            return match[0]
        found.add(match[0])
        return ' '

    def take_digits(match):
        if match['ordinal']:
            return ' '
        digits = match['digits'].replace(',', '')
        if digits.count('.') > 1:
            found.add(digits)
            return ' '
        value = Fraction(digits)
        scale = (match['scale'] or '')
        if match['half']:
            value += Fraction(1, 2)
        elif match['word']:
            value *= MULTIPLIERS[match['word'].lower()]
        elif scale.lower() == 'k':
            value *= 1000
        elif scale == 'M' or scale == 'm' and match['money']:
            value *= 10 ** 6
        elif scale == 'B' or scale.lower() == 'bn':
            value *= 10 ** 9
        found.add(value)
        return ' '

    text = NUMBER.sub(take_digits, VERSION.sub(take_version, text))
    for match in NUMBER_WORDS.finditer(text):
        half = match['half'] or ''
        value = words_to_number(match[0][:len(match[0]) - len(half)]) + (Fraction(1, 2) if half else 0)
        if value > 1:
            found.add(Fraction(value))
    return found


def show(value):
    if isinstance(value, Fraction):
        return str(value.numerator) if value.denominator == 1 else str(float(value))
    return value


def says_the_same(value, text, other):
    """1 and 0 have ordinary words as counterparts: "1 star" and "a star", "0 bugs" and "no bugs"."""
    words = {1: 'one|an?|single', 0: 'zero|no'}.get(value)
    nouns = re.findall(rf'(?<![\d.,$]){value} ([A-Za-z]+)', text) if words else []
    return bool(nouns) and all(
        re.search(rf'\b(?:{words})\s+(?:\w+\s+)?{re.escape(noun.rstrip("s"))}', other, re.I) for noun in nouns)


def number_findings(source, rewrite):
    """Compare raw texts. Numbers in code do not count, but a number may move into or out of inline code."""
    code_source, code_rewrite = (
        numbers(' '.join(m[2] for m in INLINE_CODE.finditer(FENCE.sub(blank, text)))) for text in (source, rewrite))
    source, rewrite = strip_markup(source), strip_markup(rewrite)
    quoted_source = [q for _, _, q in quote_spans(source)]
    quoted_rewrite = [q for _, _, q in quote_spans(rewrite)]
    out_source, out_rewrite = without_quotations(source), without_quotations(rewrite)
    in_source, in_rewrite = numbers(out_source), numbers(out_rewrite)

    def moved(quotations, other):
        """Numbers of quotations that the other text has without the marks."""
        other = plain(other)
        return set().union(*(numbers(q) for q in quotations if contains(other, quote_text(q))), set())

    added = in_rewrite - in_source - (code_source - code_rewrite) - moved(quoted_source, out_rewrite)
    dropped = in_source - in_rewrite - (code_rewrite - code_source) - moved(quoted_rewrite, out_source)
    added = {v for v in added if not says_the_same(v, out_rewrite, out_source)}
    dropped = {v for v in dropped if not says_the_same(v, out_source, out_rewrite)}
    for rule, values in (('numbers_added', added), ('numbers_dropped', dropped)):
        if values:
            yield Finding(rule, ', '.join(sorted(map(show, values))), len(values))


def quote_findings(source, rewrite):
    source, rewrite = (strip_markup(text, keep_inline_code=True) for text in (source, rewrite))
    source_text, rewrite_text = plain(source), plain(rewrite)
    old = list(dict.fromkeys(quote_text(q) for _, _, q in quote_spans(source)))
    new = list(dict.fromkeys(quote_text(q) for _, _, q in quote_spans(rewrite)))
    altered = [q for q in new if q and not contains(source_text, q)]
    dropped, short, unmarked = [], [], []
    for quotation in filter(None, old):
        if any(contains(q, quotation) for q in new):
            continue
        if contains(rewrite_text, quotation):
            unmarked.append(quotation)
        elif len(quotation.split()) <= 2:
            words = set(quotation.lower().split())
            if any(words & set(q.lower().split()) for q in new if q not in old and q not in altered):
                altered.append(quotation)
            else:
                short.append(quotation)
        else:
            dropped.append(quotation)

    def finding(items, label):
        return Finding('quotes', label + ' ' + ', '.join(f'"{q}"' for q in items), len(items))

    failures = [finding(items, label) for items, label in ((altered, 'altered'), (dropped, 'dropped')) if items]
    warnings = [finding(items, label) for items, label in ((short, 'dropped'), (unmarked, 'marks removed')) if items]
    return failures, warnings


def compare(source, rewrite, allow=frozenset(), expect_unchanged=False):
    source, rewrite = (text.replace('\r\n', '\n') for text in (source, rewrite))
    returned, rewrite = rewrite, unwrap_prose(source, rewrite)
    failures, warnings = [], []
    bare_source, bare_rewrite = strip_markup(source), strip_markup(rewrite)

    old = first_person(without_quotations(bare_source))
    new = first_person(without_quotations(bare_rewrite))
    for rule, before, after in zip(RULES[:2], old, new):
        if after > before and rule not in allow:
            target = warnings if before else failures
            target.append(Finding(rule, f'{before} -> {after}', after - before))

    before, after = (len(HYPOTHETICAL.findall(without_quotations(text))) for text in (bare_source, bare_rewrite))
    if after > before and 'hypotheticals_added' not in allow:
        warnings.append(Finding('hypotheticals_added', f'{before} -> {after}', after - before))

    source_text = plain(bare_source)
    dash_text = without_quotations(bare_rewrite, keep=lambda q: not contains(source_text, quote_text(q)))
    lines = [dash_text.count('\n', 0, m.start()) + 1 for m in DASH.finditer(dash_text)]
    if lines and 'dashes' not in allow:
        failures.append(Finding('dashes', 'line ' + ', '.join(map(str, lines)), len(lines)))

    failures += [f for f in number_findings(source, rewrite) if f.rule not in allow]

    if 'quotes' not in allow:
        quote_failures, quote_warnings = quote_findings(source, rewrite)
        failures += quote_failures
        warnings += quote_warnings

    if expect_unchanged:
        same = [re.sub(r'[“”]', '"', re.sub(r'[‘’]', "'", text)).strip() for text in (source, returned)]
        if same[0] != same[1]:
            failures.append(Finding('unchanged', 'differs from the source', 1))
    return Result(failures, warnings, sum(new))


# --- check ------------------------------------------------------------------

Case = namedtuple('Case', 'name private source allow expect_unchanged')


def read(path):
    try:
        return path.read_text(encoding='utf-8')
    except (OSError, UnicodeDecodeError) as error:
        raise CaseError(f'cannot read {path.name} ({type(error).__name__})') from None


def load_case(directory, private):
    try:
        annotations = directory / 'annotations.yaml'
        if not annotations.is_file():
            if private:
                raise CaseError('annotations.yaml is missing')
            return None
        data = parse_annotations(read(annotations))
        if 'origin' not in data and not private:
            return None
        if data.get('origin') not in ORIGINS:
            raise CaseError(f'origin must be one of {", ".join(ORIGINS)}')
        if data.get('verdict') not in VERDICTS:
            raise CaseError(f'verdict must be one of {", ".join(VERDICTS)}')
        allow = data.get('allow', [])
        if not isinstance(allow, list) or not set(map(str, allow)) <= set(RULES):
            raise CaseError(f'allow must be a list of {", ".join(RULES)}')
        unchanged = data.get('expect_unchanged', False)
        if not isinstance(unchanged, bool):
            raise CaseError('expect_unchanged must be true or false')
        return Case(directory.name, private, read(directory / 'source.md'), set(allow), unchanged)
    except CaseError as error:
        raise CaseError(f'{directory.name}: {error}') from None


def load_cases():
    cases = []
    for base, private in ((ROOT / 'eval/cases', False), (ROOT / LOCAL / 'cases', True)):
        if base.is_dir():
            cases += filter(None, (load_case(d, private) for d in sorted(base.iterdir()) if d.is_dir()))
    if not cases:
        raise CaseError('no cases found')
    return cases


def run_folders(name):
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]*', name):
        raise CaseError('a run name has letters, digits, dots, hyphens and underscores only')
    folders = {False: ROOT / 'eval/runs' / name, True: ROOT / LOCAL / 'runs' / name}
    if not any(folder.is_dir() for folder in folders.values()):
        raise CaseError(f'no run named {name}')
    return folders


def check_case(case, folders):
    path = folders[case.private] / f'{case.name}.md'
    if not path.is_file():
        return None
    try:
        rewrite = read(path)
    except CaseError as error:
        raise CaseError(f'{case.name}: {error}') from None
    if not rewrite.strip():
        return None
    try:
        return compare(case.source, rewrite, case.allow, case.expect_unchanged)
    except Exception as error:  # the message of an unexpected error can hold words of a private text
        raise CaseError(f'{case.name}: internal error ({type(error).__name__})') from None


def total(findings):
    return sum(f.count for f in findings)


def describe(findings, private):
    if private:
        counts = {}
        for finding in findings:
            counts[finding.rule] = counts.get(finding.rule, 0) + finding.count
        return '; '.join(f'{rule}: {count}' for rule, count in counts.items())
    return '; '.join(f'{f.rule}: {f.detail}' for f in findings)


def compare_runs(before, after):
    if before is None or after is None:
        return 'baseline: missing' if before is None else 'baseline: present'
    failures = total(before.failures), total(after.failures)
    warnings = total(before.warnings), total(after.warnings)
    text = (f'baseline: failures {failures[0]} -> {failures[1]}, warnings {warnings[0]} -> {warnings[1]}, '
            f'first person {before.first_person} -> {after.first_person}')
    if failures[1] > failures[0]:
        return text + ' | worse'
    if warnings[1] > warnings[0]:
        return text + ' | review'
    return text


def command_check(args):
    folders = run_folders(args.run)
    baseline = run_folders(args.baseline) if args.baseline else None
    cases = load_cases()
    if not (ROOT / LOCAL / 'cases').is_dir():
        print('NOTE     eval/local/cases is absent, only the public cases are checked')
    tally = {'PASS': 0, 'FAIL': 0, 'MISSING': 0}
    warned = 0
    for case in cases:
        result = check_case(case, folders)
        status = 'MISSING' if result is None else 'FAIL' if result.failures else 'PASS'
        tally[status] += 1
        parts = [f'{status:<8} {case.name}']
        if result and result.failures:
            parts.append(describe(result.failures, case.private))
        if result and result.warnings:
            warned += 1
            parts.append('warning: ' + describe(result.warnings, case.private))
        if baseline:
            parts.append(compare_runs(check_case(case, baseline), result))
        print(' | '.join(parts).replace('\n', ' '))
    print(f'{tally["PASS"]} passed, {tally["FAIL"]} failed, {tally["MISSING"]} missing, {warned} with warnings')
    return 1 if tally['FAIL'] or tally['MISSING'] else 0


# --- leaks ------------------------------------------------------------------

def git(*args):
    run = subprocess.run(['git', *args], cwd=ROOT, capture_output=True)
    if run.returncode:
        raise CaseError(f'git {args[0]} failed')
    return run.stdout


def git_paths(*args):
    return [os.fsdecode(p) for p in git(*args, '-z').split(b'\0') if p]


def numbered_words(lines):
    """Pairs of normalized word and line number, for an iterable of (line number, line)."""
    return [(word, number) for number, line in lines for word in re.findall(r'[^\W_]+', line.lower())]


def shingles(words):
    for start in range(len(words) - SHINGLE + 1):
        yield tuple(word for word, _ in words[start:start + SHINGLE]), words[start][1]


def text_lines(data):
    encoding = 'utf-16' if data[:2] in (b'\xff\xfe', b'\xfe\xff') else 'utf-8'
    return enumerate(unicodedata.normalize('NFKC', data.decode(encoding, 'replace')).splitlines(), 1)


def private_shingles(extra):
    paths = [*(ROOT / LOCAL).glob('cases/*/source.md'), *(ROOT / LOCAL).glob('runs/**/*.md')]
    for name in extra:
        path = Path(name) if os.path.isabs(name) else Path.cwd() / name
        if not path.is_file():
            raise CaseError('a --private file does not exist')
        paths.append(path)
    known = set()
    for path in paths:
        known.update(shingle for shingle, _ in shingles(numbered_words(text_lines(path.read_bytes()))))
    return known


def changed_files(commit):
    """(path, blob id) of each file that a commit adds or changes, compared with every parent."""
    parts = git('diff-tree', '--root', '-r', '-m', '--no-renames', '--no-commit-id', '--raw', '--no-abbrev', '-z',
                '--diff-filter=d', commit).split(b'\0')
    # Each entry is ":<old mode> <new mode> <old id> <new id> <status>", followed by its path
    for entry, path in zip(parts[::2], parts[1::2]):
        _, mode, _, blob, _ = entry.decode().split(' ')
        if mode != '160000':  # a submodule has no content here
            yield os.fsdecode(path), blob


def command_leaks(args):
    known = private_shingles(args.private)
    if not known:
        print('nothing to compare: no private texts found')
        return 2
    try:
        commits = git('rev-list', f'{args.base}..HEAD').decode().split()
    except CaseError:
        raise CaseError(f'unknown base branch {args.base}') from None
    matches, seen = [], set()

    def scan(place, lines):
        for shingle, number in shingles(numbered_words(lines)):
            if shingle in known and (not matches or matches[-1] != f'{place}:{number}'):
                matches.append(f'{place}:{number}')

    for path in git_paths('ls-files'):
        full = ROOT / path
        if path.startswith(LOCAL):
            matches.append(f'{path}: private folder is tracked')
        elif full.is_symlink():
            scan(path, [(1, os.readlink(full))])
        elif full.is_file():
            scan(path, text_lines(full.read_bytes()))
    for path in git_paths('diff', '--cached', '--name-only', '--no-renames', '--diff-filter=d'):
        if not path.startswith(LOCAL):
            scan(f'staged {path}', text_lines(git('show', f':{path}')))
    for commit in commits:
        short = commit[:10]
        scan(f'commit {short} message', text_lines(git('show', '-s', '--format=%B', commit)))
        for path, blob in changed_files(commit):
            if path.startswith(LOCAL):
                matches.append(f'commit {short} {path}: private folder was committed')
            elif (path, blob) not in seen:
                seen.add((path, blob))
                scan(f'commit {short} {path}', text_lines(git('cat-file', 'blob', blob)))
    matches = list(dict.fromkeys(matches))
    for match in matches:
        print(f'LEAK     {match}')
    print(f'{len(matches)} matches in tracked files, staged content and {len(commits)} commits')
    return 1 if matches else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    commands = parser.add_subparsers(dest='command', required=True)
    check = commands.add_parser('check', help='check the rewrites of a run')
    check.add_argument('--run', required=True)
    check.add_argument('--baseline')
    check.set_defaults(function=command_check)
    leaks = commands.add_parser('leaks', help='look for unpublished text in the repository')
    leaks.add_argument('--base', default='main')
    leaks.add_argument('--private', action='append', default=[], metavar='PATH')
    leaks.set_defaults(function=command_leaks)
    args = parser.parse_args()
    try:
        return args.function(args)
    except CaseError as error:
        print(f'error: {error}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())

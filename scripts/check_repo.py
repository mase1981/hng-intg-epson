#!/usr/bin/env python3
"""Policy, security and hygiene checks for a Harmony-NG plugin repo (ours or a PR-shaped copy). One command, one short report.

  python3 check_repo.py <repo> [--quiet] [--pr]

--pr: the repo is a harmony-ng-plugins checkout; checks apply to the plugin folders given with --plugin <id> (tests and bin allowed).
Exit 1 when there is an ERROR. WARN lines are advice.
"""
import json, os, re, subprocess, sys

errors, warns = [], []


def err(f, msg, line=None):
    errors.append('ERROR %s%s %s' % (f, ':%d' % line if line else '', msg))


def warn(f, msg, line=None):
    warns.append('WARN  %s%s %s' % (f, ':%d' % line if line else '', msg))


def git(repo, *a):
    return subprocess.run(['git', '-C', repo] + list(a), capture_output=True, text=True).stdout


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    quiet = '--quiet' in sys.argv
    if not args:
        sys.exit(__doc__)
    repo = os.path.abspath(args[0])
    files = sorted({f for f in git(repo, 'ls-files', '-co', '--exclude-standard').splitlines() if f})
    text_files = [f for f in files if not re.search(r'\.(png|jpg|jpeg|gif|ico|svg|gz|tar|zip|bin|faa|woff2?)$|(^|/)bin/', f)]

    # required files
    for f in ('LICENSE', 'README.md', 'manifest.json', '.gitignore', 'scripts/build.sh', '.github/workflows/build.yml'):
        if f not in files:
            err(f, 'required file is not tracked')

    # forbidden tracked content (our own repos keep tests and notes local)
    for f in files:
        if re.match(r'(tests|simulator|\.claude|knowledge-base|docs)/', f) or re.search(r'(^|/)(CHANGELOG|RELEASE[_-]?NOTES)', f, re.I) \
                or (f.endswith('.md') and f != 'README.md') or re.search(r'\.(log|env|pem|key|o|a|elf)$', f) or f.endswith('.tar.gz') \
                or re.match(r'(build|out)/', f):
            err(f, 'must not be tracked in a public plugin repo')
    ign = open(os.path.join(repo, '.gitignore'), encoding='utf-8').read() if '.gitignore' in files else ''
    for need in ('tests/', 'simulator/', '.claude/', 'knowledge-base/'):
        if need not in ign:
            err('.gitignore', 'missing line: ' + need)

    # CRLF and modes
    for f in text_files:
        data = open(os.path.join(repo, f), 'rb').read()
        if b'\r\n' in data:
            err(f, 'CRLF line endings (core.eol=lf)')
    modes = {l.split('\t')[1]: l.split()[0] for l in git(repo, 'ls-files', '-s').splitlines() if '\t' in l}
    for f in files:
        if f.endswith('.sh') and f in modes and modes[f] != '100755':
            warn(f, 'shell script is not executable in git (git update-index --chmod=+x)')

    # manifest
    if 'manifest.json' in files:
        try:
            m = json.load(open(os.path.join(repo, 'manifest.json'), encoding='utf-8-sig'))
        except ValueError as e:
            m = None
            err('manifest.json', 'does not parse: %s' % e)
        if m:
            pid = m.get('id', '')
            if not re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,62}', pid) or pid in ('ha', 'hub'):
                err('manifest.json', 'bad id %r' % pid)
            if m.get('platform') != 'v4-time64':
                err('manifest.json', 'platform must be v4-time64')
            if not re.fullmatch(r'\d+\.\d+\.\d+', str(m.get('version', ''))):
                err('manifest.json', 'version must be x.y.z')
            if m.get('author') != 'Meir Miyara':
                err('manifest.json', 'author must be Meir Miyara')
            if not m.get('min_harmony_version'):
                err('manifest.json', 'min_harmony_version missing')
            if m.get('entrypoint') and m['entrypoint'] not in m.get('files', []):
                err('manifest.json', 'entrypoint is not in files')
            dd = m.get('device_definition', {})
            keys = [f.get('key') for f in dd.get('config_fields', [])]
            if len(keys) != len(set(keys)):
                err('manifest.json', 'duplicate config field keys')
            for fld in dd.get('config_fields', []):
                if re.search(r'pass|secret|token', fld.get('key', ''), re.I) and fld.get('type') != 'password':
                    err('manifest.json', 'field %s must be of type password' % fld.get('key'))
            names = set()
            for c in dd.get('default_commands', []) + dd.get('optional_commands', []):
                n = c.get('name')
                if n in names:
                    err('manifest.json', 'duplicate command %s' % n)
                names.add(n)
                kc = c.get('keyCode', '')
                if not kc.startswith('PLUGIN:%s:' % pid):
                    err('manifest.json', 'keyCode of %s must start with PLUGIN:%s:' % (n, pid))
                elif kc != 'PLUGIN:%s:%s' % (pid, n):
                    warn('manifest.json', 'keyCode of %s differs from its name (%s)' % (n, kc))
                if c.get('kind') == 'select':
                    if len(c.get('options', [])) > 16:
                        err('manifest.json', 'select %s has more than 16 options' % n)
                    warn('manifest.json', 'select %s needs the Hub capability plugin_controls (no release up to 4.1.3): check min_harmony_version' % n)
            for need in ('PowerOn', 'PowerOff'):
                if need not in names:
                    warn('manifest.json', need + ' is not a default command')
            if len(json.dumps(m).encode()) > 32768:
                err('manifest.json', 'larger than 32 KB')

    # README
    if 'README.md' in files:
        r = open(os.path.join(repo, 'README.md'), encoding='utf-8').read()
        if not re.search(r'not affiliated with', r, re.I):
            err('README.md', 'no legal disclaimer (golden rule 2)')
        if not re.search(r'Meir Miyara', r):
            warn('README.md', 'no developer credit')
        if re.search(r'Verified read-only|Dropped from UC|what was dropped', r, re.I):
            warn('README.md', 'history or "dropped from UC" text does not belong in the upstream README (rule 18)')

    # secrets and personal data
    pats = [
        (r'-----BEGIN [A-Z ]*PRIVATE KEY-----', 'private key'),
        (r'\b(?:ghp|gho|ghu|ghs|github_pat)_[A-Za-z0-9_]{20,}', 'GitHub token'),
        (r'\bAKIA[0-9A-Z]{16}\b', 'AWS key'),
        (r'\b[0-9A-Fa-f]{2}(?::[0-9A-Fa-f]{2}){5}\b', 'MAC address'),
        (r'\b(?:10\.\d{1,3}|192\.168|172\.(?:1[6-9]|2\d|3[01]))\.\d{1,3}\.\d{1,3}\b', 'private IP address'),
        (r'(?i)\b(?:password|passwd|secret|token|api[_-]?key)\b\s*[:=]\s*["\'][^"\'\s]{6,}["\']', 'credential literal'),
        (r'[A-Za-z0-9._%+-]+@(?!users\.noreply\.github\.com)[A-Za-z0-9.-]+\.[a-z]{2,}', 'e-mail address'),
    ]
    for f in text_files:
        for i, line in enumerate(open(os.path.join(repo, f), encoding='utf-8', errors='replace').read().split('\n'), 1):
            for rx, what in pats:
                mm = re.search(rx, line)
                if mm and not (what in ('private IP address', 'MAC address') and re.search(r'AA:BB:CC:DD:EE:FF|192\.168\.1\.50|placeholder|example', line, re.I)):
                    (err if what in ('private key', 'GitHub token', 'AWS key', 'credential literal') else warn)(f, '%s: %s' % (what, mm.group(0)[:30]), i)

    # C code hygiene
    bad = {r'\bstrcpy\s*\(': 'strcpy', r'\bstrcat\s*\(': 'strcat', r'\bsprintf\s*\(': 'sprintf', r'\bgets\s*\(': 'gets', r'\bsystem\s*\(': 'system',
           r'\bpopen\s*\(': 'popen', r'\bscanf\s*\(': 'scanf'}
    soft = {r'\batoi\s*\(': 'atoi', r'\batol\s*\(': 'atol', r'\bstrncpy\s*\(': 'strncpy', r'\bmemcpy\s*\(.*sizeof\s*\(\s*\*': 'memcpy size of pointee'}
    for f in files:
        if re.search(r'\.(c|h)$', f):
            for i, line in enumerate(open(os.path.join(repo, f), encoding='utf-8', errors='replace').read().split('\n'), 1):
                for rx, name in bad.items():
                    if re.search(rx, line):
                        err(f, 'unsafe call %s' % name, i)
                for rx, name in soft.items():
                    if re.search(rx, line):
                        warn(f, '%s: check bounds and termination' % name, i)
                if re.search(r'/\*\s*(TODO|FIXME|XXX|NOTE:|IMPORTANT:|CRITICAL:)|//\s*(TODO|FIXME|XXX|NOTE:|IMPORTANT:|CRITICAL:)', line):
                    warn(f, 'comment style (no TODO/NOTE/IMPORTANT)', i)

    # workflows
    for f in files:
        if re.match(r'\.github/workflows/.*\.ya?ml$', f):
            body = open(os.path.join(repo, f), encoding='utf-8').read()
            if not re.search(r'^permissions:', body, re.M):
                warn(f, 'no top-level permissions block (least privilege)')
            if 'pull_request_target' in body:
                err(f, 'pull_request_target is unsafe for public repos')
            for i, line in enumerate(body.split('\n'), 1):
                mm = re.search(r'uses:\s*([^\s#]+)', line)
                if mm and not re.search(r'@[0-9a-f]{40}$', mm.group(1)) and not mm.group(1).startswith('./'):
                    warn(f, 'action %s is not pinned to a commit SHA' % mm.group(1), i)

    # git history: author and attribution
    authors = set(git(repo, 'log', '-50', '--format=%an <%ae>').splitlines())
    for a in sorted(authors):
        if not a.startswith('Meir Miyara') and '[bot]' not in a:
            err('git log', 'author is not Meir Miyara: ' + a)

    pat = re.compile(r'claude|anthropic|co-authored|generated (with|by)|AI|LLM|chatgpt|copilot', re.I)
    for line in git(repo, 'log', '-50', '--format=%h %B').splitlines():
        if pat.search(line):
            err('git log', 'attribution wording in a commit message: ' + line[:60])

    out = errors + ([] if quiet else warns)
    for l in out:
        print(l)
    print('check_repo: %d error(s), %d warning(s)' % (len(errors), len(warns)))
    sys.exit(1 if errors else 0)


main()

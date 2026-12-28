"""Select and reproduce a Gallery release merge. Never execute upstream build code here."""
import os
import re
import subprocess as sp
from pathlib import Path

UPSTREAM = 'FossifyOrg/Gallery'
FORK = 'Jefferderp/Gallery'
VERSION = r'[0-9]+\.[0-9]+\.[0-9]+'
REVISION = rf'({VERSION})-refresh\.([1-9][0-9]*)'


def run(*args, **kwargs):
    return sp.check_output(args, text=True, **kwargs).strip()


def stable(repo):
    return run('gh', 'api', '--paginate', f'repos/{repo}/releases?per_page=100',
               '--jq', '.[] | select(.draft == false and .prerelease == false) | .tag_name').splitlines()


def number(version):
    return tuple(map(int, version.split('.')))


def select(upstream, fork, requested, verify):
    published = [m.groups() for tag in fork if (m := re.fullmatch(REVISION, tag))]
    base, revision = max(published, key=lambda pair: (number(pair[0]), int(pair[1])))
    previous = f'{base}-refresh.{revision}'
    if requested:
        if requested != f'{base}-refresh.{int(revision) + 1}' or base not in upstream:
            raise SystemExit('Manual tag must be the next fork revision of the current stable release')
        return previous, base, requested
    pending = [v for v in upstream if re.fullmatch(VERSION, v) and number(v) > number(base)]
    if pending:
        version = min(pending, key=number)
        return previous, version, f'{version}-refresh.1'
    if base not in upstream:
        raise SystemExit(f'Cannot confirm current upstream release {base}')
    print(f'Already published {previous}; no newer stable release.')
    if verify:
        return previous, base, previous
    return None


def properties(ref, version):
    text = run('git', 'show', f'{ref}:gradle.properties')
    values = dict(line.split('=', 1) for line in text.splitlines() if '=' in line)
    if values['APP_ID'] != 'org.fossify.gallery' or values['VERSION_NAME'] != version:
        raise SystemExit(f'Unexpected package or version at {ref}')
    return int(values['VERSION_CODE'])


def merge(version):
    run('git', 'fetch', '--no-tags', f'https://github.com/{UPSTREAM}.git', f'refs/tags/{version}')
    commit = run('git', 'rev-parse', 'FETCH_HEAD^{commit}')
    code = properties(commit, version)
    if sp.run(['git', 'merge-base', '--is-ancestor', commit, 'HEAD']).returncode:
        # A fixed identity and date give independent runners identical merge commits.
        date = run('git', 'show', '-s', '--format=%cI', commit)
        for role in ('AUTHOR', 'COMMITTER'):
            os.environ[f'GIT_{role}_NAME'] = 'github-actions[bot]'
            os.environ[f'GIT_{role}_EMAIL'] = '41898282+github-actions[bot]@users.noreply.github.com'
            os.environ[f'GIT_{role}_DATE'] = date
        result = sp.run(['git', 'merge', '--no-ff', '--no-commit', commit])
        if result.returncode not in (0, 1) or run('git', 'rev-parse', 'MERGE_HEAD') != commit:
            raise SystemExit('Could not merge upstream')
        # The fork owns its automation, regression tests and installation notes.
        paths = ['--', '.github', 'README.md']
        run('git', 'add', '-A', *paths)
        run('git', 'restore', '--source=HEAD', '--staged', '--worktree', *paths)
        conflicts = run('git', 'diff', '--name-only', '--diff-filter=U')
        if conflicts:
            raise SystemExit(f'Manual merge required:\n{conflicts}')
        run('git', 'diff', '--cached', '--exit-code', *paths)
        run('git', 'commit', '-m', f'Merge Fossify Gallery {version} into auto-refresh')
    if properties('HEAD', version) != code:
        raise SystemExit('Merged version code differs from upstream')
    return code, run('git', 'rev-parse', 'HEAD')


def main():
    if run('git', 'rev-parse', 'HEAD') != os.environ['GITHUB_SHA']:
        raise SystemExit('Wrong fork checkout')
    candidate = select(stable(UPSTREAM), stable(FORK), os.getenv('REQUESTED_TAG'),
                       os.getenv('VERIFY_ONLY') == 'true')
    if not candidate:
        return
    previous, version, tag = candidate
    base = previous.split('-')[0]
    prior = f'refs/tags/{previous}'
    run('git', 'merge-base', '--is-ancestor', prior, 'HEAD')
    old_code = properties(prior, base)
    code, sha = merge(version)
    if (version != base and code <= old_code) or (version == base and code != old_code):
        raise SystemExit('Unexpected Android version code progression')
    print(f'{tag}: version code {code}, commit {sha}')
    with Path(os.environ['GITHUB_OUTPUT']).open('a') as output:
        print(f'tag={tag}\nversion={version}\ncode={code}\nsha={sha}\napk=gallery-{code}-foss-release.apk', file=output)


if __name__ == '__main__':
    main()

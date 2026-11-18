"""Offline behavioral tests: every change is made in an isolated real Git repository."""
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location('check_upstream', Path(__file__).parents[1] / 'check-upstream.py')
upstream = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(upstream)
ROOT = 'content/docs/standalone/latest'
PAGE = ROOT + '/guide.md'
INDEX = ROOT + '/_index.md'
LOCAL_URL = '/docs/standalone/latest/dranik/'
LOCAL_PAGES = [{'path': 'content-rus/docs/standalone/latest/dranik.md',
                'url': LOCAL_URL, 'owner': 'dranik'}]


class RepositoryCase(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.repo = Path(self.temp.name)
        self.git('init', '-q')
        self.git('config', 'user.email', 'test@example.invalid')
        self.git('config', 'user.name', 'Offline tests')
        self.put(INDEX, '---\ntitle: Version 1.7.x\n---\n')
        self.put(PAGE, '# Guide\nOriginal prose.\n')
        self.base = self.commit('accepted English')
        self.source = {'content_root': ROOT, 'version': '1.7.x'}
        self.config = {'allowed_version': '1.7.x'}

    def git(self, *args):
        return subprocess.check_output(['git', *args], cwd=self.repo, stderr=subprocess.PIPE).decode().strip()

    def put(self, path, text):
        target = self.repo / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)

    def commit(self, message):
        self.git('add', '-A')
        self.git('commit', '-qm', message)
        return self.git('rev-parse', 'HEAD')

    def prepare(self, target=None, known=None):
        return upstream.prepare(self.base, target or self.git('rev-parse', 'HEAD'), self.source,
                                self.config, known or {}, repo=self.repo)

    def test_rename_and_delete_keep_both_sides_of_change(self):
        self.put('assets/shared/old.md', 'Distinct long shared text.\n' * 20)
        self.put('assets/shared/deleted.md', 'Removed shared text.\n')
        self.base = self.commit('add shared files')
        self.git('mv', 'assets/shared/old.md', 'assets/shared/new.md')
        self.git('rm', 'assets/shared/deleted.md')
        target = self.commit('rename and remove')
        rows = {r['path']: r for r in upstream.changed_files(self.base, target, repo=self.repo)}
        renamed = rows['assets/shared/new.md']
        self.assertTrue(renamed['status'].startswith('R'))
        self.assertEqual(renamed['old_path'], 'assets/shared/old.md')
        self.assertEqual(renamed['new_path'], 'assets/shared/new.md')
        self.assertIsNone(rows['assets/shared/deleted.md']['new_path'])

    def test_new_nested_include_impacts_page_and_is_snapshotted(self):
        self.put(PAGE, '{{< reuse "shared/outer.md" >}}\n')
        self.put('assets/shared/outer.md', '{{< reuse-append "shared/inner.md" >}}\n')
        self.put('assets/shared/inner.md', 'New nested prose.\n')
        report, _, after = self.prepare(self.commit('new nested dependency'))
        nested = next(r for r in report['changes'] if r['path'] == 'assets/shared/inner.md')
        self.assertEqual(nested['category'], 'shared_content')
        self.assertEqual(nested['affected_pages'], [PAGE])
        self.assertEqual(report['candidate_dependencies']['assets/shared/inner.md'], [PAGE])
        self.assertEqual(after['assets/shared/inner.md'], b'New nested prose.\n')

    def test_new_reference_to_unchanged_asset_queues_dependency_and_packet(self):
        asset = 'assets/shared/existing.md'
        self.put(asset, 'Existing English shared prose.\n')
        self.base = self.commit('unreferenced existing asset')
        self.put(PAGE, '{{< reuse "shared/existing.md" >}}\n')
        report, before, after = self.prepare(self.commit('start rendering existing asset'))
        dependency = next(r for r in report['changes'] if r['path'] == asset)
        self.assertEqual(dependency['status'], 'DEPENDENCY')
        self.assertEqual(dependency['category'], 'shared_content')
        self.assertEqual(dependency['affected_pages'], [PAGE])
        self.assertEqual(dependency['old_sha256'], dependency['new_sha256'])
        self.assertIsNotNone(dependency['old_sha256'])
        out = self.repo / 'new-dependency-packet'
        upstream.write_packet(out, report, before, after, repo=self.repo)
        for snapshot in ['english-before', 'english-after']:
            self.assertEqual((out / snapshot / asset).read_text(), 'Existing English shared prose.\n')
        self.assertEqual(report['translation_file_count'], 2)

    def test_github_shortcode_variants_are_all_recorded_as_external_references(self):
        urls = ['https://example.invalid/plain.yaml', 'https://example.invalid/yaml.yaml',
                'https://example.invalid/table.yaml']
        self.put(PAGE, '\n'.join('{{< ' + name + ' url="' + url + '" >}}'
                                  for name, url in zip(['github', 'github-yaml', 'github-table'], urls)))
        report, _, _ = self.prepare(self.commit('external shortcode variants'))
        self.assertEqual(report['external_references']['candidate'], {url: [PAGE] for url in urls})

    def test_local_url_collisions_cover_leaf_and_page_bundles(self):
        # Candidate blobs come from Git, never from translated local content.
        candidates = [ROOT + '/dranik.md', ROOT + '/dranik/index.md', ROOT + '/dranik/_index.md']
        for path in candidates:
            self.put(path, '# Upstream page\n')
        self.put(ROOT + '/unrelated.md', '# Unrelated\n')
        _, _, after = self.prepare(self.commit('potential local route collisions'))
        for path in candidates:
            with self.subTest(path=path):
                rows = upstream.local_url_collisions({path: after[path]}, LOCAL_PAGES)
                self.assertTrue(rows, path)
                self.assertEqual(rows[0]['url'], LOCAL_URL)
                self.assertIn(path, rows[0]['upstream_paths'])
        self.assertEqual(upstream.local_url_collisions(
            {ROOT + '/unrelated.md': after[ROOT + '/unrelated.md']}, LOCAL_PAGES), [])

    def test_explicit_frontmatter_url_and_alias_collision_require_review(self):
        pages = {ROOT + '/other.md': '---\nurl: ' + LOCAL_URL + '\n---\n# Other\n',
                 ROOT + '/another.md': '---\naliases:\n  - ' + LOCAL_URL + '\n---\n# Another\n'}
        for path, text in pages.items():
            self.put(path, text)
        _, _, after = self.prepare(self.commit('explicit routes collide'))
        for path in pages:
            with self.subTest(path=path):
                rows = upstream.local_url_collisions({path: after[path]}, LOCAL_PAGES)
                self.assertTrue(rows, 'Explicit URL/alias must be collision or manual review')
                self.assertEqual(rows[0]['url'], LOCAL_URL)
                self.assertIn(path, rows[0]['upstream_paths'])

    def test_removed_include_still_impacts_its_former_page(self):
        self.put(PAGE, '{{< reuse "shared/gone.md" >}}\n')
        self.put('assets/shared/gone.md', 'Old shared text.\n')
        self.base = self.commit('included before')
        self.put(PAGE, 'No include now.\n')
        self.git('rm', 'assets/shared/gone.md')
        report, _, _ = self.prepare(self.commit('remove dependency'))
        removed = next(r for r in report['changes'] if r['path'] == 'assets/shared/gone.md')
        self.assertEqual(removed['category'], 'shared_content')
        self.assertEqual(removed['affected_pages'], [PAGE])
        self.assertNotIn('assets/shared/gone.md', report['candidate_dependencies'])

    def test_known_rendered_dependency_covers_nonliteral_include(self):
        self.put('assets/shared/generated.md', 'Before\n')
        self.base = self.commit('dependency traced by Hugo')
        self.put('assets/shared/generated.md', 'After\n')
        report, _, _ = self.prepare(self.commit('change traced dependency'),
                                   {'assets/shared/generated.md': [PAGE]})
        self.assertEqual(report['affected_pages'], [PAGE])
        self.assertEqual(report['translation_file_count'], 1)

    def test_version_rollover_and_unknown_are_blocked(self):
        for title, expected in [('Version 1.8.x', '1.8.x'), ('Unversioned docs', None)]:
            with self.subTest(title=title):
                self.put(INDEX, '---\ntitle: ' + title + '\n---\n')
                report, _, _ = self.prepare(self.commit(title))
                self.assertEqual(report['candidate_version'], expected)
                self.assertEqual(report['version_gate'], 'blocked')

    def test_same_version_nonancestor_is_blocked(self):
        self.put(PAGE, 'Accepted branch extension\n')
        self.base = self.commit('advance accepted baseline')
        self.git('checkout', '-qb', 'diverged', self.base + '^')
        self.put(PAGE, 'Different branch\n')
        report, _, _ = self.prepare(self.commit('divergent candidate'))
        self.assertFalse(report['baseline_is_ancestor'])
        self.assertEqual(report['candidate_version'], '1.7.x')
        self.assertEqual(report['version_gate'], 'blocked')

    def test_local_content_excluded_from_dependency_scan_and_collisions_flagged(self):
        self.put('content-rus/guide.md', '{{< reuse "shared/private.md" >}}\n')
        self.put('assets/shared/private.md', 'Not part of English docs\n')
        self.put('translation/source.json', '{"local": true}\n')
        self.put('content/docs/kubernetes/latest/guide.md', 'Other product\n')
        report, _, after = self.prepare(self.commit('local namespace collisions'))
        rows = {r['path']: r for r in report['changes']}
        self.assertEqual(rows['content-rus/guide.md']['category'], 'local_collision')
        self.assertEqual(rows['translation/source.json']['category'], 'local_collision')
        self.assertEqual(rows['assets/shared/private.md']['category'], 'out_of_scope')
        self.assertEqual(rows['content/docs/kubernetes/latest/guide.md']['category'], 'out_of_scope')
        self.assertNotIn('content-rus/guide.md', after)
        self.assertEqual(report['translation_file_count'], 0)

    def test_unresolved_and_cyclic_includes_are_reported_without_recursion_failure(self):
        self.put(PAGE, '{{< reuse "shared/cycle.md" >}}\n{{< reuse .Params.fragment >}}\n{{< reuse "../escape.md" >}}\n')
        self.put('assets/shared/cycle.md', '{{< reuse "shared/cycle.md" >}}\n{{< reuse "shared/missing.md" >}}\n')
        report, _, _ = self.prepare(self.commit('dynamic and cyclic includes'))
        unresolved = report['unresolved_includes']['candidate']
        self.assertEqual(len(unresolved), 3)
        self.assertEqual(report['candidate_dependencies']['assets/shared/cycle.md'], [PAGE])
        self.assertEqual({r[2] for r in unresolved}, {'.Params.fragment', '../escape.md', 'shared/missing.md'})

    def test_packet_preserves_dirty_russian_worktree_and_accepted_baseline(self):
        self.put(PAGE, '# Guide\nUpdated English.\n')
        candidate = self.commit('English update')
        self.put(PAGE, '# Руководство\nНезавершённый перевод.\n')
        self.put('translation/source.json', json.dumps({'commit': self.base}))
        status = self.git('status', '--porcelain')
        report, before, after = self.prepare(candidate)
        out = self.repo / 'packet'
        upstream.write_packet(out, report, before, after, repo=self.repo)
        self.assertEqual((out / 'english-before' / PAGE).read_bytes(), b'# Guide\nOriginal prose.\n')
        self.assertEqual((out / 'english-after' / PAGE).read_bytes(), b'# Guide\nUpdated English.\n')
        self.assertEqual((out / 'russian-current' / PAGE).read_bytes(), (self.repo / PAGE).read_bytes())
        self.assertEqual(json.loads((self.repo / 'translation/source.json').read_text())['commit'], self.base)
        self.assertEqual(self.git('rev-parse', 'HEAD'), candidate)
        # Packet is the sole additional untracked path; existing dirty files remain unchanged.
        self.assertEqual(self.git('status', '--porcelain', '--', PAGE, 'translation'), status)
        self.assertIn(b'Updated English', (out / 'english.patch').read_bytes())
        with self.assertRaises(FileExistsError):
            upstream.write_packet(out, report, before, after, repo=self.repo)

    def test_unchanged_run_produces_empty_review_packet(self):
        report, before, after = self.prepare(self.base)
        self.assertEqual(report['version_gate'], 'eligible_for_review')
        self.assertEqual(report['new_commit_count'], 0)
        self.assertEqual(report['changes'], [])
        self.assertEqual(report['affected_pages'], [])
        out = self.repo / 'unchanged'
        upstream.write_packet(out, report, before, after, repo=self.repo)
        self.assertEqual((out / 'english.patch').read_bytes(), b'')
        self.assertFalse((out / 'russian-current').exists())
        self.assertEqual(json.loads((out / 'report.json').read_text())['translation_file_count'], 0)


class ReleaseCase(unittest.TestCase):
    def test_release_filter_uses_numeric_stable_versions_and_future_prereleases(self):
        rows = [{'tag_name': tag, 'prerelease': pre} for tag, pre in
                [('v1.7.9', False), ('1.7.10', False), ('v1.8.0', False),
                 ('v1.7.10-rc.1', True), ('nightly', False), ('v1.7.8', False)]]
        self.assertEqual([r['tag_name'] for r in upstream.newer_releases(rows, 'v1.7.9')],
                         ['1.7.10', 'v1.8.0', 'v1.7.10-rc.1'])
        regression_rows = [{'tag_name': tag, 'prerelease': pre} for tag, pre in
                           [('v1.6.0-rc.1', True), ('v1.7.0-rc.1', True),
                            ('v1.7.0', False), ('v1.7.1-rc.1', True),
                            ('v1.8.0-alpha.1', True), ('v1.7.1', False),
                            ('v1.7.10', False), ('v1.7.2', False)]]
        self.assertEqual([r['tag_name'] for r in upstream.newer_releases(regression_rows, 'v1.7.0')],
                         ['v1.7.1-rc.1', 'v1.8.0-alpha.1', 'v1.7.1', 'v1.7.10', 'v1.7.2'])
        with self.assertRaises(ValueError):
            upstream.newer_releases(rows, '1.7.x')
        with patch.object(upstream, 'github', return_value=[dict(rows[0], draft=True),
                                                           dict(rows[1], draft=False)]):
            self.assertEqual([r['tag_name'] for r in upstream.releases('offline/repo')], ['1.7.10'])


if __name__ == '__main__':
    unittest.main()

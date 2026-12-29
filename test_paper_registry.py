from copy import deepcopy
import json
from pathlib import Path
import unittest
from validate_paper_registry import validate

DATA = json.loads(Path(__file__).with_name('paper_registry.json').read_text(encoding='utf-8'))

class RegistryTests(unittest.TestCase):
    def test_valid(self):
        errs, concepts, owners = validate(DATA)
        self.assertFalse(errs)
        self.assertEqual(len(concepts), len(DATA['papers']))
        self.assertEqual(len(owners), sum(len(p['repositories']) for p in DATA['papers']))

    def test_duplicate_concept_or_owner(self):
        d = deepcopy(DATA)
        d['papers'].append(deepcopy(d['papers'][0]))
        errs, *_ = validate(d)
        self.assertTrue(any('duplicate concept DOI' in e for e in errs))
        self.assertTrue(any('duplicate repository mapping across families' in e for e in errs))
        self.assertTrue(any('duplicate version DOI' in e for e in errs))

    def test_concept_version_and_pin_errors(self):
        d = deepcopy(DATA)
        p = d['papers'][0]
        p['version_doi'] = p['concept_doi']
        p['source_pins'] = ['https://github.com/gpartin/LeanDiracDerivation/tree/main']
        p['source_pin_status'] = 'missing'
        errs, *_ = validate(d)
        self.assertTrue(any('concept/version DOI collision' in e for e in errs))
        self.assertTrue(any('non-immutable source pin' in e for e in errs))
        self.assertTrue(any('inconsistent explicit source-pin status' in e for e in errs))

    def test_unsubmitted_owner_release_cannot_claim_a_submission(self):
        d = deepcopy(DATA)
        p = next(p for p in d['papers'] if p['review_status'] == 'owner_verified_not_submitted')
        self.assertEqual(p['leanpool_references'], [])
        self.assertEqual(p['source_pin_status'], 'verified')
        p['leanpool_references'] = ['https://github.com/LeanPool/lean-pool/pull/1']
        errs, *_ = validate(d)
        self.assertTrue(any('unsubmitted owner release must not identify' in e for e in errs))
        p['leanpool_references'] = []
        p['source_pins'] = []
        p['source_pin_status'] = 'missing'
        errs, *_ = validate(d)
        self.assertTrue(any('unsubmitted owner release requires' in e for e in errs))

    def test_history_keeps_old_edition(self):
        d = deepcopy(DATA)
        p = d['papers'][0]
        old = {k: deepcopy(v) for k, v in p.items() if k not in ('concept_doi', 'repositories', 'prior_versions', 'review_status', 'review_note')}
        p['prior_versions'].append(old)
        p['version_doi'] = '10.5281/zenodo.999999999999'
        errs, *_ = validate(d)
        self.assertFalse(errs)

if __name__ == '__main__':
    unittest.main()

"""External discovery tests: tiny local Git fixtures, no network or Lean."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from research import external as ext


def command(repo,*args):
    return subprocess.check_output(['git','-C',str(repo),*args],stderr=subprocess.PIPE).decode().strip()


def commit(repo):
    command(repo,'add','--all');command(repo,'-c','user.name=Test','-c','user.email=test@example.invalid','-c','commit.gpgsign=false','commit','-qm','fixture')
    return command(repo,'rev-parse','HEAD')


def fixture(root,github,files):
    root.mkdir(parents=True);command(root,'init','-q');command(root,'remote','add','origin','https://github.com/'+github)
    (root/'LICENSE').write_text('Apache License\nVersion 2.0\n',encoding='utf8')
    for path,text in files.items():
        f=root/path;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(text,encoding='utf8')
    return commit(root)


class ExternalTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        self.pool=self.root/'pool';self.math=self.pool/'.lake/packages/mathlib';self.tau=self.pool/'.lake/packages/TauCeti'
        self.pool.mkdir();command(self.pool,'init','-q');command(self.pool,'remote','add','origin',ext.POOL_URL)
        (self.pool/'LICENSE').write_text('Apache License\nVersion 2.0\n',encoding='utf8');(self.pool/'.gitignore').write_text('.lake/\n',encoding='utf8')
        self.mp=fixture(self.math,'leanprover-community/mathlib4',{'Mathlib/LinearAlgebra/Resolvent.lean':'namespace Spectrum\ntheorem resolvent_identity : True := by trivial\nend Spectrum\n'})
        self.tp=fixture(self.tau,'TauCetiProject/TauCeti',{'TauCeti/Analysis/PDE/Helmholtz/Kernel.lean':'namespace TauCeti\n/-- Outgoing spherical kernel. -/\ntheorem helmholtzKernel_of_finrank_eq_three (hV : finrank ℝ V = 3) {k : ℝ} (hk : 0 < k) {x : V} (hx : x ≠ 0) : helmholtzKernel V k x = cexp (I * k * ‖x‖) / (4 * π * ‖x‖) := by trivial\nend TauCeti\n'})
        self.manifest={'packagesDir':'.lake/packages','packages':[{'name':'mathlib','rev':self.mp,'url':'https://github.com/leanprover-community/mathlib4','type':'git'},{'name':'TauCeti','rev':self.tp,'url':'https://github.com/TauCetiProject/TauCeti','type':'git'}]}
        (self.pool/'lake-manifest.json').write_text(json.dumps(self.manifest),encoding='utf8')
        p=self.pool/'LeanPool/projects';p.mkdir(parents=True)
        (p/'test.yaml').write_text('slug: test\nentry_module: LeanPool.Test\nstatus: verified\nlicense: Apache-2.0\nauthors:\n- An Author\nsource:\n  github_repo: external/test\n  commit: '+'a'*40+'\n',encoding='utf8')
        (self.pool/'LeanPool/Test.lean').write_text('/-\nAuthors: An Author\n-/\nnamespace Test\ntheorem discrete_hudson (hd : Odd d) : wigner ψ ≥ 0 ↔ IsStabilizerState ψ := by trivial\nend Test\n',encoding='utf8')
        (self.pool/'LeanPool/Hidden.lean').write_text('theorem ward_identity : True := by trivial\n',encoding='utf8')
        self.pp=commit(self.pool)

    def tearDown(self):self.tmp.cleanup()

    def test_exact_sources_and_card_alias(self):
        ss,errors,_=ext.resolve_sources(self.pool,self.mp,resolve_live=lambda:self.pp);self.assertFalse(errors);self.assertEqual(len(ss),3)
        rep=ext.search_sources(ss,'odd discrete hudson wigner stabilizer iff',self.root/'cache.sqlite3',explicit={'LeanPool':['LeanPool/Test.lean']})
        sources={x['source']:x for x in rep['sources']};self.assertEqual(sources['LeanPool']['searched_paths'],1)
        hit=next(x for x in rep['hits'] if x['name']=='Test.discrete_hudson');self.assertEqual(hit['revision'],self.pp);self.assertEqual(hit['card']['authors'],['An Author']);self.assertEqual(hit['card']['source']['github_repo'],'external/test');self.assertIn('type and axioms not elaborated',hit['evidence']);self.assertNotIn('ward_identity',[x['name'] for x in rep['hits']])
        again=ext.search_sources(ss,'odd discrete hudson wigner stabilizer iff',self.root/'cache.sqlite3',explicit={'LeanPool':['LeanPool/Test.lean']});self.assertGreater(next(x for x in again['sources'] if x['source']=='LeanPool')['cache_hits'],0)

    def test_pin_mismatch_fails_closed(self):
        (self.math/'second').write_text('new revision',encoding='utf8');commit(self.math)
        ss,errors,_=ext.resolve_sources(self.pool,self.mp,resolve_live=lambda:self.pp);self.assertNotIn('Mathlib',[x.name for x in ss]);self.assertEqual(errors[0]['status'],'not searched');self.assertIn('pin',errors[0]['reason'])
        ss,errors,_=ext.resolve_sources(self.pool,'0'*40,resolve_live=lambda:self.pp);self.assertNotIn('Mathlib',[x.name for x in ss]);self.assertIn('Workspace lock',errors[0]['reason'])
        with self.assertRaises(subprocess.CalledProcessError):ext.resolve_sources(self.pool,self.mp,resolve_live=lambda:'0'*40)

    def test_missing_blob_and_negative_candidate(self):
        src=ext.Source('LeanPool',self.pool,self.pp,'LeanPool/lean-pool','LeanPool/')
        raw,miss=ext.batch(src,{'missing':'0'*40},1000);self.assertFalse(raw);self.assertEqual(miss,[('missing','object unavailable')])
        row={'name':'spectrum.resolvent_sub_resolvent_eq','signature':'theorem resolvent_sub_resolvent_eq : resolvent x - resolvent y = z','context':'','summary':'resolvent identity','path':'Mathlib/Resolvent.lean','kind':'theorem'}
        hit=ext.rank([row],'Ward identity current vertex propagator resolvent gauge phase',3)[0];self.assertEqual(hit['classification'],'related only');self.assertTrue(hit['scope_flags'])
        row={'name':'newtonianKernel_convolution','signature':'theorem newtonianKernel_convolution (h : HasCompactSupport f) : newtonianKernel x = f x','context':'','summary':'radial density potential','path':'TauCeti/Potential.lean','kind':'theorem'}
        self.assertEqual(ext.rank([row],'noncompact radial density Newtonian convolution',2)[0]['classification'],'incompatible')

    def test_inline_authorship_metadata(self):
        for author in ('[Mark Gladden]', '["David Loeffler"]'):
            m=ext.read_card_meta('slug: sample\nentry_module: LeanPool.Sample\nstatus: verified\nlicense: Apache-2.0\nauthors: '+author+'\n')
            self.assertEqual(len(m['authors']),1)
        self.assertIsNone(ext.read_card_meta('slug: sample\nentry_module: LeanPool.Sample\nstatus: verified\nlicense: Apache-2.0\nauthors: [[bad]]\n'))

    def test_owner_manifest_pin_conflict(self):
        own=self.root/'owner';op=fixture(own,'owner/test',{'lake-manifest.json':json.dumps({'packages':[{'name':'TauCeti','rev':'d'*40,'type':'git'}]})})
        ss,errors,_=ext.resolve_sources(self.pool,self.mp,own,op,resolve_live=lambda:self.pp);self.assertNotIn('TauCeti',[x.name for x in ss]);self.assertTrue(any('Owner package pin differs' in e['reason'] for e in errors))
        (own/'lake-manifest.json').write_text('changed',encoding='utf8')
        with self.assertRaisesRegex(ValueError,'local changes'):ext.resolve_sources(self.pool,self.mp,own,op,resolve_live=lambda:self.pp)


if __name__=='__main__':unittest.main()

"""Read-only external proof discovery; source evidence, never proof equivalence.

Only existing immutable Git objects are read. No fetch, checkout, Lake, Lean,
provider execution, or new dependencies. Report bounded coverage explicitly.
"""
from dataclasses import dataclass
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
from urllib.parse import quote

from research.parse import parse

POOL_URL = 'https://github.com/LeanPool/lean-pool'
LIBRARIES = {'mathlib': ('Mathlib', 'leanprover-community/mathlib4'),
             'TauCeti': ('TauCeti', 'TauCetiProject/TauCeti')}
OID = re.compile(r'^[0-9a-f]{40}$')
FILE_CAP = 24
BYTE_CAP = 2 * 1024 * 1024
MAX_FILE = 256 * 1024
META_CAP = 8 * 1024 * 1024
CACHE_CAP = 128 * 1024 * 1024
PARSER_VERSION = hashlib.sha256(Path(__file__).with_name('parse.py').read_bytes()).hexdigest()
# Alternative vocabulary, not automatic mathematical equivalences.
CONCEPTS = [
    ('outgoing spherical wave retarded point source detector wave kernel green', 'helmholtz kernel fundamental solution radial wave'),
    ('coulomb newtonian radial density spherical convolution poisson tail shell', 'newtonian radial potential ball shell fundamental solution'),
    ('wigner quasiprobability negative stabilizer hudson odd', 'discrete hudson wigner stabilizer character'),
    ('teleport correction qubit branch circuit bell', 'teleportation bell pair gate correction state vector'),
    ('born probability measurement orthonormal basis pure state projection', 'measurement projective probability state orthonormal basis projection'),
    ('ward identity current vertex propagator resolvent gauge phase', 'ward noether gauge phase current resolvent'),
    ('uncertainty heisenberg momentum position commutator covariance', 'formal adjoint uncertainty inner product commutator'),
    ('spin pauli hilbert projector hermitian matrix', 'pauli projection hermitian matrix linear algebra'),
    ('gravity force potential shell ball inverse square', 'newtonian shell ball potential fundamental solution'),
    ('talbot revival gauss quadratic finite phase', 'gauss sum finite quadratic module weyl sums'),
    ('tunneling transmission barrier strip transfer', 'chebyshev jacobi recurrence transfer'),
    ('recurrence finite packet quasiperiodic compact', 'recurrence compact group powers phase'),
    ('quantum speed time bound fubini study variance', 'fubini study inner product hermitian projectivization'),
    ('diffusion stochastic feynman kac killed kernel poisson', 'uniformization poisson measure markov kernel'),
]
STOP = set('a an the of to in from and by at if or for with is be as that this it we our can does how'.split())


@dataclass(frozen=True)
class Source:
    name: str
    repo: Path
    revision: str
    github: str
    prefix: str
    require_head: bool = False


def git(repo, *args, data=None, seconds=20):
    # Protocol denial prevents even a partial-clone missing-blob lazy fetch.
    env = dict(os.environ, GIT_OPTIONAL_LOCKS='0', GIT_NO_LAZY_FETCH='1', GIT_TERMINAL_PROMPT='0')
    return subprocess.check_output(['git', '--no-optional-locks', '-c', 'protocol.allow=never',
                                    '-C', str(repo), *args], input=data, env=env,
                                   timeout=seconds, stderr=subprocess.PIPE)


def live_pool_revision():
    # Read a ref only, no source fetch. Canonical URL, not untrusted config.
    env = dict(os.environ, GIT_TERMINAL_PROMPT='0', GIT_OPTIONAL_LOCKS='0')
    raw = subprocess.check_output(['git', '-c', 'protocol.allow=never', '-c', 'protocol.https.allow=always',
                                   'ls-remote', '--exit-code', POOL_URL, 'refs/heads/main'],
                                  env=env, timeout=8, stderr=subprocess.PIPE).decode().split()
    if len(raw) != 2 or raw[1] != 'refs/heads/main' or not OID.fullmatch(raw[0]):
        raise ValueError('Cannot verify exact official main revision')
    return raw[0]


def validate(source):
    if not OID.fullmatch(source.revision):
        raise ValueError('Nonimmutable revision')
    got = git(source.repo, 'rev-parse', '--verify', source.revision + '^{commit}').decode().strip()
    if got != source.revision:
        raise ValueError('Exact source object unavailable')
    remotes = git(source.repo, 'remote', '-v').decode().lower()
    expected = source.github.lower()
    if not any(re.search(r'(?:github\.com/|github\.com:)' + re.escape(expected) + r'(?:\.git)?(?=\s|$)', line)
               for line in remotes.splitlines()):
        raise ValueError('Source repository remote identity differs')
    if source.require_head and git(source.repo, 'rev-parse', 'HEAD').decode().strip() != source.revision:
        raise ValueError('Existing package checkout differs from exact required pin')


def tree(source):
    validate(source)
    rows = {}
    for item in git(source.repo, 'ls-tree', '-rz', source.revision).decode('utf8').split('\0'):
        if not item:
            continue
        head, path = item.split('\t', 1)
        mode, kind, oid = head.split()
        if kind == 'blob' and mode.startswith('100') and OID.fullmatch(oid):
            rows[path] = oid
    return rows


def batch(source, wanted, cap, max_file=MAX_FILE):
    """Bound bytes before reading, verify every exact Git SHA; report misses."""
    if not wanted:
        return {}, []
    keys = list(wanted)
    request = '\n'.join(wanted[k] for k in keys).encode() + b'\n'
    info = git(source.repo, 'cat-file', '--batch-check', data=request).decode().splitlines()
    if len(info) != len(keys):
        raise ValueError('Unexpected Git batch-check response')
    ready, skipped, used = [], [], 0
    for k, line in zip(keys, info):
        cols = line.split()
        if len(cols) != 3 or cols[0] != wanted[k] or cols[1] != 'blob':
            skipped.append((k, 'object unavailable')); continue
        size = int(cols[2])
        if size > max_file or used + size > cap:
            skipped.append((k, 'byte budget')); continue
        ready.append((k, size)); used += size
    raw = git(source.repo, 'cat-file', '--batch', data=''.join(wanted[k]+'\n' for k, _ in ready).encode()) if ready else b''
    out, pos = {}, 0
    for k, size in ready:
        end = raw.index(b'\n', pos); oid, kind, n = raw[pos:end].split(); pos = end + 1
        b = raw[pos:pos + size]; pos += size + 1
        if oid.decode() != wanted[k] or kind != b'blob' or int(n) != size or len(b) != size:
            raise ValueError('Git blob response differs from tree')
        if hashlib.sha1(f'blob {size}\0'.encode() + b).hexdigest() != wanted[k]:
            raise ValueError('Git blob hash mismatch')
        out[k] = b
    return out, skipped


def source_manifest(source, paths):
    raw, miss = batch(source, {'lake-manifest.json': paths['lake-manifest.json']}, MAX_FILE)
    if miss or not raw:
        raise ValueError('Exact source manifest unavailable')
    return json.loads(raw['lake-manifest.json'].decode('utf8'))


def resolve_sources(pool, workspace_mathlib, owner_repo=None, owner_revision=None, resolve_live=live_pool_revision):
    # Exact remote head must exist locally. Do not silently fall back to old main.
    poolrev = resolve_live()
    accepted = Source('LeanPool', Path(pool), poolrev, 'LeanPool/lean-pool', 'LeanPool/')
    pool_tree = tree(accepted)
    manifest = source_manifest(accepted, pool_tree)
    indexed = {p['name']: p for p in manifest['packages'] if p.get('type') == 'git'}
    owner_pins = {}
    owner_pin_note = 'No owner-specific package manifest (new project).'
    if owner_repo and owner_revision:
        # Owner source head selected by the already existing before guard.
        if not OID.fullmatch(owner_revision) or git(owner_repo, 'rev-parse', 'HEAD').decode().strip() != owner_revision:
            raise ValueError('Owner revision changed since before guard')
        # Do not silently search an earlier package pin if current manifest is edited.
        if git(owner_repo, 'diff', 'HEAD', '--', 'lake-manifest.json', 'lean-toolchain'):
            raise ValueError('Owner package manifest or Lean version has local changes')
        try:
            m = json.loads(git(owner_repo, 'show', owner_revision+':lake-manifest.json').decode('utf8'))
            owner_pins = {p['name'].casefold(): p['rev'] for p in m['packages'] if p.get('type') == 'git'}
            owner_pin_note = 'Compared immutable owner manifest pins when declared.'
        except subprocess.CalledProcessError:
            owner_pin_note = 'Owner has no committed manifest; library pins are comparison targets from exact Pool manifest, not existing owner imports.'
    sources, failures = [accepted], []
    package_dir = (Path(pool) / manifest.get('packagesDir','.lake/packages')).resolve()
    for name,(label,github) in LIBRARIES.items():
        try:
            item = indexed[name]; pin = item['rev']; url = item['url'].lower().rstrip('/').removesuffix('.git')
            if url != 'https://github.com/' + github.lower() or not OID.fullmatch(pin):
                raise ValueError('Unexpected manifest package URL or pin')
            if name == 'mathlib' and pin != workspace_mathlib:
                raise ValueError('Official Mathlib pin differs from Workspace lock')
            if name.casefold() in owner_pins and owner_pins[name.casefold()] != pin:
                raise ValueError('Owner package pin differs from exact accepted Pool target pin')
            src = Source(label, package_dir / name, pin, github, label+'/', True)
            validate(src); sources.append(src)
        except (KeyError, ValueError, OSError, subprocess.SubprocessError) as e:
            failures.append({'source':label, 'status':'not searched', 'reason':str(e)[:240]})
    return sources, failures, owner_pin_note


def norm(s):
    s = re.sub(r'([a-z0-9])([A-Z])', r'\1 \2', s)
    for a,b in [('ℝ',' real '),('ℂ',' complex '),('∫',' integral '),('↔',' iff '),('≠',' ne '),('≤',' le '),('‖',' norm '),('π',' pi ')]:
        s=s.replace(a,b)
    return ' '.join(re.findall(r'\w+',s.lower().replace('_',' ')))


def terms(query):
    original=set(norm(query).split())-STOP; expanded=set(original)
    for words,alternate in CONCEPTS:
        if len(original.intersection(words.split()))>=2 or original.intersection(words.split()).intersection({'helmholtz','coulomb','newtonian','hudson','teleport','born','ward','heisenberg','pauli','talbot','tunneling','feynman','uncertainty','recurrence'}):expanded.update(alternate.split())
    return original, expanded


def read_card_meta(text):
    """Conservative subset of current stable project YAML metadata, no new dependency.
    Reject unsupported or missing fields rather than infer identities or status.
    """
    scalar={}; authors=[]; source={}; block=''
    for line in text.splitlines():
        if not line.strip() or line.startswith('#'):continue
        m=re.fullmatch(r'([\w-]+):\s*(.*)',line)
        if m:
            block=m[1]; val=m[2].strip().strip('"\'');
            if block in ('slug','entry_module','status','license'): scalar[block]=val
            if block=='authors' and val.startswith('[') and val.endswith(']'):
                # Current accepted metadata also uses simple flow-style author lists.
                # Reject malformed/multiline/nested YAML, not a general YAML parser.
                try:
                    if any(ch in val[1:-1] for ch in '[]{}'):return None
                    authors.extend(x.strip().strip('\"\'') for x in next(csv.reader([val[1:-1]],skipinitialspace=True,strict=True)) if x.strip())
                except (csv.Error,StopIteration):return None
            continue
        if block=='authors' and re.match(r'^\s*-\s+',line):authors.append(re.sub(r'^\s*-\s+','',line).strip().strip('"\''))
        if block=='source':
            m=re.fullmatch(r'  (github_repo|commit|url):\s*(.+)',line)
            if m:source[m[1]]=m[2].strip().strip('"\'')
    if not all(scalar.get(k) for k in ('slug','entry_module','status')) or not authors:return None
    if not re.fullmatch(r'[A-Za-z0-9_.]+',scalar['entry_module']):return None
    return dict(scalar,authors=authors,source=source)


def cards_for(source, paths):
    wanted={p:b for p,b in paths.items() if p.startswith('LeanPool/projects/') and p.endswith('.yaml')}
    raw, skipped=batch(source,wanted,META_CAP)
    cards=[]
    for p,b in raw.items():
        try: m=read_card_meta(b.decode('utf8'))
        except UnicodeError:m=None
        if not m or m['status']!='verified' or not m.get('license'):
            skipped.append((p,'unverified or unsupported metadata'));continue
        m.update(metadata_blob=wanted[p],metadata_url=f'https://github.com/{source.github}/blob/{source.revision}/{quote(p)}')
        cards.append(m)
    return cards, skipped, len(wanted)


def card_index(cards):
    index={}
    for m in sorted(cards,key=lambda x:x['slug']):
        key=m['entry_module']
        if key not in index:index[key]=dict(m,entry_aliases=[])
        else:index[key]['entry_aliases'].append(m)
    return index


def matching_card(path,cards):
    index=cards if isinstance(cards,dict) else card_index(cards)
    module=path.removesuffix('.lean').replace('/','.')
    while module:
        if module in index:return index[module]
        module=module.rpartition('.')[0]
    return None


def module_hints(query):
    # Stronger path cues from independent mathematical terminology, so broad
    # words such as radius/phase do not crowd out the precise source module.
    q=set(norm(query).split())
    if ('spherical' in q and ('outgoing' in q or 'retarded' in q)) or 'helmholtz' in q:
        return ['helmholtz kernel','helmholtz','fundamental solution']
    if 'radial' in q and q.intersection({'density','coulomb','newtonian','poisson'}):
        return ['radial potential','fundamental solution euclidean','newtonian','shell potential']
    if 'wigner' in q and 'stabilizer' in q:return ['discrete hudson','hudson','wigner']
    if 'teleport' in q or 'teleportation' in q or ('correction' in q and 'qubit' in q):return ['teleportation','bell pair','quantum alg']
    if 'born' in q or ('measurement' in q and 'probability' in q):return ['projective measurement','postulates measurement','projectivization','measurement']
    if 'ward' in q:return ['ward','noether','resolvent']
    return []


def pick_paths(source, paths, query, cards=(), explicit=(), limit=FILE_CAP):
    original,expanded=terms(query); hints=module_hints(query); eligible=[]; card_map=card_index(cards)
    for path in paths:
        if not path.startswith(source.prefix) or not path.endswith('.lean') or path.rsplit('/',1)[-1] in ('Challenge.lean','Submission.lean','Imports.lean'):
            continue
        if source.name=='LeanPool' and not matching_card(path,card_map):continue
        eligible.append(path)
    scored=[]
    for path in eligible:
        path_text=norm(path);w=set(path_text.split());hit=4*len(w&original)+len(w&expanded)+sum(15+5*len(h.split()) for h in hints if h in path_text)
        if path in explicit:hit+=1000
        if hit:scored.append((hit,path))
    scored.sort(key=lambda x:(-x[0],x[1]));return [p for _,p in scored[:limit]],len(eligible),len(scored)


def open_cache(path):
    if path is None:return None
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    db=sqlite3.connect(path,timeout=2);size=db.execute('PRAGMA page_size').fetchone()[0]
    db.execute(f'PRAGMA max_page_count={CACHE_CAP//size}')
    db.execute('CREATE TABLE IF NOT EXISTS declarations(parser TEXT, blob TEXT, payload TEXT, PRIMARY KEY(parser,blob))')
    return db


def parsed(raw,blob,db):
    # Blob + parser identity gives safe reuse across exact revisions; source metadata is reattached each time.
    if db:
        try:
            hit=db.execute('SELECT payload FROM declarations WHERE parser=? AND blob=?',(PARSER_VERSION,blob)).fetchone()
            if hit:return json.loads(hit[0]),True
        except (sqlite3.Error,ValueError):pass
    imports,rr=parse(raw.decode('utf8')); rows=[{k:r[k] for k in ('name','kind','line','signature','context','summary')}
           for r in rr if not r['private'] and not r['placeholder'] and r['kind'] in ('theorem','lemma','def','abbrev')]
    obj={'imports':imports,'rows':rows}
    if db:
        try:
            db.execute('INSERT OR REPLACE INTO declarations VALUES(?,?,?)',(PARSER_VERSION,blob,json.dumps(obj,ensure_ascii=False)));db.commit()
        except sqlite3.Error:db.rollback() # Full/busy cache never makes search use stale rows.
    return obj,False


def conclusion(sig):
    stack=[]
    for i,c in enumerate(sig):
        if c in '([{⟨':stack.append(c)
        elif c in ')]}⟩' and stack:stack.pop()
        elif c==':' and not stack:return sig[i+1:].strip()
    return ''


def structural_facets(query):
    # A query-specific mathematical requirement, not a declaration-name whitelist.
    q=norm(query); ts=set(q.split())
    if ('spherical' in ts and ('outgoing' in ts or 'retarded' in ts)) or 'helmholtz' in ts:
        return [['helmholtz','outgoing'],['finrank real v 3','three dimensional','finrank eq three'],['cexp','complex exp'],['norm','radius']], 'equality'
    if 'radial' in ts and ts.intersection({'density','coulomb','newtonian','poisson'}):
        return [['newtonian kernel','newtonian','coulomb'],['radial','g norm y'],['integrable'],['max norm x norm y','max radius','sphere']], 'equality'
    if 'wigner' in ts and 'stabilizer' in ts:
        return [['wigner'],['odd'],['stabilizer state','stabilizer'],['iff']], 'iff'
    if 'teleport' in ts or 'teleportation' in ts or ('correction' in ts and 'qubit' in ts):
        return [['teleportation','teleport'],['correction'],['branch gate','branch'],['apply vec','teleport input']], 'equality'
    if 'born' in ts or ('measurement' in ts and 'probability' in ts and 'basis' in ts):
        return [['born prob','bornprob'],['orthonormal basis'],['pure state'],['norm','inner']], 'equality'
    if 'ward' in ts:return [['ward identity','ward'],['current vertex','vertex'],['propagator','resolvent'],['gauge','phase']], 'equality'
    if 'dispersion' in ts and 'nonlinear' in ts:return [['phase symbol','phase'],['dispersion'],['nonlinear'],['native']], 'equality'
    return [],None


def has_terms(variants,s):
    return any(re.search(r'(?<!\w)'+re.escape(norm(t))+r'(?!\w)',s) for t in variants)


def rank(rows,query,top):
    original,expanded=terms(query);out=[];q=norm(query);facets,required_shape=structural_facets(query)
    for r in rows:
        name=set(norm(r['name']).split());statement=set(norm(r['signature']+' '+r['context']).split());doc=set(norm(r['summary']).split());path=set(norm(r['path']).split());
        score=5*len(original&name)+4*len(original&statement)+2*len(expanded&statement)+len(expanded&doc)+len(expanded&path)
        if not score:continue
        scope=norm(r['signature']+' '+r['context'])
        incompatible=('noncompact' in original or 'non compact' in q or 'not compact' in q) and ('compact support' in scope or 'has compact support' in scope)
        shape=conclusion(r['signature']);flags=[]
        lexical=norm(r['signature']+' '+r['context']+' '+r['name']+' '+r['summary']);signature=norm(r['signature']+' '+r['name']);matched=sum(has_terms(a,lexical) for a in facets);strong=sum(has_terms(a,signature) for a in facets);score+=7*matched+3*strong
        if facets and matched<len(facets):flags.append(f'related only: {matched}/{len(facets)} source statement facets')
        if required_shape=='equality' and not re.search(r'(?<![<>!])=(?![=>])',shape):flags.append('related form; not an equality conclusion');score-=12
        if required_shape=='iff' and '↔' not in shape:flags.append('related form; not an iff conclusion');score-=12
        if incompatible:flags.append('incompatible compact-support assumption');score-=100
        if 'radial' in original and 'integrable' in original and 'integrable fun y euclidean space real fin n g norm y' in signature:score+=8
        if 'iff' in original and '↔' not in shape:flags.append('related form; not an iff conclusion');score-=8
        if 'equality' in original and '=' not in shape:flags.append('related form; not an equality conclusion');score-=8
        if 'ward' in original and not ({'ward','vertex'}&statement):flags.append('related only; no Ward/vertex statement');score-=30
        if not (original&statement) and (not facets or matched<len(facets)):flags.append('alternate-term/path match only')
        out.append((score,r,flags))
    out.sort(key=lambda x:(x[0],x[1]['kind'] in ('theorem','lemma'),x[1]['name']),reverse=True)
    return [dict(r,relevance_score=s,scope_flags=flags,classification='incompatible' if any(f.startswith('incompatible') for f in flags) else ('related only' if flags else 'source candidate; compare full native hypotheses and compile')) for s,r,flags in out[:top]]


def search_sources(sources,query,cache=None,limit=8,explicit=None):
    if not query.strip() or limit<1:raise ValueError('A goal and positive limit are required')
    db=open_cache(cache);report={'query':query,'sources':[],'hits':[],'status':'source-only bounded search; not compiled evidence'}
    rows=[];seen=set()
    try:
        for source in sources:
            state={'source':source.name,'repo':source.github,'revision':source.revision,'status':'not searched'}
            try:
                paths=tree(source);license_raw,miss=batch(source,{'LICENSE':paths['LICENSE']},MAX_FILE)
                if miss or b'Apache License' not in license_raw['LICENSE']:raise ValueError('Unsupported or unavailable source license')
                cards,meta_missing,meta_total=cards_for(source,paths) if source.name=='LeanPool' else ([],[],0)
                selected,total,nrank=pick_paths(source,paths,query,cards,(explicit or {}).get(source.name,()));card_map=card_index(cards)
                raw,miss=batch(source,{x:paths[x] for x in selected},BYTE_CAP);errors=list(miss);hits=0;cache_hits=0
                for p,b in raw.items():
                    try: obj,cached=parsed(b,paths[p],db)
                    except (ValueError,UnicodeError) as e:errors.append((p,'source parse failed'));continue
                    cache_hits+=int(cached);hits+=1;text=b.decode('utf8');a=re.search(r'(?m)^Authors:\s*(.+)$',text);copy=re.search(r'(?m)^Copyright[^\n]*',text);card=matching_card(p,card_map)
                    for rr in obj['rows']:
                        key=(source.github,source.revision,paths[p],rr['name'],rr['line'])
                        if key in seen:continue
                        seen.add(key);item=dict(rr,source=source.name,repo=source.github,revision=source.revision,blob=paths[p],module=p.removesuffix('.lean').replace('/','.'),path=p,imports=obj['imports'],source_url=f'https://github.com/{source.github}/blob/{source.revision}/{quote(p)}#L{rr["line"]}',license='Apache-2.0',license_blob=paths['LICENSE'],authors=a[1] if a else None,copyright=copy[0] if copy else None,card=card,evidence='source signature/context only; type and axioms not elaborated')
                        rows.append(item)
                state.update(status='bounded partial coverage' if hits<total or errors or meta_missing else 'complete source coverage',eligible_paths=total,ranked_paths=nrank,selected_paths=len(selected),searched_paths=hits,source_path_errors=errors,metadata_total=meta_total,metadata_errors=meta_missing,cache_hits=cache_hits,source_bytes=sum(map(len,raw.values())))
            except (KeyError,ValueError,OSError,subprocess.SubprocessError) as e:state['reason']=str(e)[:240]
            report['sources'].append(state)
        # Per-lane return avoids a broad Mathlib topic hiding every other provider.
        report['hits']=[r for source in sources for r in rank([x for x in rows if x['source']==source.name],query,limit)]
    finally:
        if db:db.close()
    return report


def before_section(target,target_sha,query,top,base,local,projects,lock,resolve_live=live_pool_revision):
    """Optional source-only report. Existing fresh-before guard remains unchanged.
    A source failure is explicitly unsearched, never a claim no theorem exists.
    """
    lines=['## Independent external source discovery (bounded, source-only)',
           'Mathlib, TauCeti and accepted official LeanPool are independent comparison candidates, not automatic imports.']
    try:
        from leanpool_checkout import configured_pool
        pool=configured_pool();owner=(base.parent/projects[target]['path']).resolve() if target in projects else None
        sources,failures,note=resolve_sources(pool,lock['mathlib'],owner,target_sha if owner else None,resolve_live)
        result=search_sources(sources,query,local/'external'/'statements.sqlite3',min(top,6));result['sources']+=failures;result['pin_note']=note
        lines.append(note)
    except (KeyError,ValueError,OSError,subprocess.SubprocessError,sqlite3.Error) as e:
        result={'query':query,'sources':[{'source':n,'status':'not searched','reason':str(e)[:240]} for n in ('Mathlib','TauCeti','LeanPool')],'hits':[]}
    for s in result['sources']:
        if s['status']=='not searched':lines.append(f"- {s['source']}: NOT SEARCHED — {s.get('reason','source unavailable')}")
        else:lines.append(f"- {s['source']} @ {s['revision']}: {s['searched_paths']}/{s['eligible_paths']} source files searched, {s['status']}. Unselected or missing files have not been checked.")
    for hit in result['hits']:
        lines += [f"- [{hit['name']}]({hit['source_url']}) | {hit['classification']} | {hit['module']}",
                  '  Exact signature: '+hit['signature'], '  Assumptions in scope: '+(hit['context'] or '(none captured by source parser)'),
                  '  Source evidence only; no compiled type/axiom/transport proof established.']
        if hit['scope_flags']:lines.append('  Review: '+', '.join(hit['scope_flags']))
    lines += ['Before new proof work, compare the independent statement with the actual native hypotheses, imports, normalization and conclusion. Reuse only after exact Lean verification.', 'A missing result in a bounded source search is not a nonexistence proof.']
    return '\n'.join(lines),result

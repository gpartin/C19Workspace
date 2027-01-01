"""Resumable retrospective queue. Preparation reads registry/tree metadata only.
Each bounded batch emits exact source statement/lexical evidence for human review.
No automated substitution, compilation, checkout, fetch or source writes.
"""
from pathlib import Path
import argparse,json,hashlib,re,subprocess
from research import external as e
from research.parse import parse,NAME


def owned(meta):
    src=meta.get('source',{});return src.get('github_repo','').lower().startswith('gpartin/') or any('partin' in a.lower() for a in meta.get('authors',[]))


def owner_tree(repo,revision):
    raw=e.git(repo,'ls-tree','-rz',revision).decode('utf8');out={}
    for item in raw.split('\0'):
        if not item:continue
        head,p=item.split('\t',1);mode,kind,blob=head.split()
        if kind=='blob' and mode.startswith('100') and p.endswith('.lean') and not any(x.startswith('.') or x in ('build','node_modules') for x in Path(p).parts):out[p]=blob
    return out


def prepare(workspace,pool,resolve_live=e.live_pool_revision):
    workspace=Path(workspace).resolve();registry=json.loads((workspace/'projects.json').read_text('utf8'));registry_sha=e.git(workspace,'rev-parse','HEAD').decode().strip();locked=e.git(workspace,'show',registry_sha+':projects.json');assert json.loads(locked)==registry,'Workspace registry has local edits; refresh before retrospective'
    sources,fail,notes=e.resolve_sources(pool,registry['mathlib'],resolve_live=resolve_live)
    accept=next(s for s in sources if s.name=='LeanPool');pt=e.tree(accept);cards,meta_errors,meta_total=e.cards_for(accept,pt)
    owner_rows=[]
    for name,p in sorted(registry['projects'].items()):
        repo=(workspace.parent/p['path']).resolve();row={'name':name,'lane':p['lane'],'registry_pin':p['commit'],'repo_path':str(repo),'status':'not inventoried','scope':'unfinished or experimental; separate from accepted result count' if p['lane']=='experimental' else 'registered owner derivation; acceptance checked separately'}
        try:
            assert workspace.parent in repo.parents and repo.name==name
            if not e.OID.fullmatch(p['commit']) or e.git(repo,'rev-parse',p['commit']+'^{commit}').decode().strip()!=p['commit']:raise ValueError('Exact owner pin unavailable')
            latest=e.git(repo,'rev-parse','HEAD').decode().strip();paths=owner_tree(repo,p['commit']);row.update(status='source paths inventoried',actual_head=latest,head_differs=latest!=p['commit'],paths=[{'path':k,'blob':b} for k,b in sorted(paths.items())],path_count=len(paths))
        except (AssertionError,ValueError,OSError,subprocess.SubprocessError) as ex:row.update(reason=str(ex)[:240],paths=[])
        owner_rows.append(row)
    # Every verified accepted card can provide independent proof; owner-related accepted cards are retrospective targets.
    card_rows=[]; cmap=e.card_index(cards); assigned={c['slug']:[] for c in cards}
    for path,blob in pt.items():
        if not path.endswith('.lean') or path.rsplit('/',1)[-1] in ('Challenge.lean','Submission.lean','Imports.lean'):continue
        c=e.matching_card(path,cmap)
        if c:
            for alias in [c,*c.get('entry_aliases',[])]:assigned[alias['slug']].append({'path':path,'blob':blob})
    for c in cards:
        paths=assigned[c['slug']];card_rows.append(dict(c,role='owner-related accepted target and provider' if owned(c) else 'accepted independent provider',path_count=len(paths),paths=paths if owned(c) else []))
    source_rows=[]
    for s in sources:
        st=e.tree(s);source_rows.append({'source':s.name,'repo_path':str(s.repo),'github':s.github,'revision':s.revision,'prefix':s.prefix,'tree_sha':e.git(s.repo,'rev-parse',s.revision+'^{tree}').decode().strip(),'path_count':sum(p.startswith(s.prefix) and p.endswith('.lean') for p in st)})
    return {'status':'metadata inventory only; exact source declaration batches NOT yet searched','workspace_registry':registry_sha,'workspace_registry_blob':hashlib.sha1(f'blob {len(locked)}\0'.encode()+locked).hexdigest(),'sources':source_rows,'unavailable_sources':fail,'owner_projects':owner_rows,'verified_pool_cards':card_rows,'pool_metadata_total':meta_total,'pool_metadata_errors':meta_errors,'coverage_note':'All owner registry entries and verified accepted cards are enumerated or explicitly unavailable. Owner-related accepted target modules have exact blobs. The rest of accepted cards form the independent provider corpus, reconstructable from exact source tree and entry module. No source equivalence or reduction has been proved.'}


def target_batch(queue,kind,name,start=0,files=8,bytes_cap=2*1024*1024):
    """Emit every local declaration in a deterministic file batch. No reduction claimed.
    Private intermediate proofs are included for retrospective, unlike provider candidates.
    """
    if start<0 or files<1 or files>32 or bytes_cap>8*1024*1024:raise ValueError('Bounded cursor/file/byte budget required')
    if kind=='owner':
        item=next(x for x in queue['owner_projects'] if x['name']==name);repo=Path(item['repo_path']);rev=item['registry_pin'];github='gpartin/'+name;src=e.Source(name,repo,rev,github,'')
    else:
        item=next(x for x in queue['verified_pool_cards'] if x['slug']==name);p=next(x for x in queue['sources'] if x['source']=='LeanPool');src=e.Source('LeanPool',Path(p['repo_path']),p['revision'],p['github'],p['prefix']);rev=src.revision;github=src.github
    e.validate(src);selected=item['paths'][start:start+files];wanted={x['path']:x['blob'] for x in selected};raw,skipped=e.batch(src,wanted,bytes_cap);out=[]
    for path,b in raw.items():
        imports,rows=parse(b.decode('utf8'))
        for r in rows:
            if r['kind'] not in ('theorem','lemma','def','abbrev') or r['placeholder']:continue
            # Existing direct references are lexical only. The body remains in the exact linked blob; do not expose huge source strings in queue.
            refs=sorted(set(re.findall(NAME,r['tokens'])));qualified=[x for x in refs if '.' in x];
            out.append({'declaration':r['name'],'kind':r['kind'],'private':r['private'],'signature':r['signature'],'context':r['context'],'summary':r['summary'],'imports':imports,'lexical_qualified_references':qualified[:256],'references_truncated':len(qualified)>256,'source_repo':github,'source_commit':rev,'source_blob':wanted[path],'path':path,'line':r['line'],'source_url':f'https://github.com/{github}/blob/{rev}/{path}#L{r["line"]}','query':r['signature']+' '+r['context']+' '+r['summary'],'status':'retrospective query candidate; existing import/reference is lexical, not evidence of compiled reuse; direct substitution must preserve statement and compile'})
    return {'kind':kind,'target':name,'revision':rev,'file_cursor':start,'next_cursor':min(start+files,len(item['paths'])),'total_paths':len(item['paths']),'selected_paths':len(selected),'read_paths':len(raw),'skipped_paths':skipped,'declarations':out}


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('command',choices=['prepare','batch']);p.add_argument('--workspace',type=Path);p.add_argument('--pool',type=Path);p.add_argument('--queue',type=Path);p.add_argument('--output',type=Path,required=True);p.add_argument('--kind',choices=['owner','card']);p.add_argument('--target');p.add_argument('--cursor',type=int,default=0);p.add_argument('--files',type=int,default=8);a=p.parse_args(argv)
    if a.command=='prepare':
        if not a.workspace or not a.pool:p.error('Supply existing workspace/pool (no new clone)')
        result=prepare(a.workspace,a.pool)
    else:
        if not a.queue or not a.target or not a.kind:p.error('Supply exact queue, kind and target')
        result=target_batch(json.loads(a.queue.read_text('utf8')),a.kind,a.target,a.cursor,a.files)
    # Output explicitly provided by coordinator; never default into shared source checkout.
    with a.output.open('x',encoding='utf8') as f:json.dump(result,f,ensure_ascii=False,indent=2)

if __name__=='__main__':main()

"""Run with python3 run.py PATH_TO_PARTH. Standard library only."""
import csv, sys, json, hashlib
from pathlib import Path
from statistics import mean
root = Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root))
from parth.kb import KnowledgeBase
from parth.retrieve import Retriever
here = Path(__file__).resolve().parent

class BM25(Retriever):
    def situations_in(self, text):
        return []  # disable keyword expansion and situation bonuses together

kb = KnowledgeBase.load(root/'kb')
models = {'bm25': BM25(kb), 'combined': Retriever(kb)}
langs = ['en','hi','hinglish']
rows = []
with (here/'prompts.tsv').open(encoding='utf8') as f:
    for row in csv.DictReader(f,delimiter='\t'):
        refs = row['refs'].split(',')
        assert refs and all(kb.verses['BG '+r].answerable for r in refs)
        for lang in langs:
            q = row[lang].strip()
            assert q
            for name, model in models.items():
                candidates,_ = model.search(q,k=5)
                ids = [c.verse.ref for c in candidates]
                assert all(c.verse.answerable for c in candidates)
                rank = next((i for i,r in enumerate(ids,1) if r in refs),None)
                rows.append(dict(topic=row['topic'],lang=lang,model=name,top5=ids,rank=rank))
assert len(rows)==72 and len({(r['topic'],r['lang'],r['model']) for r in rows})==72
summary = {}
for name in models:
    summary[name] = {}
    for lang in langs+['all']:
        group = [r for r in rows if r['model']==name and lang in ('all',r['lang'])]
        summary[name][lang] = dict(n=len(group),hit1=sum(r['rank']==1 for r in group),
            hit5=sum(bool(r['rank']) for r in group),empty=sum(not r['top5'] for r in group),
            mrr5=round(mean(1/r['rank'] if r['rank'] else 0 for r in group),4))
files = ['parth/kb.py','parth/retrieve.py','kb/verses.json','kb/chapters.json','kb/situations.json','kb/translations/swarupananda.json']
hashes = {p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in files}
hashes['prompts.tsv']=hashlib.sha256((here/'prompts.tsv').read_bytes()).hexdigest()
print(json.dumps(summary,indent=2))
(here/'results.json').write_text(json.dumps(dict(summary=summary,sha256=hashes,results=rows),indent=2)+'\n')

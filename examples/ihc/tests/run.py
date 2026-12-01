from pathlib import Path
import sys,json,hashlib,csv,argparse
from rdflib import Graph, Namespace, URIRef, Literal, RDF, RDFS, XSD
from rdflib.namespace import PROV
from rdflib.util import from_n3
from offline import fallback,onto
ROOT=Path(__file__).resolve().parents[1];B=Namespace('https://example.org/biopaa/ontology#');E=Namespace('https://example.org/biopaa/d6/');Q=Namespace('http://qudt.org/schema/qudt/')
args=argparse.ArgumentParser();args.add_argument('--shacl',action='store_true');a=args.parse_args()
manifest=json.loads((ROOT/'metadata/manifest.json').read_text());result=[];graphs={}
shapes={p:Graph().parse(ROOT/'shapes'/f'{p}.ttl') for p in ['draft','ready']}
for row in manifest:
 name=row['name'];g=graphs[name]=Graph().parse(ROOT/'graphs'/f'{name}.ttl');assert len(g)==row['triples']
 for profile,shape in shapes.items():
  if a.shacl:
   from pyshacl import validate
   ok,_,detail=validate(g,shacl_graph=shape,ont_graph=onto,inference='rdfs',advanced=True); findings=[detail] if not ok else []
  else:
   data=g+onto;ok,findings=fallback(data,shape)
  passed=bool(ok)==row[profile+'_expected'];result.append(dict(graph=name,profile=profile,expected=row[profile+'_expected'],actual=bool(ok),pass_=passed,findings=findings));print('PASS' if passed else 'FAIL',name,profile,ok,flush=True)
# Verify offsets, local snapshot hashes, and exact quotes (not full source text offsets).
count=0
for s in csv.DictReader((ROOT/'metadata/source_register.csv').open()):
 txt=(ROOT/s['snapshot']).read_text(); assert hashlib.sha256(txt.encode()).hexdigest()==s['sha256']
 for g in graphs.values():
  for sp in g.subjects(B.partOfVersion,E[s['source']+'/document']):
   start=int(g.value(sp,B.sourceOffsetStart));end=int(g.value(sp,B.sourceOffsetEnd));assert txt[start:end]==str(g.value(sp,B.exactQuote));count+=1
# Check that a patch actually changes exactly the intended triple, and v2 matches.
base=graphs['04_synthetic_baseline'];rev=graphs['09_revised_plan'];patch=json.loads((ROOT/'metadata/repair_patch.json').read_text())
def canon(g):return '\n'.join(sorted(' '.join(t.n3() for t in row)+' .' for row in g))+'\n'
assert hashlib.sha256(canon(base).encode()).hexdigest()==patch['base_sha256']
removed={tuple(from_n3(x) for x in t) for t in patch['remove']};added={tuple(from_n3(x) for x in t) for t in patch['add']};assert removed<=set(base);assert not added&set(base)
param=URIRef(patch['scope_parameter']);q=base.value(param,B.hasValue);assert all(t[0]==q and t[1]==Q.numericValue for t in removed|added)
patched=set(base)-removed|added
old=str(E)+'T01/';new=str(E)+'T02/'
def back(x):return URIRef(str(x).replace(new,old,1)) if isinstance(x,URIRef) and str(x).startswith(new) else x
normalized={tuple(back(x) for x in t) for t in rev};normalized.remove((E['T01/plan'],PROV.wasRevisionOf,E['T01/plan']));normalized.remove((E['T01/plan'],B.versionIdentifier,Literal('v2',datatype=XSD.string)));normalized.add((E['T01/plan'],B.versionIdentifier,Literal('v1',datatype=XSD.string)))
assert normalized==patched
# Independent correction of missing unit, against clean fixture ground truth.
bad=graphs['05_missing_unit'];p2=json.loads((ROOT/'metadata/unit_repair_patch.json').read_text());assert hashlib.sha256(canon(bad).encode()).hexdigest()==p2['base_sha256'];delta2={tuple(from_n3(x) for x in t) for t in p2['add']};assert not (delta2&set(bad));assert set(bad)|delta2==set(base)
assert all(t[0]==q and t[1]==Q.unit for t in delta2)
def back3(x):return URIRef(str(x).replace(str(E)+'T03/',old,1)) if isinstance(x,URIRef) and str(x).startswith(str(E)+'T03/') else x
n3={tuple(back3(x) for x in t) for t in graphs['13_corrected_unit']};n3.remove((E['T01/plan'],PROV.wasRevisionOf,E['T01/plan']));n3.remove((E['T01/plan'],B.versionIdentifier,Literal('corrected-v2',datatype=XSD.string)));n3.add((E['T01/plan'],B.versionIdentifier,Literal('v1',datatype=XSD.string)));assert n3==set(base)
# CQ smoke tests on suitable cases, not gold-standard evaluation of all CQs.
cq={};g=graphs['10_repair_record']+graphs['03_vendor_context']
for p in sorted((ROOT/'queries').glob('*.rq')):
 rows=list(g.query(p.read_text()));cq[p.stem]=len(rows);assert rows,p.name
report=dict(mode='pySHACL' if a.shacl else 'restricted D5 offline subset; not standards-conformant SHACL',profile_tests=result,passed=sum(r['pass_'] for r in result),total=len(result),source_passages_offset_verified=count,patch_exact_delta={'removed':len(removed),'added':len(added),'revision_matches':True,'nonedited_triples_preserved':True},unit_repair_exact_delta={'added':len(delta2),'removed':0,'restores_baseline':True,'revision_matches':True},cq_smoke_test_rows=cq,owl_reasoner='not executed',biological_validation='not performed')
(ROOT/'tests'/('pyshacl-report.json' if a.shacl else 'report.json')).write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items() if k!='profile_tests'},indent=2));sys.exit(0 if report['passed']==report['total'] else 1)

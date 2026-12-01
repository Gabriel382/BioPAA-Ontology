#!/usr/bin/env python3
"""Offline regression check of the restricted SHACL subset used here; --shacl invokes real pySHACL."""
from pathlib import Path
import argparse,json,sys
from rdflib import Graph,Namespace,RDF,RDFS,OWL,URIRef,Literal
from rdflib.collection import Collection
from rdflib.compare import isomorphic
ROOT=Path(__file__).resolve().parents[1]
SH=Namespace('http://www.w3.org/ns/shacl#'); BP=Namespace('https://example.org/biopaa/ontology#')
parser=argparse.ArgumentParser();parser.add_argument('--shacl',action='store_true');args=parser.parse_args()
onto=Graph().parse(ROOT/'ontology/biopaa.ttl');xml=Graph().parse(ROOT/'ontology/biopaa.owl');assert isomorphic(onto,xml),'OWL and Turtle differ'
for path in (ROOT/'ontology').glob('M*.owl'): assert isomorphic(Graph().parse(path),Graph().parse(path.with_suffix('.ttl'))),path
# structural checks; not an OWL DL reasoner
classes=set(onto.subjects(RDF.type,OWL.Class)); properties=set(onto.subjects(RDF.type,OWL.ObjectProperty)); data_props=set(onto.subjects(RDF.type,OWL.DatatypeProperty));assert not(properties&data_props)
for x,y in onto.subject_objects(RDFS.subClassOf): assert x in classes and y in classes,(x,y)
for x,y in onto.subject_objects(OWL.disjointWith):assert x in classes and y in classes
for c in classes:
 if isinstance(c,URIRef):
  ancestors=set(onto.transitive_objects(c,RDFS.subClassOf)); assert not any(a in ancestors and b in ancestors for a,b in onto.subject_objects(OWL.disjointWith)),c
assert len(set(onto.objects(None,BP.conceptID)))==70
# only known shape constructs are implemented in offline checker; fail if new constructs appear
allowed={SH.targetClass,SH.property,SH.path,SH.minCount,SH.maxCount,SH['class'],SH.datatype,SH.nodeKind,SH['in'],SH.minInclusive,SH.maxInclusive,SH.sparql,SH.select,SH.message}
def fallback(data,shapes):
 for _,p,_ in shapes:
  if str(p).startswith(str(SH)) and p not in allowed:raise ValueError(f'Unsupported SHACL feature {p}')
 def isa(n,c):return any(c in set(data.transitive_objects(t,RDFS.subClassOf))|set(onto.transitive_objects(t,RDFS.subClassOf)) for t in data.objects(n,RDF.type))
 nodes=set(data.subjects(RDF.type,None));findings=[]
 for shape,c in shapes.subject_objects(SH.targetClass):
  for n in nodes:
   if not isa(n,c):continue
   for ps in shapes.objects(shape,SH.property):
    p=shapes.value(ps,SH.path);vs=list(data.objects(n,p));checks=[]
    for key in [SH.minCount,SH.maxCount]:
     v=shapes.value(ps,key)
     if v is not None and (len(vs)<int(v) if key==SH.minCount else len(vs)>int(v)):checks.append(str(key))
    for v in vs:
     cl=shapes.value(ps,SH['class']); dt=shapes.value(ps,SH.datatype); nk=shapes.value(ps,SH.nodeKind); lis=shapes.value(ps,SH['in']); mi=shapes.value(ps,SH.minInclusive); ma=shapes.value(ps,SH.maxInclusive)
     if cl is not None and not isa(v,cl):checks.append('class')
     if dt is not None and (not isinstance(v,Literal) or v.datatype!=dt or v.ill_typed):checks.append('datatype')
     if nk is not None and (nk!=SH.IRI or not isinstance(v,URIRef)):checks.append('nodeKind')
     if lis is not None and v not in Collection(shapes,lis):checks.append('in')
     if mi is not None and (not isinstance(v,Literal) or not v>=mi):checks.append('minInclusive')
     if ma is not None and (not isinstance(v,Literal) or not v<=ma):checks.append('maxInclusive')
    if checks:findings.append(f'{n.n3()} {p.n3()}: {", ".join(checks)}')
   for s in shapes.objects(shape,SH.sparql):
    q=shapes.value(s,SH.select); msg=shapes.value(s,SH.message)
    if list(data.query(str(q),initBindings={'this':n})):findings.append(f'{n.n3()}: {msg}')
 return not findings,findings
manifest=json.loads((ROOT/'tests/manifest.json').read_text());result=[]
for case in manifest:
 data=Graph().parse(ROOT/'tests'/f"{case['name']}.ttl"); shapes=Graph().parse(ROOT/'shapes'/f"{case['profile']}.ttl")
 if args.shacl:
  from pyshacl import validate
  ok,_,detail=validate(data,shacl_graph=shapes,ont_graph=onto,inference='rdfs',advanced=True); findings=[detail]
 else:
  # include only schema declarations/hierarchy for the explicit class checks
  data+=onto;ok,findings=fallback(data,shapes)
 passed=ok==case['expected_conforms'];result.append({**case,'actual_conforms':ok,'passed':passed,'findings':findings}); print(('PASS' if passed else 'FAIL'),case['name'],ok)
# CQ smoke tests on synthetic fixture only; not full competency assessment.
fixture=Graph().parse(ROOT/'tests/fixture.ttl');cq={}
for p in sorted((ROOT/'queries').glob('*.rq')):
 rows=list(fixture.query(p.read_text()));cq[p.stem]=len(rows);print(p.stem,len(rows),'rows');assert rows,p
report={'mode':'pySHACL' if args.shacl else 'restricted offline SHACL-subset checker (not conformant SHACL engine)','structural_checks':'passed','owl_dl_reasoner':'not executed','cases':result,'cq_smoke_test_rows':cq,'passed':sum(c['passed'] for c in result),'total':len(result)}
(ROOT/'tests'/('pyshacl-report.json' if args.shacl else 'offline-report.json')).write_text(json.dumps(report,indent=2));sys.exit(0 if all(c['passed'] for c in result) else 1)

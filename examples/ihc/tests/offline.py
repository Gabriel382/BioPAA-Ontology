from rdflib import Graph,Namespace,RDF,RDFS,OWL,URIRef,Literal
from rdflib.collection import Collection
from pathlib import Path
SH=Namespace("http://www.w3.org/ns/shacl#")
BP=Namespace("https://example.org/biopaa/ontology#")
onto=Graph().parse(Path(__file__).resolve().parents[1]/"ontology/biopaa.ttl")
allowed={SH.targetClass,SH.property,SH.path,SH.minCount,SH.maxCount,SH["class"],SH.datatype,SH.nodeKind,SH["in"],SH.minInclusive,SH.maxInclusive,SH.sparql,SH.select,SH.message}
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

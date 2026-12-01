from pathlib import Path
import re,csv,json,shutil
from collections import defaultdict
from rdflib import Graph, Namespace, URIRef, Literal, BNode, RDF,RDFS,OWL,XSD
from rdflib.collection import Collection
from xml.etree.ElementTree import Element,SubElement,ElementTree
root=Path(__file__).resolve().parents[1]; src=root/'source_inputs'
for d in ['ontology','shapes','tests','metadata','queries']: (root/d).mkdir(exist_ok=True)
B=Namespace('https://example.org/biopaa/ontology#'); O='https://example.org/biopaa/ontology'; P=Namespace('http://www.w3.org/ns/prov#'); Q=Namespace('http://qudt.org/schema/qudt/'); T=Namespace('http://www.w3.org/2006/time#'); A=Namespace('http://www.w3.org/ns/oa#'); S=Namespace('http://www.w3.org/ns/shacl#'); PP=Namespace('http://purl.org/net/p-plan#'); D=Namespace('http://purl.org/dc/terms/'); E=Namespace('https://example.org/biopaa/test/');
def graph():
 g=Graph()
 for n,ns in [('bp',B),('prov',P),('qudt',Q),('time',T),('oa',A),('sh',S),('pplan',PP),('dct',D),('ex',E)]: g.bind(n,ns)
 return g
mods={f'M{i:02}':graph() for i in range(1,9)}
titles=['Experimental Knowledge','Biological Entities','Time, Space & Quantities','Experimental Workflow','Constraints & Resources','Evidence & Provenance','Revision & Validation','Execution & Evaluation']
for (m,g),title in zip(mods.items(),titles):
 u=URIRef(O+'/'+m);g.add((u,RDF.type,OWL.Ontology));g.add((u,RDFS.label,Literal('BioPAA '+m+' — '+title,lang='en')));g.add((u,OWL.versionIRI,URIRef(O+'/0.1.0/'+m)));g.add((u,OWL.versionInfo,Literal('0.1.0 experimental')))
# Explicit normalization of D4 diagram aliases. Material and action references are records, not biological entities/classes.
external={'qudt:QuantityValue':Q.QuantityValue,'qudt:Unit':Q.Unit,'QuantityKind':Q.QuantityKind,'time:Duration':T.Duration,'time:Interval (actual)':T.Interval,'OA Selector':A.Selector,'prov:Agent':P.Agent,'sh:ValidationResult':S.ValidationResult}
alias={'Previous PlanVersion':'PlanVersion','Base PlanVersion':'PlanVersion','Candidate PlanVersion':'PlanVersion','Successor StepSpec':'StepSpec','Chemical / ReagentTypeRef':'ReagentTypeRef','Equipment / ContainerTypeRef':'EquipmentTypeRef','MaterialRef':'CanonicalTypeRef','Claim / Evidence':'ScientificAssertion','PlanElement / Scope':'PlanElement','Parameter / Entity reference':'PlanElement','Extraction / Inference Activity':'ExtractionActivity','ProtocolRepair Activity':'ProtocolRepair','Observation / AssayResult':'Observation','Variable / IO binding':'Variable','ControlFlow / Guard':'ControlFlow','PatchArtifact / Operation':'PatchArtifact','ECO evidence type':'EvidenceTypeRef','Hard / Soft; Origin; Priority':'RequirementModality','RatioBasis / Convention':'RatioBasis','UnknownKind / ReviewStatus':'FieldStatus','Numeric literal':None}
classes={}; uses=defaultdict(set); edges=defaultdict(set); declared_external={}; normalized={}; ids={}
for m,g in mods.items():
 text=(src/(m+'.dot')).read_text(); nodes={}
 for key,label in re.findall(r'^\s*(\w+) \[label="([^"]+)"',text,re.M):
  # only nodes, not edge lines
  name=label.replace('\\n',' '); name=re.sub(r'\s+C\d{3}(?:,\s*C\d{3})*','',name);name=re.sub(r'\s+\(M\d\d\)$','',name).strip();name=re.sub(r'\s+',' ',name)
  term=external.get(name, 'missing'); canon=alias.get(name,name)
  if term=='missing': term=B[canon] if canon else None
  nodes[key]=term; normalized[(m,key)]=term
  if term is None: continue
  uses[term].add(m)
  for cid in re.findall(r'C\d{3}',label): ids[cid]=term
  if str(term).startswith(str(B)): classes.setdefault(term,m)
  else: declared_external[term]=m
 for a,b,lab in re.findall(r'^\s*(\w+) -> (\w+) \[label="([^"]+)"',text,re.M):
  x,y=nodes[a],nodes[b]
  if lab=='is-a': g.add((x,RDFS.subClassOf,y));continue
  lab=lab.replace(' (optional)',''); prop={'prov:wasRevisionOf':P.wasRevisionOf,'prov:wasDerivedFrom':P.wasDerivedFrom,'prov:wasGeneratedBy':P.wasGeneratedBy,'prov:used':P.used,'prov:wasAssociatedWith':P.wasAssociatedWith,'prov:generated':P.generated,'p-plan:correspondsToStep':PP.correspondsToStep,'qudt:unit':Q.unit,'qudt:numericValue':Q.numericValue}.get(lab,B[lab]); edges[prop].add((x,y,m))
# Assign module ownership from D2 ID mapping; override cross-module first occurrences.
rows=list(csv.DictReader(open(src/'BioPAA_D4_Concept_Traceability.csv',encoding='utf-8-sig')))
for r in rows:
 c=ids[r['D2 ID']]
 if str(c).startswith(str(B)): classes[c]=r['D4 module']
for name,m in {'PlanElement':'M01','ActionTypeRef':'M01','CanonicalTypeRef':'M02','PhysicalItem':'M02','ProductRecord':'M02','LotRecord':'M02','EvidenceTypeRef':'M06','ConditionExpression':'M05','RequirementModality':'M05','RatioBasis':'M03','FieldStatus':'M06','ContainerTypeRef':'M02','Guard':'M04','PatchOperation':'M07','FindingKind':'M07','AssessmentKind':'M05','AssertionOrigin':'M06','ReviewStatus':'M07','ExecutionStatusKind':'M08','ProtectedCommitment':'M07','ResourceObservation':'M05','EstimateAssumption':'M08','SourceMention':'M06','MappingCandidate':'M06','InferenceActivity':'M06'}.items(): classes[B[name]]=m
# Additional semantics required by D3 beyond compressed diagram labels.
def edge(p,a,b,m): edges[B[p]].add((B[a] if type(a) is str else a,B[b] if type(b) is str else b,m))
for args in [ ('hasAssessmentKind','QualifiedAssessment','AssessmentKind','M05'),('hasFindingKind','ValidationFinding','FindingKind','M07'),('hasOrigin','ScientificAssertion','AssertionOrigin','M06'),('hasReviewStatus','ValidationFinding','ReviewStatus','M07'),('hasReviewStatus','ExtractionCandidate','ReviewStatus','M06'),('hasExecutionStatus','StepExecutionStatus','ExecutionStatusKind','M08'),('hasOperation','PatchArtifact','PatchOperation','M07'),('hasGuard','ControlFlow','Guard','M04'),('supportsRecommendation','ParameterBinding','ExperimentalRecommendation','M06'),('hasMention','ExtractionCandidate','SourceMention','M06'),('hasMappingCandidate','ExtractionCandidate','MappingCandidate','M06'),('mapsTo','MappingCandidate','CanonicalTypeRef','M06'),('inPassage','SourceMention','SourcePassage','M06'),('hasRequirement','PlanVersion','Requirement','M05'),('hasProtectedElement','ProtectedCommitment','PlanElement','M07'),('hasFinding','RepairOutcome','ValidationFinding','M07'),('candidateRevision','RepairOutcome','PlanVersion','M07'),('hasRequiredKind','ParameterBinding',Q.QuantityKind,'M03'),('hasCondition','ExperimentalContext','ApplicabilityCondition','M05'),('describesStep','ParameterBinding','StepSpec','M03')]: edge(*args)
# Controlled values are individuals, not extra classes per kind.
values={'RequirementModality':['Hard','Soft'],'RatioBasis':['StockToFinal','StockToDiluent'],'AssessmentKind':['Compatible','Incompatible','Substitution'],'FindingKind':['ParameterFinding','SequenceFinding','StateFinding','ResourceFinding','EvidenceFinding','CriticalOmission','ScientificReview'],'AssertionOrigin':['Extracted','Inferred','Curated'],'FieldStatus':['Missing','Ambiguous','NotApplicable','Unresolved'],'ReviewStatus':['Pending','Accepted','Rejected','NeedsReview'],'ExecutionStatusKind':['Performed','Skipped','Modified','NotRecorded']}
for c,vs in values.items():
 g=mods[classes[B[c]]]
 for v in vs:g.add((B[v],RDF.type,OWL.NamedIndividual));g.add((B[v],RDF.type,B[c]));g.add((B[v],RDFS.label,Literal(v)))
# Class hierarchy, no blanket equivalence to external biological terms.
subs={'PlanVersion':'PlanElement','StepSpec':'PlanElement','ProtocolTemplate':'PlanElement','ParameterBinding':'PlanElement','MaterialBinding':'PlanElement','ReagentTypeRef':'CanonicalTypeRef','BiologicalTypeRef':'CanonicalTypeRef','EquipmentTypeRef':'CanonicalTypeRef','ContainerTypeRef':'EquipmentTypeRef','ExpectedState':'StateDescription','Guard':'ConditionExpression','PreconditionExpression':'ConditionExpression','EffectExpression':'ConditionExpression','InferenceActivity':'ExtractionActivity'}
for c,p in subs.items(): mods[classes[B[c]]].add((B[c],RDFS.subClassOf,B[p]))
for c,p in {'PlanVersion':P.Entity,'ProtocolTemplate':P.Entity,'StepSpec':P.Entity,'ScientificAssertion':P.Entity,'SourcePassage':P.Entity,'VersionedSourceDocument':P.Entity,'PatchArtifact':P.Entity,'ProtocolRepair':P.Activity,'ExtractionActivity':P.Activity,'RunActivity':P.Activity,'ApprovalDecision':P.Activity}.items(): mods[classes[B[c]]].add((B[c],RDFS.subClassOf,p));declared_external.setdefault(p,classes[B[c]])
# P-Plan alignment is deliberately deferred; correspondsToStep is used only as a referenced predicate.
for a,b in [('PlanElement','RunActivity'),('PlanElement','PhysicalItem'),('StateDescription','PhysicalItem'),('CanonicalTypeRef','PhysicalItem')]: mods[classes[B[a]]].add((B[a],OWL.disjointWith,B[b]))
def label(u):return re.sub(r'(?<=[a-z])(?=[A-Z])',' ',str(u).split('#')[-1].split('/')[-1])
for c,m in classes.items():
 g=mods[m];g.add((c,RDF.type,OWL.Class));g.add((c,RDFS.label,Literal(label(c),lang='en')));g.add((c,RDFS.isDefinedBy,URIRef(O+'/'+m)))
# Generic properties with multiple uses get union domain/range, not intersecting assertions.
def union(g,terms):
 ts=sorted(set(terms),key=str)
 if len(ts)==1:return ts[0]
 n=BNode();l=BNode();g.add((n,RDF.type,OWL.Class));g.add((n,OWL.unionOf,l));Collection(g,l,ts);return n
for p,trip in edges.items():
 if not str(p).startswith(str(B)): continue
 m=sorted(t[2] for t in trip)[0];g=mods[m];g.add((p,RDF.type,OWL.ObjectProperty));g.add((p,RDFS.label,Literal(label(p),lang='en')))
 # Open interface properties (not exhaustive domains/ranges)
 if str(p).split('#')[-1] not in {'about','hasValue','hasCondition','hasObjective','hasEvidence','inContext','checks','appliesTo','affects','allowsEditOf','potentiallyAffects','hasProtectedElement','hasReportResult','describes','subject','object'}:
  g.add((p,RDFS.domain,union(g,[t[0] for t in trip])));g.add((p,RDFS.range,union(g,[t[1] for t in trip])))
# Data properties and annotation traceability
for name,m,dtype in [('externalIRI','M02',XSD.anyURI),('identifier','M02',XSD.string),('versionIdentifier','M01',XSD.string),('expressionText','M05',XSD.string),('exactQuote','M06',XSD.string),('sourceOffsetStart','M06',XSD.nonNegativeInteger),('sourceOffsetEnd','M06',XSD.nonNegativeInteger),('confidence','M06',XSD.decimal),('severity','M07',XSD.string),('rationale','M07',XSD.string),('patchText','M07',XSD.string),('baseDigest','M07',XSD.string),('operationKind','M07',XSD.string),('priority','M05',XSD.integer),('ratioNumerator','M03',XSD.decimal),('ratioDenominator','M03',XSD.decimal),('outcomeStatus','M07',XSD.string),('approvalStatus','M07',XSD.string)]:
 g=mods[m];g.add((B[name],RDF.type,OWL.DatatypeProperty));g.add((B[name],RDFS.range,dtype));g.add((B[name],RDFS.label,Literal(label(B[name]),lang='en')))
meta=graph(); ext=graph();eu=URIRef(O+'/external-signatures');ext.add((eu,RDF.type,OWL.Ontology));ext.add((eu,RDFS.comment,Literal('Declaration-only external signatures for offline editing. Not imported upstream axioms; no equivalence or alignment claims.')))
for p,trip in edges.items():
 if not str(p).startswith(str(B)):ext.add((p,RDF.type,OWL.DatatypeProperty if p==Q.numericValue else OWL.ObjectProperty))
for c in declared_external:ext.add((c,RDF.type,OWL.Class))
for ann in ['requirementID','competencyQuestionID','conceptID','patternID']:
 meta.add((B[ann],RDF.type,OWL.AnnotationProperty))
for r in rows:
 term=ids[r['D2 ID']];
 for col,ann in [('D2 ID','conceptID'),('D3 pattern','patternID'),('D1 requirements','requirementID'),('D1 CQs','competencyQuestionID')]:
  for v in r[col].split('; '):meta.add((term,B[ann],Literal(v)))
 r['D5 IRI']=str(term);r['D5 implementation']='External signature only' if not str(term).startswith(str(B)) else 'Local candidate; controlled category where applicable'
with open(root/'metadata/traceability.csv','w',encoding='utf-8',newline='') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
# Descriptions are scoped to this prototype, not asserted as external definitions.
for c,m in classes.items():
 covered=[r['D2 concept'] for r in rows if ids[r['D2 ID']]==c]
 if covered: mods[m].add((c,RDFS.comment,Literal('Local representation of D2 requirement(s): '+ '; '.join(covered)+'. See metadata/traceability.csv for scope.',lang='en')))
for name,definition in {
 'PlanVersion':'An identifiable specification of a proposed experiment; not the execution of that experiment.',
 'StepSpec':'A planned experimental operation in a plan version, distinct from an actual laboratory activity.',
 'CanonicalTypeRef':'A local reference record pointing to a canonical concept IRI; not the external class or a physical item.',
 'MaterialBinding':'Qualified association between a step, a material or equipment type, and its experimental role; may bind a specific item.',
 'StateDescription':'Description of a material state in the context of a plan; not the physical material itself.',
 'ExpectedState':'Description of a state expected after a planned action, not an observed state.',
 'ScientificAssertion':'A claim record whose origin and supporting evidence can be tracked independently of its truth.',
 'QualifiedAssessment':'Contextual assessment of compatibility, incompatibility or substitution, not an unconditional relationship.',
 'RepairCandidate':'A proposed patch associated with a precise base plan version and editable scope; not an applied or approved repair.',
 'RepairScope':'Explicit collection of plan elements whose modification is permitted in a repair proposal.',
 'ImpactAssessment':'Record of potential downstream effects; reachability does not itself establish a confirmed effect.',
 'PreservationRequirement':'Requirement to preserve explicitly identified commitments across a revision.',
 'RepairOutcome':'Recorded evaluation of a candidate, not an automatic assertion of validity or approval.',
 'ApprovalDecision':'Accountable review decision concerning a specific plan version; separate from formal validation.',
 'RunRecord':'Record of execution against a specific version of a plan.'}.items():
 c=B[name];mods[classes[c]].add((c,RDFS.comment,Literal(definition,lang='en')))
for a,b in [('PlanVersion','StepSpec'),('ProtocolTemplate','PlanVersion'),('RepairCandidate','ProtocolRepair')]: mods[classes[B[a]]].add((B[a],OWL.disjointWith,B[b]))
mods['M04'].add((B.directlyPrecedes,RDF.type,OWL.IrreflexiveProperty))
mods['M04'].add((B.directlyPrecedes,RDF.type,OWL.AsymmetricProperty))
mods['M06'].add((B.supportsRecommendation,OWL.inverseOf,B.recommends))

# Attach metadata to modules and publish one self-contained merged ontology, plus import-based entry.
for s,p,o in meta:
 if s in classes:mods[classes[s]].add((s,p,o))
 else:ext.add((s,p,o))
for a in meta.subjects(RDF.type,OWL.AnnotationProperty):ext.add((a,RDF.type,OWL.AnnotationProperty))
entry=graph();ou=URIRef(O);entry.add((ou,RDF.type,OWL.Ontology));entry.add((ou,OWL.versionIRI,URIRef(O+'/0.1.0')));entry.add((ou,OWL.versionInfo,Literal('0.1.0 experimental')));entry.add((ou,RDFS.label,Literal('BioPAA Ontology',lang='en')));entry.add((ou,RDFS.comment,Literal('Provisional example.org namespace; experimental ontology, not biologically validated.')))
merged=graph();merged+=entry
catalog=Element('catalog',{'xmlns':'urn:oasis:names:tc:entity:xmlns:xml:catalog','prefer':'public'})
for m,g in list(mods.items())+[('external-signatures',ext)]:
 uri=URIRef(O+'/'+m);g.serialize(root/f'ontology/{m}.owl',format='xml');g.serialize(root/f'ontology/{m}.ttl',format='turtle');entry.add((ou,OWL.imports,uri));SubElement(catalog,'uri',{'name':str(uri),'uri':m+'.owl'})
 for s,p,o in g:
  if s!=uri:merged.add((s,p,o))
entry.serialize(root/'ontology/biopaa-modular.owl',format='xml');merged.serialize(root/'ontology/biopaa.owl',format='xml');merged.serialize(root/'ontology/biopaa.ttl',format='turtle');ElementTree(catalog).write(root/'ontology/catalog-v001.xml',encoding='utf-8',xml_declaration=True)
print('classes',len(classes),'local object properties',sum(str(p).startswith(str(B)) for p in edges),'triples',len(merged),'ids',len(ids));print('invalid classes',[str(c) for c in classes if ' ' in str(c) or '/' in str(c).split('#')[-1]])
# Operational SHACL profiles: draft graph structure vs ready-for-review completeness.
shapes=graph();ready=graph();
def shape(g,name,c,props):
 u=B[name+'Shape'];g.add((u,RDF.type,S.NodeShape));g.add((u,S.targetClass,c if isinstance(c,URIRef) else B[c]));
 for path,opts in props:
  pp=B[name+'_'+str(path).split('#')[-1].split('/')[-1]+'PS'];g.add((u,S.property,pp));g.add((pp,S.path,path if isinstance(path,URIRef) else B[path]));
  for key,val in opts.items():
   if key=='in':
    n=BNode();Collection(g,n,[B[v] for v in val]);g.add((pp,S['in'],n));continue
   if key=='class':val=val if isinstance(val,URIRef) else B[val]
   if key in ['minCount','maxCount','minInclusive','maxInclusive']:val=Literal(val)
   g.add((pp,S[key],val))
 return u
def req(c):return {'minCount':1,'class':c}
def one(c):return {'minCount':1,'maxCount':1,'class':c}
def textreq():return {'minCount':1,'maxCount':1,'datatype':XSD.string}
def iri():return {'minCount':1,'nodeKind':S.IRI}
for name,c,props in [
 ('Plan','PlanVersion',[('hasStep',req('StepSpec')),('hasObjective',req('Objective')),('versionIdentifier',textreq())]),
 ('Step','StepSpec',[('describesActionType',one('ActionTypeRef'))]),
 ('Binding','MaterialBinding',[('bindsType',one('CanonicalTypeRef')),('hasRoleType',one('RoleType'))]),
 ('Reference','CanonicalTypeRef',[('externalIRI',{'maxCount':1,'datatype':XSD.anyURI})]),
 ('Quantity',Q.QuantityValue,[(Q.numericValue,{'minCount':1,'maxCount':1,'datatype':XSD.decimal}),(Q.unit,{'minCount':1,'maxCount':1,'nodeKind':S.IRI})]),
 ('Parameter','ParameterBinding',[('hasQuantityKind',one(Q.QuantityKind)),('hasValue',{'maxCount':1,'class':Q.QuantityValue})]),
 ('Dilution','DilutionSpecification',[('hasBasis',{'minCount':1,'maxCount':1,'in':['StockToFinal','StockToDiluent']}),('ratioNumerator',{'minCount':1,'maxCount':1,'datatype':XSD.decimal,'minInclusive':0}),('ratioDenominator',{'minCount':1,'maxCount':1,'datatype':XSD.decimal,'minInclusive':0})]),
 ('Transfer','TransferSpec',[('sourceContainer',one('ContainerRef')),('destinationContainer',one('ContainerRef')),('describesStep',one('StepSpec'))]),
 ('Transition','StateTransition',[('requiresState',req('StateDescription')),('expectsState',req('ExpectedState'))]),
 ('Dependency','ExperimentalDependency',[('producer',one('StepSpec')),('consumer',one('StepSpec')),('viaVariable',one('Variable'))]),
 ('Requirement','Requirement',[('hasModality',{'minCount':1,'maxCount':1,'in':['Hard','Soft']}),('appliesTo',req('PlanElement')),('hasCondition',req('ConditionExpression'))]),
 ('Assessment','QualifiedAssessment',[('subject',iri()),('object',iri()),('inContext',one('ExperimentalContext')),('hasAssessmentKind',{'minCount':1,'maxCount':1,'in':['Compatible','Incompatible','Substitution']}),('hasEvidence',req('ScientificAssertion'))]),
 ('Recommendation','ExperimentalRecommendation',[('recommends',req('ParameterBinding')),('appliesIn',one('ExperimentalContext')),('supportedBy',req('ScientificAssertion'))]),
 ('Claim','ScientificAssertion',[('hasOrigin',{'minCount':1,'maxCount':1,'in':['Extracted','Inferred','Curated']}),('hasEvidence',req('EvidenceRecord'))]),
 ('Passage','SourcePassage',[('partOfVersion',one('VersionedSourceDocument')),('exactQuote',textreq()),('sourceOffsetStart',{'minCount':1,'datatype':XSD.nonNegativeInteger}),('sourceOffsetEnd',{'minCount':1,'datatype':XSD.nonNegativeInteger})]),
 ('Candidate','ExtractionCandidate',[('candidateAssertion',one('ScientificAssertion')),(P.wasGeneratedBy,req('ExtractionActivity')),('confidence',{'maxCount':1,'datatype':XSD.decimal,'minInclusive':0,'maxInclusive':1})]),
 ('Unresolved','UnresolvedField',[('about',iri()),('hasStatus',{'minCount':1,'maxCount':1,'in':['Missing','Ambiguous','NotApplicable','Unresolved']})]),
 ('Finding','ValidationFinding',[('affects',iri()),('hasFindingKind',req('FindingKind')),('hasReviewStatus',req('ReviewStatus')),('severity',textreq())]),
 ('Repair','RepairCandidate',[('targetsVersion',one('PlanVersion')),('hasScope',one('RepairScope')),('hasPatch',one('PatchArtifact')),('hasJustification',req('RepairJustification'))]),
 ('Patch','PatchArtifact',[('baseDigest',textreq()),('patchText',textreq())]),
 ('Scope','RepairScope',[('allowsEditOf',req('PlanElement'))]),
 ('Preservation','PreservationRequirement',[('protects',req('ProtectedCommitment'))]),
 ('Outcome','RepairOutcome',[('evaluatesCandidate',one('RepairCandidate')),('outcomeStatus',textreq())]),
 ('Approval','ApprovalDecision',[('approvesVersion',one('PlanVersion')),(P.wasAssociatedWith,req(P.Agent)),('rationale',textreq()),('approvalStatus',textreq())]),
 ('Run','RunRecord',[('implementsVersion',one('PlanVersion'))]),
 ('Activity','RunActivity',[(PP.correspondsToStep,one('StepSpec'))]),
 ('StepStatus','StepExecutionStatus',[('aboutStep',one('StepSpec')),('hasExecutionStatus',{'minCount':1,'maxCount':1,'in':['Performed','Skipped','Modified','NotRecorded']})]),
 ('Estimate','ResourceTimeEstimate',[('about',one('PlanVersion')),('usesAssumption',req('EstimateAssumption'))]),
 ]: shape(shapes,name,c,props)
pre='PREFIX bp: <'+str(B)+'>\nPREFIX prov: <'+str(P)+'>\nPREFIX qudt: <'+str(Q)+'>\n'
def sparql(g,sh,msg,body):
 n=BNode();g.add((sh,S.sparql,n));g.add((n,S.message,Literal(msg)));g.add((n,S.select,Literal(pre+'SELECT $this WHERE { '+body+' }')))
sparql(shapes,B.StepShape,'Direct precedence must not contain a cycle; use explicit bounded control flow for loops.','$this bp:directlyPrecedes+ $this .')
sparql(shapes,B.PassageShape,'End offset must be greater than start offset.','$this bp:sourceOffsetStart ?a ; bp:sourceOffsetEnd ?b . FILTER(?b <= ?a)')
sparql(shapes,B.DilutionShape,'Ratio numerator and denominator must be positive. Stock-to-final numerator cannot exceed denominator.','$this bp:ratioNumerator ?a ; bp:ratioDenominator ?b ; bp:hasBasis ?basis . FILTER(?a <= 0 || ?b <= 0 || (?basis = bp:StockToFinal && ?a > ?b))')
sparql(shapes,B.RecommendationShape,'Claim must link to an exact source passage.','$this bp:supportedBy ?claim . FILTER NOT EXISTS { ?claim prov:wasDerivedFrom ?passage . ?passage a bp:SourcePassage . }')
sparql(shapes,B.RepairShape,'Repair must target a scope containing elements of the base plan (V1 step/plan/parameter/binding scope).','$this bp:targetsVersion ?plan ; bp:hasScope/bp:allowsEditOf ?element . FILTER(?element != ?plan) FILTER NOT EXISTS { ?plan bp:hasStep/(bp:hasParameter|bp:hasBinding)? ?element . }')
# Avoid relying on OWL entailment for draft shape checking: class constraints include explicit or rdfs subclass paths.
# Ready profile blocks missing parameter values and unresolved fields; this is only eligibility for expert review.
shape(ready,'ReadyParameter','ParameterBinding',[])
sparql(ready,B.ReadyParameterShape,'Parameter requires numeric value or explicit dilution before expert review.','FILTER NOT EXISTS { $this bp:hasValue ?v } FILTER NOT EXISTS { $this bp:hasDilution ?d }')
shape(ready,'ReadyUnresolved','UnresolvedField',[])
sparql(ready,B.ReadyUnresolvedShape,'Unresolved fields must be adjudicated before expert review.','$this bp:hasStatus ?s . FILTER(?s != bp:NotApplicable)')
shapes.serialize(root/'shapes/draft.ttl',format='turtle');ready.serialize(root/'shapes/ready-additions.ttl',format='turtle');combined=graph();combined+=shapes;combined+=ready;combined.serialize(root/'shapes/ready.ttl',format='turtle')
# Test fixture uses artificial numeric placeholders; not an IHC recipe.
f=graph();
def inst(n,c,props=()):
 u=E[n];f.add((u,RDF.type,B[c] if type(c) is str else c))
 for p,v in props:f.add((u,B[p] if type(p) is str else p,v))
 return u
inst('goal','Objective');inst('act','ActionTypeRef');inst('role','RoleType');inst('kind',Q.QuantityKind);inst('mat','BiologicalTypeRef');inst('q',Q.QuantityValue,[(Q.numericValue,Literal('1.0',datatype=XSD.decimal)),(Q.unit,E.syntheticUnit)]);inst('binding','MaterialBinding',[('bindsType',E.mat),('hasRoleType',E.role)]);inst('param','ParameterBinding',[('hasQuantityKind',E.kind),('hasValue',E.q),('forBinding',E.binding)]);inst('step1','StepSpec',[('describesActionType',E.act),('hasParameter',E.param),('hasBinding',E.binding),('directlyPrecedes',E.step2)]);inst('step2','StepSpec',[('describesActionType',E.act)]);inst('plan','PlanVersion',[('hasObjective',E.goal),('hasStep',E.step1),('hasStep',E.step2),('versionIdentifier',Literal('v1',datatype=XSD.string))]);inst('context','ExperimentalContext');inst('doc','VersionedSourceDocument');inst('passage','SourcePassage',[('partOfVersion',E.doc),('exactQuote',Literal('Synthetic statement.',datatype=XSD.string)),('sourceOffsetStart',Literal(0,datatype=XSD.nonNegativeInteger)),('sourceOffsetEnd',Literal(20,datatype=XSD.nonNegativeInteger))]);inst('evidence','EvidenceRecord');inst('claim','ScientificAssertion',[('hasOrigin',B.Extracted),('hasEvidence',E.evidence),(P.wasDerivedFrom,E.passage)]);inst('rec','ExperimentalRecommendation',[('recommends',E.param),('appliesIn',E.context),('supportedBy',E.claim)]);inst('expr','ConditionExpression');inst('req','Requirement',[('hasModality',B.Hard),('appliesTo',E.step1),('hasCondition',E.expr)]);inst('var','Variable');inst('dep','ExperimentalDependency',[('producer',E.step1),('consumer',E.step2),('viaVariable',E.var)]);inst('scope','RepairScope',[('allowsEditOf',E.param)]);inst('patch','PatchArtifact',[('baseDigest',Literal('synthetic-placeholder',datatype=XSD.string)),('patchText',Literal('Synthetic patch placeholder; not executable.',datatype=XSD.string))]);inst('why','RepairJustification');inst('repair','RepairCandidate',[('targetsVersion',E.plan),('hasScope',E.scope),('hasPatch',E.patch),('hasJustification',E.why)]);f.serialize(root/'tests/fixture.ttl',format='turtle')
# Store tests as independent fixtures, not a series of mutations.
cases=[('valid_ready','ready',None,None,True),('missing_quantity_unit','draft',(E.q,Q.unit,E.syntheticUnit),None,False),('missing_goal','draft',(E.plan,B.hasObjective,E.goal),None,False),('wrong_unit_node','draft',(E.q,Q.unit,E.syntheticUnit),(E.q,Q.unit,Literal('unknown')),False),('cycle','draft',None,(E.step2,B.directlyPrecedes,E.step1),False),('missing_value_draft','draft',(E.param,B.hasValue,E.q),None,True),('missing_value_ready','ready',(E.param,B.hasValue,E.q),None,False),('unlinked_claim','draft',(E.claim,P.wasDerivedFrom,E.passage),None,False),('bad_offset','draft',(E.passage,B.sourceOffsetEnd,Literal(20,datatype=XSD.nonNegativeInteger)),(E.passage,B.sourceOffsetEnd,Literal(0,datatype=XSD.nonNegativeInteger)),False),('bad_modality','draft',(E.req,B.hasModality,B.Hard),(E.req,B.hasModality,E.other),False),('wrong_scope','draft',(E.scope,B.allowsEditOf,E.param),(E.scope,B.allowsEditOf,E.otherStep),False),('missing_base','draft',(E.repair,B.targetsVersion,E.plan),None,False),('missing_role','draft',(E.binding,B.hasRoleType,E.role),None,False)]
manifest=[]
for n,profile,remove,add,expected in cases:
 z=graph();z+=f
 if remove:z.remove(remove)
 if add:z.add(add)
 if n=='wrong_scope':z.add((E.otherStep,RDF.type,B.StepSpec));z.add((E.otherStep,B.describesActionType,E.act))
 z.serialize(root/f'tests/{n}.ttl',format='turtle');manifest.append({'name':n,'profile':profile,'expected_conforms':expected})
(root/'tests/manifest.json').write_text(json.dumps(manifest,indent=2))
# Selected executable CQ queries; full CQ acceptance remains pending D6.
queries={
 'CQ01':'SELECT ?plan ?step ?goal WHERE { ?plan a bp:PlanVersion ; bp:hasObjective ?goal ; bp:hasStep ?step }',
 'CQ02':'SELECT ?step ?next WHERE { ?step bp:directlyPrecedes ?next }',
 'CQ03':'SELECT ?step ?material ?role WHERE { ?step bp:hasBinding ?b . ?b bp:bindsType ?material ; bp:hasRoleType ?role }',
 'CQ05':'SELECT ?step ?parameter ?value ?unit WHERE { ?step bp:hasParameter ?parameter . ?parameter bp:hasValue ?q . ?q qudt:numericValue ?value ; qudt:unit ?unit }',
 'CQ09':'SELECT ?upstream ?downstream WHERE { ?upstream (^bp:producer/bp:consumer)+ ?downstream }',
 'CQ10':'SELECT ?parameter ?claim ?passage ?document WHERE { ?rec bp:recommends ?parameter ; bp:supportedBy ?claim . ?claim prov:wasDerivedFrom ?passage . ?passage bp:partOfVersion ?document }',
 'CQ13':'SELECT ?requirement ?modality ?element WHERE { ?requirement a bp:Requirement ; bp:hasModality ?modality ; bp:appliesTo ?element }',
 'CQ16':'SELECT ?candidate ?editable ?downstream WHERE { ?candidate bp:hasScope/bp:allowsEditOf ?editable . ?step (bp:hasParameter|bp:hasBinding)? ?editable . ?step (^bp:producer/bp:consumer)+ ?downstream }',
 'CQ17':'SELECT ?candidate ?base ?patch ?justification WHERE { ?candidate a bp:RepairCandidate ; bp:targetsVersion ?base ; bp:hasPatch ?patch ; bp:hasJustification ?justification }',
 }
for k,v in queries.items():(root/f'queries/{k}.rq').write_text(pre+v+'\n')
# External signatures inventory with explicit source and unpinned status.
sources={str(P):'https://www.w3.org/TR/prov-o/',str(Q):'https://qudt.org/schema/qudt/',str(T):'https://www.w3.org/TR/owl-time/',str(A):'https://www.w3.org/TR/annotation-vocab/',str(PP):'https://www.opmw.org/model/p-plan/',str(S):'https://www.w3.org/TR/shacl/'}
with open(root/'metadata/external_signatures.csv','w',newline='') as h:
 w=csv.writer(h);w.writerow(['IRI','Declaration','Reference','Upstream version','License verification','Import status']);
 for t,ty in sorted(ext.subject_objects(RDF.type),key=lambda p:str(p[0])):
  source=next((v for k,v in sources.items() if str(t).startswith(k)),None)
  if source:w.writerow([t,ty,source,'Not pinned','Pending','Reference only; no upstream axioms'])
print('SHACL shapes',len(set(shapes.subjects(RDF.type,S.NodeShape))),'+',len(set(ready.subjects(RDF.type,S.NodeShape))))

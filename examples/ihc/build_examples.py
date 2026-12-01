from pathlib import Path
from rdflib import Graph, Namespace, URIRef, Literal, RDF, RDFS, XSD
from rdflib.namespace import PROV, DCTERMS
from decimal import Decimal
import json, csv, hashlib
ROOT=Path(__file__).resolve().parent
B=Namespace('https://example.org/biopaa/ontology#'); E=Namespace('https://example.org/biopaa/d6/'); Q=Namespace('http://qudt.org/schema/qudt/'); U=Namespace('http://qudt.org/vocab/unit/'); K=Namespace('http://qudt.org/vocab/quantitykind/'); P=Namespace('http://purl.org/net/p-plan#')
manifest=[]; registry=[]; mappings=[]
def new():
 g=Graph()
 for p,n in [('bp',B),('ex',E),('qudt',Q),('unit',U),('qk',K),('prov',PROV),('dct',DCTERMS),('pplan',P)]: g.bind(p,n)
 return g
def clone(g): h=new();h+=g;return h
def node(g,id,cls,label=None):
 n=E[id];g.add((n,RDF.type,B[cls] if type(cls) is str else cls));
 if label:g.add((n,RDFS.label,Literal(label)))
 return n
def add(g,s,p,o):g.add((s,B[p] if type(p) is str else p,o))
def txt(g,s,p,v,dt=XSD.string):add(g,s,p,Literal(v,datatype=dt))
def save(g,name,kind,desc,draft=True,ready=True):
 g.serialize(ROOT/'graphs'/f'{name}.ttl',format='turtle');manifest.append(dict(name=name,kind=kind,description=desc,triples=len(g),draft_expected=draft,ready_expected=ready))
def typed_ref(g,id,cls,label):return node(g,id,cls,label)
def plan(g,p,goal,actions,doc=None):
 pl=node(g,p+'/plan','PlanVersion',p+' illustrative fragment'); txt(g,pl,'versionIdentifier','v1'); obj=node(g,p+'/objective','Objective',goal);add(g,pl,'hasObjective',obj)
 if doc:add(g,pl,PROV.wasDerivedFrom,doc)
 steps=[]
 for i,label in enumerate(actions,1):
  st=node(g,f'{p}/step{i}','StepSpec',label);ac=node(g,f'{p}/action{i}','ActionTypeRef',label);add(g,st,'describesActionType',ac);add(g,pl,'hasStep',st);steps.append(st)
 for a,b in zip(steps,steps[1:]):add(g,a,'directlyPrecedes',b)
 return pl,steps
def bind(g,p,step,label,role,cls='ReagentTypeRef'):
 t=node(g,p+'/type',cls,label);r=node(g,p+'/role','RoleType',role);v=node(g,p+'/binding','MaterialBinding',label+' binding');add(g,v,'bindsType',t);add(g,v,'hasRoleType',r);add(g,step,'hasBinding',v);return v
def param(g,p,st,label,kind,value=None,unit=None):
 x=node(g,p,'ParameterBinding',label);g.add((kind,RDF.type,Q.QuantityKind));add(g,x,'hasQuantityKind',kind);add(g,st,'hasParameter',x)
 if value is not None:
  q=node(g,p+'/quantity',Q.QuantityValue,label+' value');txt(g,q,Q.numericValue,str(Decimal(value).quantize(Decimal("0.0"))),XSD.decimal);add(g,q,Q.unit,unit);add(g,x,'hasValue',q)
 return x
def source(g,p,title,url,location,quotes):
 # UTF-8 excerpt snapshot, not a full-text version. Offsets in Unicode code points.
 doc=node(g,p+'/document','VersionedSourceDocument',title+' (curated excerpt snapshot)');add(g,doc,PROV.wasDerivedFrom,URIRef(url));txt(g,doc,'versionIdentifier','D6-excerpt-2026-12-01');add(g,doc,DCTERMS.source,URIRef(url));
 data='\n'.join(quotes)+'\n'; (ROOT/'sources'/f'{p}.txt').write_text(data,encoding='utf-8');registry.append(dict(source=p,title=title,url=url,locator=location,snapshot=f'sources/{p}.txt',sha256=hashlib.sha256(data.encode()).hexdigest(),access_date='2026-12-01'))
 spans=[];start=0
 for i,quote in enumerate(quotes,1):
  sp=node(g,f'{p}/passage{i}','SourcePassage',f'{location}; excerpt {i}');add(g,sp,'partOfVersion',doc);txt(g,sp,'exactQuote',quote);txt(g,sp,'sourceOffsetStart',start,XSD.nonNegativeInteger);txt(g,sp,'sourceOffsetEnd',start+len(quote),XSD.nonNegativeInteger);spans.append(sp);start+=len(quote)+1
 return doc,spans
def claim(g,p,passage,label,targets):
 c=node(g,p+'/claim','ScientificAssertion',label);e=node(g,p+'/evidence','EvidenceRecord','Source excerpt, manually transcribed');add(g,c,'hasEvidence',e);add(g,c,'hasOrigin',B.Extracted);add(g,c,PROV.wasDerivedFrom,passage);add(g,e,PROV.wasDerivedFrom,passage)
 activity=node(g,p+'/extraction','ExtractionActivity','Manual mapping for D6');candidate=node(g,p+'/candidate','ExtractionCandidate','Unreviewed manual extraction candidate');add(g,candidate,'candidateAssertion',c);add(g,candidate,PROV.wasGeneratedBy,activity);mention=node(g,p+'/mention','SourceMention');add(g,mention,'inPassage',passage);add(g,candidate,'hasMention',mention)
 for t in targets:add(g,c,'about',t);add(g,t,PROV.wasDerivedFrom,passage);mappings.append(dict(claim=str(c),passage=str(passage),target=str(t),interpretation=label,method='manual source mapping; not automated extraction'))
 return c
def unknown(g,p,target,label):
 n=node(g,p,'UnresolvedField',label);add(g,n,'about',target);add(g,n,'hasStatus',B.Missing)
 for c in g.subjects(B.about,target):
  for candidate in g.subjects(B.candidateAssertion,c):add(g,candidate,'hasUnresolvedField',n)
 return n
# Documentary fragment A: only four actions, no inferred numeric values.
g=new();doc,sp=source(g,'S01','An Introduction to the Performance of Immunohistochemistry','https://pmc.ncbi.nlm.nih.gov/articles/PMC6749998/','Introduction, paragraph beginning The sequential steps in IHC', ['antigen retrieval (AR), addition of primary antibody, application of a secondary antibody that binds the primary antibody','addition of a detection reagent']);pl,ss=plan(g,'S01','Localize an antigen in tissue (general IHC objective)',['Antigen retrieval','Primary antibody application','Secondary antibody application','Detection reagent application'],doc);bind(g,'S01/primary',ss[1],'Primary antibody, unspecified identity','Primary antibody');bind(g,'S01/secondary',ss[2],'Secondary antibody, unspecified identity','Secondary antibody');bind(g,'S01/detection',ss[3],'Detection reagent, unspecified identity','Detection reagent');claim(g,'S01/sequence',sp[0],'Reported relative order of retrieval and antibody application',ss[:3]);claim(g,'S01/detection_claim',sp[1],'Reported detection step',ss[3:]);unknown(g,'S01/missing-primary',ss[1],'Primary antibody identity not resolved in excerpt');unknown(g,'S01/missing-conditions',ss[0],'Retrieval conditions not resolved in excerpt');save(g,'01_review_sequence','documentary','Four-step IHC overview; partial order, not a complete SOP.',True,False)
# Documentary fragment B: typical thickness as reported, not universal recommendation.
g=new();doc,sp=source(g,'S02','Immunohistochemistry for Pathologists: Protocols, Pitfalls, and Tips','https://pmc.ncbi.nlm.nih.gov/articles/PMC5122731/','Table 1, Embedding and sectioning; Add primary antibody; Wash rows',['Mostly 4 μm','Add primary antibody','Wash (TBS-T)']);pl,ss=plan(g,'S02','Represent selected paraffin-IHC table entries',['Sectioning','Primary antibody application','Washing'],doc);# selected entries are not necessarily adjacent; direct precedence removed
for a,b in zip(ss,ss[1:]):g.remove((a,B.directlyPrecedes,b))
bind(g,'S02/tissue',ss[0],'Paraffin tissue section (type unresolved)','Sample', 'BiologicalTypeRef');p=param(g,'S02/thickness',ss[0],'Reported typical section thickness',K.Length,4,U.MicroM);claim(g,'S02/thickness_claim',sp[0],'Table reports typical thickness, not a universal bound',[p]);claim(g,'S02/primary_claim',sp[1],'Primary antibody application is listed',[ss[1]]);bind(g,'S02/wash',ss[2],'TBS-T','Wash buffer');claim(g,'S02/wash_claim',sp[2],'Wash with named buffer is listed',[ss[2]]);unknown(g,'S02/unknown-ab',ss[1],'Antibody identity and working parameters absent from selected excerpt');save(g,'02_review_quantity','documentary','Three selected table entries; one reported quantity, no adjacency assertion.',True,False)
# Documentary fragment C: vendor-scoped recommendation, preserve negative control separately.
g=new();doc,sp=source(g,'S03','Chromogenic IHC Staining Protocol of Paraffin-embedded Tissue','https://www.rndsystems.com/resources/protocols/protocol-preparation-and-chromogenic-ihc-staining-paraffin-embedded-tissue','Staining protocol step 8 note and step 9',['negative control using the incubation buffer with no primary antibody','Wash 3 times with wash buffer for 5 minutes']);pl,ss=plan(g,'S03','Represent selected vendor-scoped chromogenic IHC statements',['Wash'],doc);bind(g,'S03/wash',ss[0],'Wash buffer (identity not resolved)','Wash buffer');dur=param(g,'S03/wash_duration',ss[0],'Duration per wash',K.Time,5,U.MIN);rep=param(g,'S03/wash_repetitions',ss[0],'Number of washes',K.Dimensionless,3,U.UNITLESS);ctx=node(g,'S03/context','ExperimentalContext','Vendor chromogenic paraffin-embedded tissue workflow; no transfer assumed');cond=node(g,'S03/applicability','ApplicabilityCondition','Scope of source protocol');expr=node(g,'S03/context_expression','ConditionExpression','Source workflow context');txt(g,expr,'expressionText','Chromogenic IHC of paraffin-embedded tissue, within the referenced vendor workflow.');add(g,cond,'hasExpression',expr);add(g,ctx,'hasCondition',cond);c=claim(g,'S03/wash_claim',sp[1],'Vendor describes repeated washes; duration interpreted per wash',[dur,rep]);rec=node(g,'S03/rec','ExperimentalRecommendation','Vendor-context wash recommendation');add(g,rec,'appliesIn',ctx);add(g,rec,'supportedBy',c)
for v in [dur,rep]:add(g,rec,'recommends',v)
ctrl=claim(g,'S03/control_claim',sp[0],'Source describes negative control without primary antibody',[]);r=node(g,'S03/control_req','Requirement','Negative control requirement (source-scoped)');add(g,r,'appliesTo',pl);add(g,r,'hasModality',B.Hard);e=node(g,'S03/control_expr','ConditionExpression');txt(g,e,'expressionText','Negative control uses incubation buffer without primary antibody.');add(g,r,'hasCondition',e);add(g,r,PROV.wasDerivedFrom,sp[0]);add(g,pl,'hasRequirement',r);add(g,ctrl,'about',r);mappings.append(dict(claim=str(ctrl),passage=str(sp[0]),target=str(r),interpretation='Source-scoped negative control requirement',method='manual source mapping; not automated extraction'));unknown(g,'S03/control_unknown',r,'Control branch execution and details are not modeled in this fragment');save(g,'03_vendor_context','documentary','Contextual numeric recommendation plus separate control requirement.',True,False)
# Synthetic cases: no source-based recommendations, no actual experimental values.
p='T01';g=new();pl,ss=plan(g,p,'SYNTHETIC IHC-themed graph regression, not a lab protocol',['Mock sample preparation','Mock antibody stage','Mock observation']);b=bind(g,p+'/mock',ss[1],'Fictional reagent X','Mock primary role');pa=param(g,p+'/mock_param',ss[1],'Synthetic dimensionless test value',K.Dimensionless,7,U.UNITLESS);add(g,pa,'forBinding',b);q=g.value(pa,B.hasValue);state0=node(g,p+'/state0','StateDescription','Mock initial state');state1=node(g,p+'/state1','ExpectedState','Mock expected state');tr=node(g,p+'/transition','StateTransition');add(g,tr,'requiresState',state0);add(g,tr,'expectsState',state1);add(g,ss[0],'describesTransition',tr);var=node(g,p+'/variable','Variable','Mock prepared sample');add(g,ss[0],'hasOutputVar',var);add(g,ss[1],'hasInputVar',var);dep=node(g,p+'/dep','ExperimentalDependency');add(g,dep,'producer',ss[0]);add(g,dep,'consumer',ss[1]);add(g,dep,'viaVariable',var);var2=node(g,p+'/variable2','Variable','Mock stained sample');dep2=node(g,p+'/dep2','ExperimentalDependency');add(g,dep2,'producer',ss[1]);add(g,dep2,'consumer',ss[2]);add(g,dep2,'viaVariable',var2);add(g,ss[1],'hasOutputVar',var2);add(g,ss[2],'hasInputVar',var2);req=node(g,p+'/req','Requirement','Synthetic preserve final observation stage');expr=node(g,p+'/expr','ConditionExpression');txt(g,expr,'expressionText','Preserve observation step and its action type.');add(g,req,'hasCondition',expr);add(g,req,'hasModality',B.Hard);add(g,req,'appliesTo',ss[2]);add(g,pl,'hasRequirement',req)
base=clone(g);save(base,'04_synthetic_baseline','synthetic','Structurally conforming mock graph, no scientific validity.')
h=clone(base);h.remove((q,Q.unit,U.UNITLESS));save(h,'05_missing_unit','synthetic mutation','Missing QUDT unit.',False,False)
h=clone(base);h.remove((pa,B.hasValue,q));h.remove((q,None,None));unknown(h,p+'/unresolved',pa,'Mock parameter missing');save(h,'06_missing_value','synthetic mutation','Missing value permitted in draft, blocked by ready.',True,False)
h=clone(base);add(h,ss[2],'directlyPrecedes',ss[0]);save(h,'07_cycle','synthetic mutation','Direct precedence cycle.',False,False)
h=clone(base);ctx=node(h,p+'/ctx','ExperimentalContext','Mock context');c=node(h,p+'/claim','ScientificAssertion','Unsupported synthetic claim');add(h,c,'hasOrigin',B.Extracted);ev=node(h,p+'/ev','EvidenceRecord','Evidence placeholder');add(h,c,'hasEvidence',ev);rec=node(h,p+'/rec','ExperimentalRecommendation');add(h,rec,'appliesIn',ctx);add(h,rec,'recommends',pa);add(h,rec,'supportedBy',c);save(h,'08_missing_provenance','synthetic mutation','Claim lacks exact source passage.',False,False)
# Repair request: modify dimensionless mock value 7 -> 9, preserve all other triples. No autonomous agent.
def canonical(g):return '\n'.join(sorted(' '.join(t.n3() for t in row)+' .' for row in g))+'\n'
old=base.value(q,Q.numericValue);val=Literal('9.0',datatype=XSD.decimal);oldtr=(q,Q.numericValue,old);newtr=(q,Q.numericValue,val);assert oldtr in base
patch={'base_sha256':hashlib.sha256(canonical(base).encode()).hexdigest(),'remove':[list(map(lambda x:x.n3(),oldtr))],'add':[list(map(lambda x:x.n3(),newtr))],'scope_parameter':str(pa),'note':'Synthetic dimensionless test only; snapshot identity retained in patch target; separate immutable v2 graph remaps plan-local IRIs.'}
(ROOT/'metadata'/'repair_patch.json').write_text(json.dumps(patch,indent=2))
patched=clone(base);patched.remove(oldtr);patched.add(newtr)
# New graph version: remap all T01 identifiers; preserve external vocab.
def remap(t):return URIRef(str(t).replace(str(E)+'T01/',str(E)+'T02/',1)) if isinstance(t,URIRef) and str(t).startswith(str(E)+'T01/') else t
v2=new()
for row in patched:v2.add(tuple(remap(x) for x in row))
pl2=remap(pl);v2.set((pl2,B.versionIdentifier,Literal('v2',datatype=XSD.string)));add(v2,pl2,PROV.wasRevisionOf,pl);save(v2,'09_revised_plan','synthetic revision','Explicit v2 snapshot after one tested value change.')
h=clone(base);h+=v2;request=node(h,'R01/request','AdaptationRequest','Mock user request: change test value from 7 to 9');txt(h,request,'rationale','Synthetic test, not a scientific instruction.');add(h,request,'about',pa);cand=node(h,'R01/candidate','RepairCandidate','Candidate change');add(h,cand,'targetsVersion',pl);add(h,cand,PROV.wasDerivedFrom,request);scope=node(h,'R01/scope','RepairScope');add(h,scope,'allowsEditOf',pa);add(h,cand,'hasScope',scope);art=node(h,'R01/patch','PatchArtifact');txt(h,art,'baseDigest',patch['base_sha256']);txt(h,art,'patchText',json.dumps(patch,sort_keys=True));add(h,cand,'hasPatch',art);why=node(h,'R01/justification','RepairJustification');txt(h,why,'rationale','Apply synthetic user request while preserving other graph content.');add(h,cand,'hasJustification',why);impact=node(h,'R01/impact','ImpactAssessment');add(h,impact,'potentiallyAffects',ss[2]);add(h,cand,'hasImpact',impact);commit=node(h,'R01/commit','ProtectedCommitment');add(h,commit,'hasProtectedElement',ss[2]);pres=node(h,'R01/preservation','PreservationRequirement');add(h,pres,'protects',commit);add(h,cand,'hasPreservationRequirement',pres);out=node(h,'R01/outcome','RepairOutcome');add(h,out,'evaluatesCandidate',cand);add(h,out,'candidateRevision',pl2);txt(h,out,'outcomeStatus','Synthetic graph delta checked; no scientific approval');save(h,'10_repair_record','synthetic repair','Base, candidate, scope, patch, impact, preservation and revision record.')
wrong=clone(h);wrong.remove((scope,B.allowsEditOf,pa));add(wrong,scope,'allowsEditOf',remap(pa));save(wrong,'11_wrong_scope','synthetic mutation','Scope incorrectly points to revised plan rather than base.',False,False)
# execution trace separated from actual physical experiment.
h=clone(v2);run=node(h,'RUN01/run','RunRecord','SIMULATED execution record');add(h,run,'implementsVersion',pl2)
for i,st in enumerate(ss):
 st=remap(st);status=node(h,f'RUN01/status{i}','StepExecutionStatus');add(h,status,'aboutStep',st);add(h,status,'hasExecutionStatus',B.Skipped if i==2 else B.Performed);add(h,run,'hasStepStatus',status)
 if i<2:
  act=node(h,f'RUN01/activity{i}','RunActivity','Simulated action, not performed in real laboratory');add(h,act,P.correspondsToStep,st);add(h,run,'hasActivity',act)
 else:
  dev=node(h,'RUN01/deviation','ExecutionDeviation','Synthetic skipped observation');add(h,status,'recordsDeviation',dev)
save(h,'12_simulated_execution','synthetic execution','Two mock performed statuses, one skipped; no measured biological outcome.')
# Correction of injected missing-unit defect; not a biological repair.
bad=Graph().parse(ROOT/'graphs/05_missing_unit.ttl');delta=(q,Q.unit,U.UNITLESS);assert delta not in bad; repaired=clone(bad);repaired.add(delta);assert set(repaired)==set(base)
patch2={'base_sha256':hashlib.sha256(canonical(bad).encode()).hexdigest(),'remove':[],'add':[[x.n3() for x in delta]],'scope_parameter':str(pa),'note':'Repair synthetic missing-unit defect using known fixture ground truth; not inference from a real protocol.'}
(ROOT/'metadata'/'unit_repair_patch.json').write_text(json.dumps(patch2,indent=2))
def remap3(x):return URIRef(str(x).replace(str(E)+'T01/',str(E)+'T03/',1)) if isinstance(x,URIRef) and str(x).startswith(str(E)+'T01/') else x
corrected=new()
for row in repaired:corrected.add(tuple(remap3(x) for x in row))
pl3=remap3(pl);corrected.set((pl3,B.versionIdentifier,Literal('corrected-v2',datatype=XSD.string)));add(corrected,pl3,PROV.wasRevisionOf,pl)
save(corrected,'13_corrected_unit','synthetic correction','Restored missing unit from fixture ground truth; separate revision graph.')
for file,rows in [('source_register.csv',registry),('claim_mapping.csv',mappings)]:
 with (ROOT/'metadata'/file).open('w',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
(ROOT/'metadata'/'manifest.json').write_text(json.dumps(manifest,indent=2))
print('Built',len(manifest),'graphs',sum(i['triples'] for i in manifest),'triples across separate fixtures')

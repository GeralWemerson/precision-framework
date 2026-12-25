"""Operational declarations and gates. No substantive academic adjudication."""
from __future__ import annotations
from copy import deepcopy
from human import canonical
import hashlib

PHASES = ['gating','phase-1','phase-2','phase-3','phase-4','phase-5','phase-6']
COMPETENCE={'textual-adjudication':'phase-1','linguistic-adjudication':'phase-2','rhetorical-adjudication':'phase-3','intertextual-adjudication':'phase-4','integration':'phase-5','audit-review':'phase-6','scope-description':'gating'}
REGISTRY = {'source':'sources','evidence':'evidence','candidate':'candidates',
            'issue':'issues','decision':'decisions','claim':'claims',
            'coverage':'academic-coverage','question':'questions',
            'unit':'recovered-units','proposal':'proposals','publication':'publications',
            'recovery-batch':'recovery-batches'}
CURRENT = {'active','qualified','adopted'}

def digest(value):
    from operation_memo import sha256
    return sha256(canonical(value))
def foundation_digest(bundle,key):
    meta={k:v for k,v in bundle['controls'].get(key,{}).items() if k not in {'pending_review','reevaluation','record_hash','target'}}
    if key.startswith('question:'):
        meta['coverage_hashes']={c['id']:digest(c) for c in bundle['registries']['academic-coverage'] if 'question:'+c['question_id']==key}
    return digest({'record':objects(bundle).get(key),'declarations':meta})
def require(condition, message):
    if not condition: raise ValueError(message)
def text(value): return isinstance(value,str) and bool(value.strip())

def objects(bundle):
    return {f'{kind}:{r["id"]}':r for kind, reg in REGISTRY.items() for r in bundle['registries'][reg]}

def dependency_ref(ref, all_objects):
    if ':' in ref:
        require(ref in all_objects,'Candidate dependent unavailable: '+ref)
        return ref
    matches=[k for k in all_objects if k.split(':',1)[1]==ref]
    require(len(matches)==1,'Candidate dependent must have an unambiguous typed identity: '+ref)
    return matches[0]

def current_record(key, record):
    return record.get('status') in ({'current'} if key.startswith('publication:') else CURRENT)

def references(key, record, all_objects):
    kind=key.split(':',1)[0]; out=[]
    fields={'decision':[('basis_evidence_ids','evidence'),('depends_on_decision_ids','decision'),('alternative_decision_ids','decision')],
            'claim':[('supporting_evidence_ids','evidence'),('contrary_evidence_ids','evidence'),('depends_on_decision_ids','decision')],
            'evidence':[('source_id','source'),('candidate_ids','candidate'),('question_id','question')],
            'candidate':[('source_evidence_ids','evidence'),('residual_reading_ids',None)],
            'issue':[('evidence_ids','evidence'),('decision_id','decision'),('blocks_claim_ids','claim')],
            'publication':[('claim_ids','claim'),('decision_ids','decision')],
            'question':[('coverage_ids','coverage')],
            'unit':[('evidence_id','evidence'),('candidate_ids','candidate')],
            'proposal':[('evidence_ids','evidence')],
            'recovery-batch':[('source_ids','source')]}
    for field, typ in fields.get(kind,[]):
        if typ is None: continue
        values=record.get(field,[])
        if values is None: continue
        if isinstance(values,str): values=[values]
        out += [f'{typ}:{v}' for v in values]
    if kind=='decision': out += [f'claim:{c}' for c in record.get('downstream_claim_ids',[])]
    if kind=='candidate': out += [dependency_ref(r,all_objects) for r in record.get('downstream_dependency_ids',[])]
    if kind=='coverage':
        for part in record.get('source_families',[])+record.get('positions',[])+list(record.get('snowballing',{}).values())+[record.get('adversarial_search',{})]:
            out += [f'source:{s}' for s in part.get('source_ids',[])+part.get('representative_source_ids',[])]
            out += [f'evidence:{e}' for e in part.get('evidence_ids',[])]
    return out

def dependency_graph(bundle):
    # Review obligations include declared alternatives. This graph is not a
    # positive-foundation proof: provenance and restrictions traverse only the
    # foundation fields appropriate to each record, not alternative decisions.
    all_objects=objects(bundle); graph={k:set() for k in all_objects}
    for key, record in all_objects.items():
        kind=key.split(':',1)[0]
        if kind in {'claim','decision','publication'}:
            for upstream in references(key,record,all_objects):
                if upstream in graph and (not upstream.startswith('claim:') or kind=='publication'):
                    graph[upstream].add(key)
            for use in bundle['controls'].get(key,{}).get('evidence_uses',[]):
                for mid in use.get('mediator_evidence_ids',[]):
                    if 'evidence:'+mid in graph: graph['evidence:'+mid].add(key)
        if kind=='decision':
            for cid in record.get('downstream_claim_ids',[]): graph[key].add('claim:'+cid)
        if kind=='candidate':
            for eid in candidate_evidence_ids(record):graph['evidence:'+eid].add(key)
            for ref in record.get('downstream_dependency_ids',[]): graph[key].add(dependency_ref(ref,all_objects))
        if kind=='unit':
            for cid in record['candidate_ids']:graph[key].add('candidate:'+cid)
        if kind=='proposal':
            for eid in record['evidence_ids']:graph['evidence:'+eid].add(key)
        if kind in {'decision','claim'}:
            for pid in bundle['controls'].get(key,{}).get('origin',{}).get('proposal_ids',[]):
                proposal=all_objects['proposal:'+pid]
                if proposal['status'] in {'accepted','partial','qualified','combined','alternative'} and key in proposal['result_refs']:graph['proposal:'+pid].add(key)
        if kind=='source':
            for ek, e in all_objects.items():
                if ek.startswith('evidence:') and e.get('source_id')==record['id']: graph[key].add(ek)
        if kind=='issue':
            for cid in record.get('blocks_claim_ids',[]): graph[key].add('claim:'+cid)
            if record.get('decision_id'):graph[key].add('decision:'+record['decision_id'])
        if kind=='question':
            for ek,e in all_objects.items():
                if ek.startswith('evidence:') and e['question_id']==record['id']: graph[key].add(ek)
        if kind=='coverage' and 'question:'+record['question_id'] in graph:
            graph['question:'+record['question_id']].add(key)
            graph[key].add('question:'+record['question_id'])
    return graph

def candidate_evidence_ids(record):
    return set(record['source_evidence_ids']) | {eid for reading in record['observed_readings'] for eid in reading.get('attestation_evidence_ids',[])}

def review_targets(bundle,roots):
    """Declared targets plus registered dependent obligations, never semantic guesses."""
    graph=dependency_graph(bundle); selected=set(roots)
    while True:
        prior=set(selected)
        for key in prior: selected.update(graph.get(key,set()))
        for issue in bundle['registries']['issues']:
            if any('claim:'+cid in selected for cid in issue.get('blocks_claim_ids',[])): selected.add('issue:'+issue['id'])
        for unit in bundle['registries']['recovered-units']:
            if any('candidate:'+cid in selected for cid in unit['candidate_ids']): selected.add('unit:'+unit['id'])
        if selected==prior: return sorted(selected)

def propagate_reviews(before, after, explicitly_reevaluated):
    old=objects(before); new=objects(after); controls=after['controls']
    graph=dependency_graph(before)
    for k,v in dependency_graph(after).items(): graph.setdefault(k,set()).update(v)
    changed=[k for k in new if k.split(':')[0] in {'source','evidence','candidate','unit','proposal','decision','claim','issue','question','coverage'} and (k not in old or foundation_digest(before,k)!=foundation_digest(after,k))]
    for cov in bundle_coverage_changes(before,after):
        changed.append('question:'+cov)
    for upstream in changed:
        seen={upstream}; queue=list(graph.get(upstream,[]))
        while queue:
            target=queue.pop()
            if target in seen: continue
            seen.add(target); queue.extend(graph.get(target,[]))
            if target in old and target in new and target.split(':')[0] in {'decision','claim','publication'}:
                control=controls.setdefault(target,{'target':target,'record_hash':digest(new[target])})
                control.setdefault('pending_review',{})[upstream]=foundation_digest(after,upstream)
    validated=set()
    for target in explicitly_reevaluated:
        control=controls[target]; pending=control.get('pending_review',{})
        if not pending: continue
        review=control.get('reevaluation',{})
        require(text(review.get('reason')) and review.get('outcome') in {'maintain','reformulate','qualify','withdraw'}, f'{target}: traceable reevaluation required')
        require(review.get('against')==pending, f'{target}: reevaluation must bind all current affected grounds')
        record=new[target]
        if review['outcome']=='withdraw': require(record.get('status') in {'withdrawn','superseded','historical'},f'{target}: withdrawal must produce noncurrent state')
        if review['outcome']=='qualify': require(record.get('status') in {'qualified','indeterminate'} and bool(control.get('restrictions')),f'{target}: qualification must produce restricted state')
        control['pending_review']={}
        validated.add(target)
    return validated

def all_restrictions(bundle,key,seen=None):
    return _all_restrictions(bundle,key,seen,objects(bundle))

def _all_restrictions(bundle,key,seen,all_objects):
    seen=set() if seen is None else seen
    if key in seen: return set()
    seen.add(key); r=all_objects[key]; c=bundle['controls'].get(key,{})
    out=set(c.get('restrictions',[]))
    out.update(r.get('disposition',{}).get('restrictions',[]))
    if c.get('scope')=='preliminary': out.add('Preliminary result: reserved substantive adjudication remains uncompleted')
    for use in c.get('evidence_uses',[]): out.update(use.get('limitations',[]))
    evidence_ids=set(r.get('basis_evidence_ids',[])+r.get('supporting_evidence_ids',[])+r.get('contrary_evidence_ids',[]))
    for use in c.get('evidence_uses',[]): evidence_ids.update(use.get('mediator_evidence_ids',[]))
    for eid in evidence_ids:
        e=all_objects['evidence:'+eid]; q=all_objects['question:'+e['question_id']]
        out.update(q.get('disposition',{}).get('restrictions',[]))
        for cov in bundle['registries']['academic-coverage']:
            if cov['question_id']==q['id']: out.update(cov.get('restrictions',[])); out.update(cov.get('disposition',{}).get('restrictions',[]))
    for did in r.get('depends_on_decision_ids',[]): out.update(_all_restrictions(bundle,'decision:'+did,seen,all_objects))
    # Only declared antecedents carry these consequences. A shared capture or
    # an alternative reference does not establish adhesion to its reading.
    if key.startswith(('decision:','claim:','publication:')):
        for candidate in bundle['registries']['candidates']:
            if key in {dependency_ref(ref,all_objects) for ref in candidate.get('downstream_dependency_ids',[])}:out.update(_all_restrictions(bundle,'candidate:'+candidate['id'],seen,all_objects))
    if key.startswith('candidate:'):
        for unit in bundle['registries']['recovered-units']:
            if r['id'] in unit['candidate_ids']:out.update(_all_restrictions(bundle,'unit:'+unit['id'],seen,all_objects))
    if key.startswith('decision:'):
        for issue in bundle['registries']['issues']:
            if issue.get('decision_id')==r['id']:out.update(_all_restrictions(bundle,'issue:'+issue['id'],seen,all_objects))
    if key.startswith('claim:'):
        for issue in bundle['registries']['issues']:
            if r['id'] in issue.get('blocks_claim_ids',[]):out.update(_all_restrictions(bundle,'issue:'+issue['id'],seen,all_objects))
    if key.startswith('publication:'):
        for ref in references(key,r,all_objects):out.update(_all_restrictions(bundle,ref,seen,all_objects))
    return out

def bundle_coverage_changes(before,after):
    old={c['id']:c for c in before['registries']['academic-coverage']}
    return {c['question_id'] for c in after['registries']['academic-coverage'] if c['id'] in old and old[c['id']]!=c}

def competent(meta,state,key):
    purpose=meta.get('purpose')
    require(purpose in {'adjudication','revision','integration','description','diagnostic'},f'{key}: current conclusion procedure purpose required')
    if purpose in {'description','diagnostic'}:
        require(meta.get('scope')=='preliminary',f'{key}: preliminary purpose must preserve scope')
    else:
        require(meta.get('procedure_kind') in COMPETENCE and COMPETENCE[meta['procedure_kind']]==state['phase'],f'{key}: declared procedure competence incompatible with phase')

def disposition(obj, label, allow_transport=True):
    require(isinstance(obj,dict) and text(obj.get('reason')),f'{label}: grounded individual disposition required')
    require(obj.get('kind') in {'resolved','calibrated','transport','adjudicated','waived','indeterminate','limited','low-risk','represented','consolidated','duplicate','non-pertinent'},f'{label}: invalid disposition')
    if obj['kind'] in {'transport','calibrated','indeterminate','limited'}:
        require(bool(obj.get('restrictions')),f'{label}: limitation consequences required')
    if obj['kind']=='transport':
        require(allow_transport and obj.get('responsible_phase') in PHASES,f'{label}: responsible transport phase required')

def check_meta(key, record, meta, bundle):
    require(meta.get('record_hash')==digest(record),f'{key}: operational control not bound to content')
    if key.startswith(('decision:','claim:')):
        require(text(meta.get('object_ref')),f'{key}: focal object required')
        origin=meta.get('origin',{})
        require(origin.get('kind') in {'primary','auxiliary'} and text(origin.get('producer')),f'{key}: attributable origin required')
        if origin['kind']=='auxiliary':
            require(bool(origin.get('proposal_ids')),f'{key}: auxiliary proposal reference required')
            require(origin.get('disposition') in {'accepted','partial','qualified','combined','alternative'},f'{key}: principal incorporation disposition required')
            require(text(origin.get('reason')),f'{key}: incorporation grounds required')
            proposals={p['id']:p for p in bundle['registries']['proposals']}
            for pid in origin['proposal_ids']:
                require(pid in proposals,f'{key}: proposal unavailable: {pid}')
                require(text(proposals[pid].get('producer')) and text(proposals[pid].get('source_ref')),f'{key}: proposal producer/source unavailable')
                require(proposals[pid]['status'] in {'accepted','partial','qualified','combined','alternative'} and key in proposals[pid]['result_refs'],f'{key}: principal proposal disposition/result linkage missing')
                require(proposals[pid]['source_ref'] in bundle['artifacts'],f'{key}: auxiliary handoff unavailable')

def check_provenance(key, bundle, stack=None):
    # Public entry always starts fresh, including when the caller reuses/mutates
    # the same Python bundle object. Only successful immutable DAG nodes are
    # reused during this invocation. Failures and partial traversals are not.
    return _check_provenance(key,bundle,stack,_provenance_context(bundle))

def _provenance_context(bundle):
    return (objects(bundle),set())

def _check_provenance(key,bundle,stack,proof):
    all_objects,valid=proof; control=bundle['controls'].get(key,{})
    record=all_objects[key]; stack=set() if stack is None else set(stack)
    require(key not in stack,f'{key}: cyclic unsupported foundation'); stack.add(key)
    if key in valid: return
    require(not control.get('pending_review'),f'{key}: review pending')
    if key.startswith('decision:'): require(record['status']=='adopted',f'{key}: foundation decision not adopted')
    else: require(record['status'] in {'active','qualified'},f'{key}: claim not current')
    ev_ids=record.get('basis_evidence_ids',[]) if key.startswith('decision:') else record.get('supporting_evidence_ids',[])
    ds=record.get('depends_on_decision_ids',[])
    require(ev_ids or ds,f'{key}: material foundation empty')
    ev_ids=list(dict.fromkeys(ev_ids+record.get('contrary_evidence_ids',[])))
    uses={u['evidence_id']:u for u in control.get('evidence_uses',[])}
    require(set(uses)==set(ev_ids),f'{key}: evidence-use bindings incomplete')
    for eid in ev_ids:
        e=all_objects['evidence:'+eid]; source=all_objects['source:'+e['source_id']]; use=uses[eid]
        require(text(e.get('location')) and text(e.get('observation')),f'{key}: evidence location/observation unavailable')
        capture=e.get('capture',{})
        artifact=bundle['artifacts'].get(capture.get('artifact_ref'))
        require(artifact is not None and capture.get('sha256')==artifact['sha256'],f'{key}: observed source capture unavailable')
        require(use.get('object_ref')==e['object_ref'],f'{key}: evidence object binding mismatch')
        if e['object_ref']!=control.get('object_ref'):
            require(use.get('use')=='comparison' and text(use.get('reason')),f'{key}: unrelated focal evidence silently used')
        access=source['access_status']; typ=use['use']
        if access in {'metadata-only','unavailable'}:
            require(typ in {'metadata','indirect'},f'{key}: access incompatible with content use')
        if typ=='indirect':
            require(bool(use.get('mediator_evidence_ids')) and text(use.get('reason')),f'{key}: indirect mediation required')
            for mid in use['mediator_evidence_ids']:
                require('evidence:'+mid in all_objects and mid!=eid,f'{key}: mediator unavailable')
                mediator=all_objects['evidence:'+mid]
                require(all_objects['source:'+mediator['source_id']]['access_status'] not in {'unavailable','metadata-only'},f'{key}: mediator not accessed')
                mc=mediator.get('capture',{}); ma=bundle['artifacts'].get(mc.get('artifact_ref'))
                require(ma is not None and mc.get('sha256')==ma['sha256'],f'{key}: mediator capture missing or corrupt')
                require(text(mediator.get('location')) and text(mediator.get('observation')),f'{key}: mediator location/observation missing')
                if mediator['object_ref']!=control.get('object_ref'): require(typ=='comparison' and text(use.get('reason')),f'{key}: unrelated mediator object')
                if all_objects['source:'+mediator['source_id']]['access_status']!='full': require(use.get('limitations'),f'{key}: mediator access limitation absent')
                if mediator['status'] in {'unconfirmed','contradicted','superseded'}: require(text(use.get('treatment')) and use.get('limitations'),f'{key}: mediator status treatment missing')
        if access!='full': require(bool(use.get('limitations')),f'{key}: access limitation not retained')
        if e['status'] in {'unconfirmed','contradicted','superseded'}:
            require(text(use.get('treatment')) and bool(use.get('limitations')),f'{key}: problematic evidence lacks explicit treatment')
    for did in ds:
        dk='decision:'+did; _check_provenance(dk,bundle,stack,proof)
        if bundle['controls'][dk].get('scope')=='preliminary':
            uses={u['decision_id']:u for u in control.get('decision_uses',[])}
            require(did in uses and uses[did]['use']=='descriptive' and text(uses[did].get('reason')),f'{key}: preliminary result cannot silently substitute for completed adjudication')
    if record.get('status')=='qualified': require(bool(control.get('restrictions')),f'{key}: qualification missing')
    valid.add(key)

def check_coverage(record, bundle):
    disposition(record.get('disposition'),'coverage '+record['id']) if record['status']!='active' else None
    for part in record['source_families']:
        require(part['status']!='not-started','coverage: source family pending')
        if part['status'] in {'searched','represented'}:
            require(part.get('source_ids') or text(part.get('notes')),'coverage: family search trace required')
        else: require(text(part.get('notes')),'coverage: family exception grounds required')
    for p in record['positions']:
        if p['materiality'] in {'material','uncertain'}:
            require(p['coverage_status']!='discovered','coverage: material position pending')
            if p['coverage_status']=='represented':
                require(bool(p.get('representative_source_ids') or p.get('evidence_ids')),'coverage: represented position has no recoverable support')
            else: require(text(p.get('notes')),'coverage: position disposition grounds required')
    for action in list(record['snowballing'].values())+[record['adversarial_search']]:
        require(action['status']!='not-started','coverage: action pending')
        require(text(action.get('reason')),'coverage: action procedure/exception grounds required')
    require(record['saturation_status'] in {'eligible','limited'},'coverage: saturation not eligible')
    required={'met'} if record['saturation_status']=='eligible' else {'met','limited'}
    for s in ('discriminating_sufficiency','academic_coverage_sufficiency'):
        require(record[s]['status'] in required and text(record[s]['reason']),'coverage: sufficiency not grounded')
    if record['saturation_status']=='eligible': require(not record['unresolved_material_gaps'],'coverage: material gaps remain')
    else: require(bool(record.get('restrictions')),'coverage: limited closure consequences missing')

def close_search(bundle):
    state=bundle['state']; regs=bundle['registries']
    current=[q for q in regs['questions'] if q['phase']==state['phase'] and q['cycle_id']==state['search_cycle_id']]
    require(current,'search: registered question universe required')
    # Complementary cycles cannot hide a previously identified material question.
    questions=[q for q in regs['questions'] if q in current or (q['kind']=='external' and q['materiality'] in {'material','uncertain'} and PHASES.index(q['phase'])<=PHASES.index(state['phase']))]
    coverage={c['id']:c for c in regs['academic-coverage']}
    for q in questions:
        if q['materiality'] in {'material','uncertain'}:
            if q.get('disposition'):
                disposition(q['disposition'],'question '+q['id'])
            else:
                require(q['coverage_ids'],'search: material question has no coverage')
        else: disposition(q.get('disposition'),'question '+q['id'])
        # A question-level disposition does not erase obligations already mapped.
        for cid in q['coverage_ids']:
            require(cid in coverage and coverage[cid]['question_id']==q['id'],'search: question-map correspondence invalid')
            check_coverage(coverage[cid],bundle)

def close_phase(bundle,final=False,selected=None):
    state=bundle['state']; regs=bundle['registries']
    proof=_provenance_context(bundle)
    def relevant(kind,r): return selected is None or kind+':'+r['id'] in selected
    coverage={c['id']:c for c in regs['academic-coverage']}
    for q in regs['questions']:
        if not relevant('question',q) or q['kind']!='external': continue
        if q['materiality'] in {'material','uncertain'}:
            require(q.get('disposition') or q['coverage_ids'],'phase: material external question lacks treatment')
            for cid in q['coverage_ids']: check_coverage(coverage[cid],bundle)
    for issue in regs['issues']:
        if not relevant('issue',issue): continue
        require(issue['status']!='open',f'issue {issue["id"]}: material issue pending')
        disposition(issue.get('disposition'),'issue '+issue['id'])
        if issue['disposition']['kind']=='transport':
            require(PHASES.index(issue['disposition']['responsible_phase'])>PHASES.index(state['phase']), 'issue: transport stage already due')
    if state['phase']=='phase-1': require(regs['recovery-batches'],'Phase I: recovered-universe ledger required')
    if final or state['phase']!='gating':
        for batch in regs['recovery-batches']:
            actual=sorted(u['id'] for u in regs['recovered-units'] if u['batch_id']==batch['id'])
            require(actual==sorted(batch['unit_ids']),'Phase I: recovered universe cannot lose units')
        for unit in regs['recovered-units']:
            if not relevant('unit',unit): continue
            disposition(unit.get('disposition'),'unit '+unit['id'])
            if unit['disposition']['kind'] in {'represented','consolidated','duplicate'}:
                require(unit['candidate_ids'],'unit: candidate destination missing')
        for c in regs['candidates']:
            if not relevant('candidate',c): continue
            require(c['materiality_status']!='untested' and text(c.get('materiality_basis')),'candidate: materiality untested or ungrounded')
            require(c['adjudication_status'] not in {'not-started','in-progress'},'candidate: individual outcome pending')
            disposition(c.get('disposition'),'candidate '+c['id'])
            if c['materiality_status']=='low-risk-after-effect-test':
                require(text(c.get('effect_test_ref')),'candidate: effect test trace required')
    for reg in ['issues','candidates','recovered-units','questions','academic-coverage']:
        for r in regs[reg]:
            kind=next(k for k,v in REGISTRY.items() if v==reg)
            if not relevant(kind,r): continue
            d=r.get('disposition',{})
            if d.get('kind')=='transport': require(not final and PHASES.index(d['responsible_phase'])>PHASES.index(state['phase']),f'{reg}:{r["id"]}: transported obligation is due and must receive grounded reassessment')
    pending=[k for k,c in bundle['controls'].items() if (selected is None or k in selected) and c.get('pending_review') and current_record(k,objects(bundle).get(k,{}))]
    require(not pending,'phase: dependent review pending: '+', '.join(pending))
    for claim in regs['claims']:
        if not relevant('claim',claim): continue
        if claim['status'] in {'active','qualified'}: _eligible('claim:'+claim['id'],bundle,proof)
    for decision in regs['decisions']:
        if not relevant('decision',decision): continue
        if decision['status']=='adopted' and bundle['controls']['decision:'+decision['id']].get('purpose') in {'adjudication','revision','integration'}:
            _eligible('decision:'+decision['id'],bundle,proof)

def eligible(key,bundle):
    return _eligible(key,bundle,_provenance_context(bundle))

def _eligible(key,bundle,proof):
    if key.startswith(('claim:','decision:')): _check_provenance(key,bundle,None,proof)
    for issue in bundle['registries']['issues']:
        if key in ['claim:'+i for i in issue.get('blocks_claim_ids',[])]:
            require(issue['status']!='open' and issue.get('disposition'),f'{key}: blocked by material issue')
            if issue['disposition']['kind'] in {'transport','calibrated','indeterminate','limited'}:
                c=bundle['controls'].get(key,{})
                require(set(issue['disposition']['restrictions']) <= set(c.get('restrictions',[])),f'{key}: disposed issue restrictions absent')

def validate_relations(bundle):
    all_objects=objects(bundle)
    for key,record in all_objects.items():
        if key.startswith('question:') and record['kind']=='context':
            require(record['materiality']=='non-material',f'{key}: contextual question cannot hide a material obligation')
            disposition(record.get('disposition'),key)
        for ref in references(key,record,all_objects): require(ref in all_objects,f'{key}: missing reference {ref}')
        if key in bundle['controls']: check_meta(key,record,bundle['controls'][key],bundle)
        if key.startswith(('decision:','claim:')):
            require(key in bundle['controls'],f'{key}: operational declaration missing')
        if key.startswith('candidate:'):
            readings={r['reading_id'] for r in record['observed_readings']}
            require(not record.get('preferred_reading_id') or record['preferred_reading_id'] in readings,f'{key}: preferred reading unobserved')
            for r in record['observed_readings']:
                for eid in r.get('attestation_evidence_ids',[]): require('evidence:'+eid in all_objects,f'{key}: attestation missing')
            require(any(record['id'] in u['candidate_ids'] for u in bundle['registries']['recovered-units']),f'{key}: candidate not reconciled to captured recovered universe')
            require(not (record['materiality_status']=='material' and record['adjudication_status']=='not-required'),f'{key}: material candidate cannot declare adjudication not-required; retain a grounded material outcome or effect-based materiality reassessment')
        if key.startswith('issue:') and record['status']!='open': disposition(record.get('disposition'),key)
        if key.startswith('question:') and record['status']!='open': disposition(record.get('disposition'),key)
        if key.startswith('coverage:') and record['status']!='active': disposition(record.get('disposition'),key)
        if key.startswith('unit:'):
            batches={b['id']:b for b in bundle['registries']['recovery-batches']}
            require(record['batch_id'] in batches and record['id'] in batches[record['batch_id']]['unit_ids'],f'{key}: recovered unit outside captured universe')
        if key.startswith('coverage:'):
            require('question:'+record['question_id'] in all_objects,f'{key}: material question unavailable')
            q=all_objects['question:'+record['question_id']]
            require(record['id'] in q['coverage_ids'] and record['phase']==q['phase'],f'{key}: question-map correspondence invalid')
        if record.get('disposition'):
            for field,kind in [('evidence_ids','evidence'),('decision_ids','decision')]:
                for rid in record['disposition'].get(field,[]): require(kind+':'+rid in all_objects,f'{key}: disposition foundation missing')
        if key.startswith('candidate:') and record.get('effect_test_ref'): require(record['effect_test_ref'] in bundle['artifacts'],f'{key}: effect test unavailable')
    for key,c in bundle['controls'].items(): require(key in all_objects,f'orphan control: {key}')
    for proposal in bundle['registries']['proposals']:
        if proposal['status']!='pending':
            require(text(proposal.get('reason')),'proposal: primary disposition reason missing')
            for result in proposal.get('result_refs',[]): require(result in all_objects,'proposal: canonical incorporation result missing')
    for batch in bundle['registries']['recovery-batches']:
        require(batch['artifact_ref'] in bundle['artifacts'],'recovery: preselection inventory unavailable')
        import base64,json
        inventory=json.loads(base64.b64decode(bundle['artifacts'][batch['artifact_ref']]['content']))
        require(inventory=={'unit_ids':batch['unit_ids']},'recovery: captured universe differs from declared inventory')
        require(len(batch['unit_ids'])==len(set(batch['unit_ids'])),'recovery: duplicate universe identity')
        for uid in batch['unit_ids']:
            require('unit:'+uid in all_objects,'recovery: unit missing from immutable recovered universe')
            require(all_objects['unit:'+uid]['batch_id']==batch['id'],'recovery: unit inventory/batch correspondence mismatch')

def maintenance_competence(before,key,prior,record,meta):
    """Maintain existing scoped dependents without new future-phase adjudication."""
    state=before['state'];rid=state['current_review_id']
    if not rid or not prior or key.split(':')[0] not in {'decision','claim'}:return state
    phase=prior.get('phase',prior.get('phase_origin'));pending=before['controls'].get(key,{}).get('pending_review',{})
    review=next(r for r in before['registries']['reviews'] if r['id']==rid)
    reevaluation=meta.get('reevaluation',{})
    if (phase not in PHASES or PHASES.index(phase)<=PHASES.index(state['phase']) or key not in review['effective_targets'] or not pending or record!=prior or not current_record(key,prior) or reevaluation.get('outcome')!='maintain'):return state
    require(reevaluation.get('against')==pending and text(reevaluation.get('reason')),f'{key}: scoped maintenance must bind every pending ground')
    excluded={'target','record_hash','pending_review','reevaluation','cycle_id'}
    declarations=lambda c:{k:v for k,v in c.items() if k not in excluded}
    require(declarations(meta)==declarations(before['controls'][key]),f'{key}: scoped maintenance cannot replace prior competence, procedure or positive foundation')
    return dict(state,phase=phase)

def enforce_mutation(before,after,changes,context):
    state=before['state']; new_objects=objects(after); old=objects(before)
    require(context['actor']=='primary','Only principal canonical integration permitted')
    if state['status']=='paused': require(context['event'] in {'RESUME','snapshot','checkpoint'},'Run paused')
    if state['status']=='complete':
        require(context['event'] in {'snapshot','checkpoint','BEGIN_REVIEW','ADOPT_CONTRACT'},'Complete run requires explicitly initiated substantive review')
    for key in changes:
        if key not in new_objects: continue
        r=new_objects[key]; prior=old.get(key); meta=after['controls'].get(key,{})
        competence_state=maintenance_competence(before,key,prior,r,meta)
        oldpending=before['controls'].get(key,{}).get('pending_review',{})
        require(meta.get('pending_review',{})==oldpending,f'{key}: pending review bindings are runtime-owned')
        # The declared operation, not its storage class, determines reserved
        # competence. Diagnostic materiality/effect tests remain available in search.
        candidate_adoption=key.startswith('candidate:') and (r.get('adjudication_status')=='adjudicated' or r.get('disposition',{}).get('kind')=='adjudicated')
        issue_adoption=key.startswith('issue:') and (r['status']=='adjudicated' or r.get('disposition',{}).get('kind')=='adjudicated')
        declared_adoption=meta.get('purpose') in {'adjudication','revision','integration'} and meta.get('scope')!='preliminary'
        if key.startswith(('decision:','claim:','publication:')):
            declared_adoption=declared_adoption and current_record(key,r)
        if (candidate_adoption or issue_adoption or declared_adoption) and (prior!=r or before['controls'].get(key)!=meta):
            require(state['mode'] in {'synthesis','audit'},f'{key}: substantive adoption forbidden before synthesis authorization')
            require(meta.get('cycle_id')==state['search_cycle_id'],f'{key}: substantive procedure search cycle mismatch')
            require(meta.get('procedure_phase')==competence_state['phase'] and meta.get('procedure_ref') in after['artifacts'],f'{key}: completed procedure unavailable or belongs to another phase')
            competent(meta,competence_state,key)
            if candidate_adoption:
                require(meta.get('purpose') in {'adjudication','revision'} and meta.get('procedure_kind')=='textual-adjudication',f'{key}: candidate textual adoption must declare its substantive procedure')
            if issue_adoption:require(meta.get('purpose') in {'adjudication','revision'} and meta.get('scope')!='preliminary',f'{key}: issue adjudication must declare its substantive procedure')
        if key.startswith('publication:') and r['status']=='current':
            require(state['mode'] in {'synthesis','audit'},f'{key}: current publication requires synthesis/audit')
        if key.startswith('claim:') and r['status'] in {'active','qualified'}:
            require(state['mode'] in {'synthesis','audit'},f'{key}: new current conclusion forbidden before synthesis authorization')
            require(meta.get('cycle_id')==state['search_cycle_id'],f'{key}: conclusion search cycle mismatch')
            require(meta.get('procedure_phase')==competence_state['phase'],f'{key}: conclusion procedure belongs to another phase')
            require(meta.get('procedure_ref') in after['artifacts'],f'{key}: conclusion procedure unavailable')
            competent(meta,competence_state,key)
        if key.startswith('decision:') and r['status']=='adopted' and (prior!=r or before['controls'].get(key)!=meta):
            require(state['mode'] in {'synthesis','audit'},f'{key}: new adoption forbidden before synthesis authorization')
            require(r['phase']==competence_state['phase'],f'{key}: future phase label does not authorize adoption')
            purpose=meta.get('purpose'); procedure=meta.get('procedure_phase')
            require(purpose in {'adjudication','integration','revision','description','diagnostic'},f'{key}: adoption purpose undeclared')
            if purpose in {'adjudication','revision'}:
                require(procedure==competence_state['phase'],f'{key}: substantive procedure belongs to another phase')
                require(meta.get('procedure_ref') in after['artifacts'],f'{key}: completed substantive procedure reference unavailable')
                competent(meta,competence_state,key)
                required_kind={'textual-adjudication':'textual-adjudication','lexical':'linguistic-adjudication','syntactic':'linguistic-adjudication','morphological':'linguistic-adjudication','rhetorical':'rhetorical-adjudication','intertextual':'intertextual-adjudication'}
                if r['decision_type'] in required_kind: require(meta['procedure_kind']==required_kind[r['decision_type']],f'{key}: adjudication procedure does not match declared purpose')
            elif purpose=='integration':
                require(competence_state['phase']=='phase-5' and r.get('depends_on_decision_ids'),f'{key}: integration must bind prior adopted results in Phase V')
            else:
                require(meta.get('scope')=='preliminary' and r['decision_type']!='textual-adjudication',f'{key}: reserved adjudication cannot be renamed preliminary')
            require(meta.get('cycle_id')==state['search_cycle_id'],f'{key}: adoption search cycle mismatch')
        if key.startswith('question:') and prior and prior['materiality'] in {'material','uncertain'} and r['materiality']=='non-material':
            disposition(r.get('disposition'),key)
        if key.startswith('question:') and prior:
            require(prior['phase']==r['phase'] and prior['cycle_id']==r['cycle_id'] and prior['kind']==r['kind'],f'{key}: material obligation phase/cycle/kind identity immutable')
            require(set(prior['coverage_ids'])<=set(r['coverage_ids']),f'{key}: identified coverage obligations cannot disappear')
        if key.startswith('question:') and not prior:
            if r['kind']=='external': require(state['mode']=='search' and r['phase']==state['phase'] and r['cycle_id']==state['search_cycle_id'],f'{key}: external question must enter current search universe')
            else: require(r['materiality']=='non-material' and r.get('disposition'),f'{key}: contextual question needs explicit nonmaterial disposition')
        if key.startswith('coverage:') and prior:
            require(prior['question_id']==r['question_id'] and prior['phase']==r['phase'],f'{key}: coverage obligation identity immutable')
            positions={p['position_id']:p for p in r['positions']}
            for p in prior['positions']:
                require(p['position_id'] in positions,f'{key}: known position cannot silently disappear')
                if p['materiality'] in {'material','uncertain'} and positions[p['position_id']]['materiality']=='non-material': require(text(positions[p['position_id']].get('notes')),f'{key}: material position downgrade grounds required')
            require({f['family'] for f in prior['source_families']}<={f['family'] for f in r['source_families']},f'{key}: known source family cannot silently disappear')
        if key.startswith('issue:') and prior and set(prior.get('blocks_claim_ids',[]))-set(r.get('blocks_claim_ids',[])):
            disposition(r.get('disposition'),key)
        if prior and prior.get('disposition',{}).get('kind')=='transport' and prior['disposition']!=r.get('disposition'):
            d=r.get('disposition',{})
            require(d.get('reassessment_ref') in after['artifacts'] and d.get('reason')!=prior['disposition']['reason'],f'{key}: transported obligation requires traceable new reassessment')
        if key.startswith('proposal:') and prior:
            used=any(r['id'] in c.get('origin',{}).get('proposal_ids',[]) for c in before['controls'].values())
            require(not used or r==prior,f'{key}: incorporated proposal is immutable; create an explicitly new proposal identity')
        if key.startswith('unit:') and prior:
            for f in ['batch_id','evidence_id','object_ref','location']:
                require(prior[f]==r[f],f'{key}: recovered unit identity immutable')
        if key.startswith('decision:') and r.get('supersedes'):
            oldkey='decision:'+r['supersedes']; require(oldkey in new_objects,f'{key}: superseded decision missing')
            require(new_objects[oldkey]['status']=='superseded',f'{key}: replacement must explicitly supersede predecessor in same batch')
    for batch in before['registries']['recovery-batches']:
        candidate=next((x for x in after['registries']['recovery-batches'] if x['id']==batch['id']),None)
        require(candidate==batch,'Recovered preselection universe immutable')
    reevaluated={k for k in changes if after['controls'].get(k,{}).get('reevaluation')}
    context['validated_reevaluations']=propagate_reviews(before,after,reevaluated)
    # Declaration-only changes must also be versioned and cannot erase pending review.
    for k,c in before['controls'].items():
        if c.get('pending_review') and k not in reevaluated:
            require(all(x in after['controls'].get(k,{}).get('pending_review',{}) for x in c['pending_review']),f'{k}: pending review cannot disappear by relabeling')
    validate_relations(after)

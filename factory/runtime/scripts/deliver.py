#!/usr/bin/env python3
"""Resolve an eligible current publication; retained historical bytes are not current."""
import argparse
import json
from cli import run_call,locations
import engine

def main():
    p=argparse.ArgumentParser(); p.add_argument('--run'); p.add_argument('--publication',required=True)
    args=p.parse_args(); root,run=locations(args)
    with engine.locked(run):
        b=engine.load_current(root,run); engine.validate_publications(b,run)
        record=next((r for r in b['registries']['publications'] if r['id']==args.publication),None)
        engine.policy.require(record is not None and record['status']=='current','Publication is not current')
        engine.policy.require(not b['controls'].get('publication:'+record['id'],{}).get('pending_review'),'Publication requires traceable reevaluation')
        print(json.dumps({'status':'eligible-current-publication','artifact':str(engine.safe_path(run,record['artifact_ref'])),'sha256':record['sha256'],
            'canonical_revision':b['state']['revision'],'origin_revision':record['origin_revision'],'restrictions':record['restrictions']},ensure_ascii=True))

if __name__=='__main__': run_call(main)

#!/usr/bin/env python3
import argparse,json,sys
sys.dont_write_bytecode=True
from cli import run_call
from installation import inspect_package,selected_root
def main():
    argparse.ArgumentParser(description='Read-only verification of the exact frozen candidate and supported interpreter').parse_args()
    identity=inspect_package(selected_root())
    print(json.dumps({'status':'installation-verified','candidate_id':identity['candidate_id'],'version':identity['version'],
        'profile_id':identity['profile_id'],'files':len(identity['files']),'scope':'Software identity only; resume validates a run'},ensure_ascii=True))
if __name__=='__main__':run_call(main)

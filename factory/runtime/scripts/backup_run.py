#!/usr/bin/env python3
import argparse,json,sys
from pathlib import Path
sys.dont_write_bytecode=True
from cli import run_call,locations
from backup_restore import backup
def main():
    p=argparse.ArgumentParser(description='Private quiescent canonical backup; keep frozen software separately')
    p.add_argument('--run');p.add_argument('--output',type=Path,required=True);args=p.parse_args();root,run=locations(args)
    print(json.dumps(backup(root,run,args.output.resolve()),ensure_ascii=True))
if __name__=='__main__':run_call(main)

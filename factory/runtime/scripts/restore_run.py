#!/usr/bin/env python3
import argparse,json,sys
from pathlib import Path
sys.dont_write_bytecode=True
from cli import run_call,locations
from backup_restore import restore
def main():
    p=argparse.ArgumentParser(description='Restore a complete trusted backup into an empty run; never overwrite canonical revisions')
    p.add_argument('--run',required=True);p.add_argument('--backup',type=Path,required=True)
    args=p.parse_args();root,run=locations(args)
    print(json.dumps(restore(root,run,args.backup.resolve()),ensure_ascii=True))
if __name__=='__main__':run_call(main)

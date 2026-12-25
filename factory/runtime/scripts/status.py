#!/usr/bin/env python3
import sys
sys.dont_write_bytecode=True
from cli import run_call
from operational import status_main

if __name__ == "__main__":
    run_call(status_main)

#!/usr/bin/env python3
from cli import run_call, record_main

if __name__ == "__main__":
    run_call(lambda: record_main(update=True))

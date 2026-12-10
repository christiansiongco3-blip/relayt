#!/bin/bash
rm -f out.log; python3 q35169.py 2>&1 | tee out.log

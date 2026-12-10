#!/bin/bash
rm -f out.log
python3 q33960g.py 2>&1 | tee out.log

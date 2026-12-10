#!/bin/bash
rm -f out.log
python3 q33960e.py 2>&1 | tee out.log

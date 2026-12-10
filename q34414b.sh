#!/bin/bash
rm -f out.log
python3 q34414b.py 2>&1 | tee out.log

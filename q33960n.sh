#!/bin/bash
mkdir -p i33960
rm -f out.log
python3 q33960n.py 2>&1 | tee out.log

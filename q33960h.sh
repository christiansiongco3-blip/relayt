#!/bin/bash
rm -f out.log
python3 q33960h.py 2>&1 | tee out.log

#!/bin/bash
rm -f out.log
python3 -u seeds1.py 2>&1 | tee out.log

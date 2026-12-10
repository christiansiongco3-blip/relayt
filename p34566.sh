#!/bin/bash
rm -f out.log
python3 p34566.py 2>&1 | tee out.log

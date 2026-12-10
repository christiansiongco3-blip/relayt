#!/bin/bash
python3 probe10.py > out.log 2>&1
python3 i29955_h.py 2>&1
true

#!/bin/bash
exec > out.log 2>&1
set -u
bash pay26699.sh
echo "RET $(date +%s)"

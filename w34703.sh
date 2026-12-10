set -x
echo "START $(date -u)"
pip install psycopg2-binary > piplog.txt 2>&1; echo pip=$?
echo "--- fetch repo ---"
python3 fetch_repo.py; echo fetch=$?
echo "--- dbdump ---"
python3 dbdump.py; echo dbdump=$?
echo "--- paytest ---"
python3 w34703.py; echo pay=$?
echo "--- admin ---"
python3 probe2.py; echo probe2=$?
python3 hist.py; echo hist=$?
python3 admin_login.py; echo admin=$?
echo "END $(date -u)"
# t 1796911770
# t 1796911860
# t 1796911923
# t 1796912018
# t 1796912117

set -e
cd /home/claude/big
python3 mkworld4.py; python3 world4.py | grep -E "wall|moved|no room"; python3 postw.py; python3 chkw.py | grep -E "OVER|plants in"
/home/claude/b43/bin/python scene4.py 2>&1 | grep -E "##|missing|Error|line "
/home/claude/b43/bin/python uexp.py 2>&1 | grep -E "OUT|Error|line |Village|Fence|Tree_M|Field"
python3 light5.py; python3 udat.py; python3 upd.py; python3 U/views.py; echo ALLDONE

#!/usr/bin/env python3
"""Test only (test/vanilla): A722 entry, num_ccu = 2 only."""
import sys
P = "src/freedreno/common/freedreno_devices.py"
s = open(P, encoding="utf-8").read()
i = s.find('name="Adreno (TM) 722"')
start = s.rfind("add_gpus(", 0, i); end = s.find("    ))", i)
blk = s[start:end]
old, new = 'num_ccu = 1,', 'num_ccu = 2,'
if blk.count(old) != 1:
    sys.exit("t1-a722-ccu2.py: anchor not found: " + old)
s = s[:start] + blk.replace(old, new) + s[end:]
open(P, "w", encoding="utf-8", newline="\n").write(s)
print("t1-a722-ccu2.py: applied")

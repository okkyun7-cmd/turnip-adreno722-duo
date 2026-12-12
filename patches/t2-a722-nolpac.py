#!/usr/bin/env python3
"""Test only (test/vanilla): A722 entry, has_lpac = False only."""
import sys
P = "src/freedreno/common/freedreno_devices.py"
s = open(P, encoding="utf-8").read()
i = s.find('name="Adreno (TM) 722"')
start = s.rfind("add_gpus(", 0, i); end = s.find("    ))", i)
blk = s[start:end]
old, new = '[a7xx_base, a7xx_gen1],', '[a7xx_base, a7xx_gen1, GPUProps(has_lpac = False)],'
if blk.count(old) != 1:
    sys.exit("t2-a722-nolpac.py: anchor not found: " + old)
s = s[:start] + blk.replace(old, new) + s[end:]
open(P, "w", encoding="utf-8", newline="\n").write(s)
print("t2-a722-nolpac.py: applied")

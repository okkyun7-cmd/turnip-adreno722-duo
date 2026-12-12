#!/usr/bin/env python3
"""Test only (test/vanilla): A722 entry, highest_bank_bit = 15 only."""
import sys
P = "src/freedreno/common/freedreno_devices.py"
s = open(P, encoding="utf-8").read()
i = s.find('name="Adreno (TM) 722"')
start = s.rfind("add_gpus(", 0, i); end = s.find("    ))", i)
blk = s[start:end]
old, new = '        raw_magic_regs = a730_raw_magic_regs,', '        highest_bank_bit = 15,\n        raw_magic_regs = a730_raw_magic_regs,'
if blk.count(old) != 1:
    sys.exit("t3-a722-hbb15.py: anchor not found: " + old)
s = s[:start] + blk.replace(old, new) + s[end:]
open(P, "w", encoding="utf-8", newline="\n").write(s)
print("t3-a722-hbb15.py: applied")

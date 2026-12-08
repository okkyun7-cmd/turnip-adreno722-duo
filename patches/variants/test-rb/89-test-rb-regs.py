#!/usr/bin/env python3
"""-test-rb variant (A722 register bisect): Render backend CCU (RB) registers take the values of
Qualcomm's A722 driver instead of the A730 table.

56-fd722-blob.py records 12 registers where Qualcomm's A722 driver differs
from the upstream A730 table. The whole blob table made semi-transparent UI
boxes opaque in Super Mario 3D World + Bowser's Fury (v7.19 went back to the
A730 table) and was suspected for the GTA V (FivePocket) water. 67 restored
UCHE_CACHE_WAYS alone. The -test-tp, -test-sp, -test-pc and -test-rb builds
each restore one group of the other 11, on top of -auto, to find which group
broke the UI:
  - REG_A7XX_RB_CCU_DBG_ECO_CNTL = 0x00080000 (A730 table: 0x02080000)
On the Adreno 722 only (its own table, a722_raw_magic_regs_uche from 67).
Comparison builds, not release packages.

Run from the Mesa source root after 56 and 67.
"""
import sys

NAME = "89-test-rb-regs.py"
DEVICES = "src/freedreno/common/freedreno_devices.py"
ANCHOR = "                            for reg, val in a730_raw_magic_regs]\n"
ADD = (
    "# Turnip Duo -test-rb (89-test-rb-regs.py): Render backend CCU (RB) registers from Qualcomm's A722 driver.\n"
    "_duo_bisect_regs = {\n"
    "    A6XXRegs.REG_A7XX_RB_CCU_DBG_ECO_CNTL: 0x00080000,\n"
    "}\n"
    "a722_raw_magic_regs_uche = [[reg, _duo_bisect_regs.get(reg, val)] for reg, val in a722_raw_magic_regs_uche]\n"
)

with open(DEVICES, encoding="utf-8") as f:
    s = f.read()
if "_duo_bisect_regs" in s:
    print(f"{NAME}: already applied")
    sys.exit(0)
if s.count(ANCHOR) != 1:
    sys.exit(f"{NAME}: the a722_raw_magic_regs_uche table of 67 was not found once in {DEVICES}")
s = s.replace(ANCHOR, ANCHOR + ADD, 1)
with open(DEVICES, "w", encoding="utf-8", newline="\n") as f:
    f.write(s)
print(f"{NAME}: 1 A722 register(s) take Qualcomm's A722 value")

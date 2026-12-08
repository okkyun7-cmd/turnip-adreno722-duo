#!/usr/bin/env python3
"""-test-tp-eco variant (A722 register bisect): only TPL1_DBG_ECO_CNTL takes the value of
Qualcomm's A722 driver, 0x03000000 instead of the A730 table's 0x01000000,
on top of -auto. -test-tp-eco and its sibling split the texture pipe group of
-test-tp in two.
On the Adreno 722 only (a722_raw_magic_regs_uche from 67). A comparison
build, not a release package.

Run from the Mesa source root after 56 and 67.
"""
import sys

NAME = "89-test-tp-eco-regs.py"
DEVICES = "src/freedreno/common/freedreno_devices.py"
ANCHOR = "                            for reg, val in a730_raw_magic_regs]\n"
ADD = (
    "# Turnip Duo -test-tp-eco (89-test-tp-eco-regs.py): TPL1_DBG_ECO_CNTL from Qualcomm's A722 driver.\n"
    "_duo_bisect_regs = {\n"
    "    A6XXRegs.REG_A6XX_TPL1_DBG_ECO_CNTL: 0x03000000,\n"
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

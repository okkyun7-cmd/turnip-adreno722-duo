#!/usr/bin/env python3
"""-test-no-tp variant (A722 register bisect): every blob register of
56-fd722-blob.py except the texture pipe (TPL1_DBG_ECO_CNTL and
TPL1_DBG_ECO_CNTL1, which keep the A730 values) takes the value of
Qualcomm's A722 driver, on top of -auto. If Super Mario 3D World + Bowser's
Fury UI and GTA V water are right here, the texture pipe group broke them:
  - REG_A6XX_SP_CHICKEN_BITS = 0x00000400 (A730 table: 0x00001400)
  - REG_A7XX_SP_CHICKEN_BITS_1 = 0x01400400 (A730 table: 0x00402400)
  - REG_A7XX_SP_CHICKEN_BITS_2 = 0x00000010 (A730 table: 0x00000000)
  - REG_A7XX_SP_HLSQ_DBG_ECO_CNTL = 0x00000000 (A730 table: 0x00008000)
  - REG_A6XX_SP_DBG_ECO_CNTL = 0x11000000 (A730 table: 0x10000000)
  - REG_A6XX_PC_DBG_ECO_CNTL = 0x20100000 (A730 table: 0x20080000)
  - REG_A7XX_PC_UNKNOWN_9E24 = 0x01fc7f00 (A730 table: 0x21fc7f00)
  - REG_A7XX_UCHE_UNKNOWN_0E11 = 0x00000000 (A730 table: 0x00000040)
  - REG_A7XX_RB_CCU_DBG_ECO_CNTL = 0x00080000 (A730 table: 0x02080000)
On the Adreno 722 only (a722_raw_magic_regs_uche from 67). A comparison
build, not a release package.

Run from the Mesa source root after 56 and 67.
"""
import sys

NAME = "89-test-no-tp-regs.py"
DEVICES = "src/freedreno/common/freedreno_devices.py"
ANCHOR = "                            for reg, val in a730_raw_magic_regs]\n"
ADD = (
    "# Turnip Duo -test-no-tp (89-test-no-tp-regs.py): SP, PC/UCHE and RB registers from Qualcomm's A722 driver; TP stays A730.\n"
    "_duo_bisect_regs = {\n"
    "    A6XXRegs.REG_A6XX_SP_CHICKEN_BITS: 0x00000400,\n"
    "    A6XXRegs.REG_A7XX_SP_CHICKEN_BITS_1: 0x01400400,\n"
    "    A6XXRegs.REG_A7XX_SP_CHICKEN_BITS_2: 0x00000010,\n"
    "    A6XXRegs.REG_A7XX_SP_HLSQ_DBG_ECO_CNTL: 0x00000000,\n"
    "    A6XXRegs.REG_A6XX_SP_DBG_ECO_CNTL: 0x11000000,\n"
    "    A6XXRegs.REG_A6XX_PC_DBG_ECO_CNTL: 0x20100000,\n"
    "    A6XXRegs.REG_A7XX_PC_UNKNOWN_9E24: 0x01fc7f00,\n"
    "    A6XXRegs.REG_A7XX_UCHE_UNKNOWN_0E11: 0x00000000,\n"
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
print(f"{NAME}: 9 A722 register(s) take Qualcomm's A722 value")

#!/usr/bin/env python3
"""-test variant: on the Adreno 722, tiles end where the CCU's depth cache begins.

fd6_calc_gmem_cache_offsets() places the CCU's colour cache at the end of GMEM
and its depth cache right below it, and on a7xx gen1 returns the whole GMEM
(1 MiB on the A722) as usable for tiles. Tiles keep clear of the CCU caches
only in TU_GMEM_LAYOUT_AVOID_CCU passes (custom resolves and clears that are
known to go through the CCU). If a pass-start clear or a fast clear goes
through the CCU while tiles sit in that area, what no draw covers can keep an
old picture, which is how Azahar RF describes the lost tile clears it works
around on the Adreno 722 with Turnip (stripes 4 pixels wide). Turnip for
Azahar v51 logs "tiles end at the CCU's depth cache: %u -> %u KiB".

This caps usable_gmem_size_gmem at config_gmem.depth_ccu_offset on the A722
(chip id 0x43020100) only, so every tile layout stays below both CCU caches.
TU_DUO_CCU_RESERVE=0 (read when the physical device is created) leaves the
upstream size.

Run from the Mesa source root.
"""
import sys

NAME = "88-test-ccu-reserve.py"
PATH = "src/freedreno/vulkan/tu_device.cc"

OLD = ("      device->usable_gmem_size_gmem =\n"
       "         fd6_calc_gmem_cache_offsets(&info, device->gmem_size,\n"
       "                                     &device->config_gmem,\n"
       "                                     &device->config_sysmem);\n")
NEW = OLD + (
    "\n"
    "      /* Turnip Duo -test (88-test-ccu-reserve.py): on the A722, tiles end\n"
    "       * where the CCU's depth cache begins, so no tile shares GMEM with the\n"
    "       * CCU's caches. TU_DUO_CCU_RESERVE=0 keeps the upstream size. */\n"
    "      if ((device->dev_id.chip_id & 0xffffffffull) == 0x43020100ull &&\n"
    "          debug_get_bool_option(\"TU_DUO_CCU_RESERVE\", true) &&\n"
    "          device->config_gmem.depth_ccu_offset > 0 &&\n"
    "          device->config_gmem.depth_ccu_offset < device->usable_gmem_size_gmem) {\n"
    "         mesa_logi(\"TU_DUO_CCU_RESERVE: tiles end at the CCU's depth cache: %u -> %u KiB\",\n"
    "                   device->usable_gmem_size_gmem / 1024,\n"
    "                   device->config_gmem.depth_ccu_offset / 1024);\n"
    "         device->usable_gmem_size_gmem = device->config_gmem.depth_ccu_offset;\n"
    "      }\n")

with open(PATH, encoding="utf-8") as f:
    text = f.read()

if "TU_DUO_CCU_RESERVE" in text:
    print(f"{NAME}: already applied")
    sys.exit(0)

count = text.count(OLD)
if count != 1:
    sys.exit(f"{NAME}: expected the usable_gmem_size_gmem assignment once in {PATH}, found {count}")

with open(PATH, "w", encoding="utf-8", newline="\n") as f:
    f.write(text.replace(OLD, NEW, 1))
print(f"{NAME}: tiles end at the CCU's depth cache on the A722 (TU_DUO_CCU_RESERVE)")

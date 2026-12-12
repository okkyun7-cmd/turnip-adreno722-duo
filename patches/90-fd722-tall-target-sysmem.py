#!/usr/bin/env python3
"""Turnip Duo (90): render passes much taller than wide render in sysmem.

Dragon Age: Origins (DAO recomp, Xenia's Vulkan backend) flickers on every
Turnip build when its fog, lamp glow and additive-light passes render in GMEM:
the effects switch on and off from frame to frame. Upstream Turnip does it too
(tested on Mesa 74920caa with no Duo patches but the display ones), and forcing
TU_DEBUG=sysmem, or the standard build's PREFER_SYSMEM, makes it go away.

The -auto autotune log of DAO shows the passes it sends to GMEM are Xenia's
EDRAM-shaped render targets, 1120x2352 (and 560x4688, 280x2344), far taller
than wide. Xenia sizes them to cover the 10 MiB EDRAM at the game's pitch, so a
1280-wide (720p) game gets 1280x2048, only 1.6 times as tall as wide. Ordinary
games and the other emulators render to screen-shaped targets, so the rule
below only reaches that layout: a render area more than twice as tall as wide,
or at least 2048 tall and more than 1.5 times as tall as wide, renders in
sysmem. (v7.47 had only the first half, which caught DAO's 1120-wide targets
and its 560x1176 half-size ones, but not 1280-wide ones.)

TU_DUO_TALL_SYSMEM=0 (setprop debug.mesa.tu.duo.tall.sysmem 0) turns it off.
"""
import sys

NAME = "90-fd722-tall-target-sysmem.py"
ENV = "TU_DUO_TALL_SYSMEM"


def edit(path, old, new, count=1):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    if new in text:
        return
    n = text.count(old)
    if n != count:
        sys.exit(f"{NAME}: {path}: expected {count} match(es), found {n}:\n{old}")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text.replace(old, new))


VK = "src/freedreno/vulkan/"

edit(VK + "tu_device.h",
     "   bool use_lrz;\n",
     "   bool use_lrz;\n"
     "   /* Turnip Duo (90): tall EDRAM-shaped render areas render in sysmem. */\n"
     "   bool duo_tall_sysmem;\n")

edit(VK + "tu_device.cc",
     "   device->use_lrz = !TU_DEBUG_START(NOLRZ);\n",
     "   device->use_lrz = !TU_DEBUG_START(NOLRZ);\n"
     f"   device->duo_tall_sysmem = debug_get_bool_option(\"{ENV}\", true);\n")

edit(VK + "tu_cmd_buffer.cc",
     "   for (unsigned i = 0; i < pass->attachment_count - pass->user_attachment_count; i++) {\n",
     "   /* Turnip Duo (90): Xenia's EDRAM-shaped targets (e.g. 1120x2352, 1280x2048) flicker\n"
     "    * in GMEM (Dragon Age: Origins' fog and lamp glow, upstream Turnip too), so a render\n"
     "    * area over twice as tall as wide, or at least 2048 tall and over 1.5 times as tall\n"
     "    * as wide, renders in sysmem.\n"
     "    */\n"
     "   if (cmd->device->duo_tall_sysmem && !cmd->state.rp.disable_gmem) {\n"
     "      const VkExtent2D ext = cmd->state.render_areas[0].extent;\n"
     "      if (ext.width > 0 && (ext.height > 2 * ext.width ||\n"
     "                            (ext.height >= 2048 && 2 * ext.height > 3 * ext.width))) {\n"
     "         cmd->state.rp.disable_gmem = true;\n"
     "         cmd->state.rp.force_render_mode_reason =\n"
     "            \"tall EDRAM-shaped render area (Turnip Duo 90)\";\n"
     "      }\n"
     "   }\n"
     "\n"
     "   for (unsigned i = 0; i < pass->attachment_count - pass->user_attachment_count; i++) {\n")

print(f"{NAME}: {ENV} (default on)")

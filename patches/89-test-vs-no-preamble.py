#!/usr/bin/env python3
"""TEST ONLY (test/nir-correctness branch): no preamble in vertex shaders.

faux123 v1.3.1: "vertex shaders no longer run uniform math on a single thread",
for apps with many small draws. ir3_nir_opt_preamble is skipped for
MESA_SHADER_VERTEX; the other stages keep it. IR3_SHADER_DEBUG=nopreamble
still turns it off everywhere.
"""
import sys

NAME = "89-test-vs-no-preamble.py"
PATH = "src/freedreno/ir3/ir3_nir.c"
OLD = ("   if (so->compiler->has_preamble &&\n"
       "       !(ir3_shader_debug & IR3_DBG_NOPREAMBLE))\n"
       "      progress |= OPT(s, ir3_nir_opt_preamble, so);\n")
NEW = ("   /* Turnip Duo test (89-test-vs-no-preamble.py): no preamble for vertex shaders. */\n"
       "   if (so->compiler->has_preamble && so->type != MESA_SHADER_VERTEX &&\n"
       "       !(ir3_shader_debug & IR3_DBG_NOPREAMBLE))\n"
       "      progress |= OPT(s, ir3_nir_opt_preamble, so);\n")

text = open(PATH, encoding="utf-8").read()
if NEW in text:
    print(f"{NAME}: already applied"); sys.exit(0)
if text.count(OLD) != 1:
    sys.exit(f"{NAME}: expected the preamble pass once in {PATH}, found {text.count(OLD)}")
open(PATH, "w", encoding="utf-8", newline="\n").write(text.replace(OLD, NEW))
print(f"{NAME}: vertex shaders skip ir3_nir_opt_preamble")

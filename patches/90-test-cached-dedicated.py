#!/usr/bin/env python3
"""TEST ONLY (test/nir-correctness branch): dedicated allocations in cached, IO-coherent memory.

faux123 v1.3.1 ("cached memory for large CPU-written buffers"; on the Duo only
for buffers and images with their own allocation). A vkAllocateMemory with
VkMemoryDedicatedAllocateInfo, in a host-visible + host-coherent but uncached
type, is allocated write-back cached + IOCOHERENT when the KGSL device supports
cached coherent memory (has_cached_coherent_memory). The memory type the app
sees does not change: the memory stays coherent, so no flush or invalidate is
needed. Write-combined memory is very slow for CPU reads. Imported, exported
and WSI memory is left alone. TU_Z_CACHED_DEDICATED=0 turns it off.
"""
import sys

NAME = "90-test-cached-dedicated.py"
PATH = "src/freedreno/vulkan/tu_device.cc"
OLD = ("      VkMemoryPropertyFlags mem_property =\n"
       "         device->physical_device->memory.types[pAllocateInfo->memoryTypeIndex];\n")
NEW = ("      VkMemoryPropertyFlags mem_property =\n"
       "         device->physical_device->memory.types[pAllocateInfo->memoryTypeIndex];\n"
       "      /* Turnip Duo test (90-test-cached-dedicated.py): a dedicated allocation in an\n"
       "       * uncached coherent host-visible type gets cached + IO-coherent memory. */\n"
       "      {\n"
       "         static int cached_dedicated = -1;\n"
       "         if (cached_dedicated < 0) {\n"
       "            const char *e = getenv(\"TU_Z_CACHED_DEDICATED\");\n"
       "            cached_dedicated = !(e && e[0] == '0');\n"
       "         }\n"
       "         const VkMemoryDedicatedAllocateInfo *dedicated_info =\n"
       "            vk_find_struct_const(pAllocateInfo->pNext, MEMORY_DEDICATED_ALLOCATE_INFO);\n"
       "         const VkMemoryPropertyFlags host_coherent =\n"
       "            VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT | VK_MEMORY_PROPERTY_HOST_COHERENT_BIT;\n"
       "         if (cached_dedicated && dedicated_info &&\n"
       "             (dedicated_info->buffer != VK_NULL_HANDLE || dedicated_info->image != VK_NULL_HANDLE) &&\n"
       "             device->physical_device->has_cached_coherent_memory &&\n"
       "             (mem_property & host_coherent) == host_coherent &&\n"
       "             !(mem_property & VK_MEMORY_PROPERTY_HOST_CACHED_BIT) &&\n"
       "             !(alloc_flags & (TU_BO_ALLOC_SHAREABLE | TU_BO_ALLOC_IMPLICIT_SYNC)))\n"
       "            mem_property |= VK_MEMORY_PROPERTY_HOST_CACHED_BIT;\n"
       "      }\n")

text = open(PATH, encoding="utf-8").read()
if NEW in text:
    print(f"{NAME}: already applied"); sys.exit(0)
if text.count(OLD) != 1:
    sys.exit(f"{NAME}: expected the memory type lookup once in {PATH}, found {text.count(OLD)}")
open(PATH, "w", encoding="utf-8", newline="\n").write(text.replace(OLD, NEW))
print(f"{NAME}: dedicated allocations use cached coherent memory")

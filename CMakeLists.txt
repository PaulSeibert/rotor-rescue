cmake_minimum_required(VERSION 3.14.0)
project(first LANGUAGES C)

if(NOT AMIGA)
	message(SEND_ERROR "This project only compiles for Amiga - use 'agk build'")
endif()

set(CMAKE_C_STANDARD 11)
set(CMAKE_C_FLAGS "${CMAKE_C_FLAGS} -DAMIGA -Wall -Wextra -fomit-frame-pointer")
# Only the code that is used goes into the program (the unused ACE modules were 77 KB of it: AROS loads
# ~4.4 frames a KB against the harness's boot window, tests/memory.agk). `agk profile` maps the code by
# object file, so for it: agk build -D AGK_GC_SECTIONS=OFF
option(AGK_GC_SECTIONS "link only the code that is used" ON)
# The W4 beam spike (branch w4-beam-spike): copper lists with room for the searchlight beams' spans. OFF: the lists as main has them.
option(W4_BEAM "copper lists with room for the W4 beam spans" ON)
option(W4_STORM "the M12 storm's engine (SPEC 14.41; agk build -D W4_STORM=ON): OFF is byte for byte the build without it" OFF)
if(W4_STORM)
	set(CMAKE_C_FLAGS "${CMAKE_C_FLAGS} -DW4_STORM=1")
endif()
if(W4_BEAM)
	set(CMAKE_C_FLAGS "${CMAKE_C_FLAGS} -DW4_BEAM=1")
else()
	set(CMAKE_C_FLAGS "${CMAKE_C_FLAGS} -DW4_BEAM=0")
endif()
if(AGK_GC_SECTIONS)
	set(CMAKE_C_FLAGS "${CMAKE_C_FLAGS} -ffunction-sections -fdata-sections")
endif()

# Build options (ACE and AGK) go in agk.toml under [cmake], e.g.
#   [cmake]
#   ACE_BOB_PRISTINE_BUFFER = true
# or one-off: agk build -D ACE_DEBUG=ON. Don't set() them here: ACE declares
# them as cache variables, so a plain set() is ignored on the first configure.
# Useful ones (default):
#   ACE_DEBUG (OFF)                   ACE logging + sanity checks, slow
#   ACE_BOB_WRAP_Y (ON)               BOBs wrap vertically; OFF is faster for simple buffers
#   ACE_BOB_PRISTINE_BUFFER (OFF)     BOBs restore from a clean background copy;
#                                     bobManagerCreate() then takes an extra argument
#   ACE_SCROLLBUFFER_ENABLE_SCROLL_X/Y (ON)   ACE_SCROLLBUFFER_X/Y_MARGIN_SIZE (1)
#   ACE_SCROLLBUFFER_POT_BITMAP_HEIGHT (ON)   faster, more chip RAM
#   ACE_USE_ECS_FEATURES / ACE_USE_AGA_FEATURES (OFF)
#   AGK_DEBUG_CHANNEL (host)          "serial" for debugging on real hardware
# Full list: third_party/ACE/cmake/ace_config.cmake

# tools/build passes AGK_KIT and ACE_DIR; these defaults are for manual builds.
set(AGK_KIT "/home/amiga/amiga-game-kit" CACHE PATH "Amiga Game Kit root")
set(ACE_DIR "${AGK_KIT}/third_party/ACE" CACHE PATH "ACE source dir")
add_subdirectory(${ACE_DIR} ace)
include_directories(${ACE_DIR}/include)
add_subdirectory(${AGK_KIT}/runtime agk)

file(GLOB_RECURSE SOURCES src/*.c)
# 68000 assembly modules (src/*.s, vasm), if any. See techniques/asmmodule.
file(GLOB_RECURSE ASM_SOURCES src/*.s src/*.asm)
# The M12 storm's hardware half (SPEC 14.42): built only with W4_STORM, and linked after everything else (below)
list(FILTER ASM_SOURCES EXCLUDE REGEX "/src/stormcopy\\.s$")
list(REMOVE_ITEM SOURCES ${CMAKE_SOURCE_DIR}/src/stormhw.c)
if(ASM_SOURCES)
	include(${AGK_KIT}/cmake/agk_asm.cmake)
	agk_asm_objects(ASM_OBJECTS ${ASM_SOURCES})
	list(APPEND SOURCES ${ASM_OBJECTS})
endif()
# Art converted by agk (art/ -> build/art/art.c + art.h), if the project has any
if(EXISTS ${CMAKE_BINARY_DIR}/art/art.c)
	list(APPEND SOURCES ${CMAKE_BINARY_DIR}/art/art.c)
	include_directories(${CMAKE_BINARY_DIR}/art)
endif()
# Sound converted by agk (sound/ -> build/sound/sound.c + sound.h), if any
if(EXISTS ${CMAKE_BINARY_DIR}/sound/sound.c)
	list(APPEND SOURCES ${CMAKE_BINARY_DIR}/sound/sound.c)
	include_directories(${CMAKE_BINARY_DIR}/sound)
endif()
# Maps converted by agk (maps/*.tmj -> build/maps/maps.c + maps.h), if any
if(EXISTS ${CMAKE_BINARY_DIR}/maps/maps.c)
	list(APPEND SOURCES ${CMAKE_BINARY_DIR}/maps/maps.c)
	include_directories(${CMAKE_BINARY_DIR}/maps)
endif()
# The M12 storm's engine is linked last: code inserted before main.o moved a500-ks31's frame loads with the storm off (SPEC 14.41)
list(REMOVE_ITEM SOURCES ${CMAKE_SOURCE_DIR}/src/storm.c)
list(APPEND SOURCES ${CMAKE_SOURCE_DIR}/src/storm.c)
if(W4_STORM)
	include(${AGK_KIT}/cmake/agk_asm.cmake)
	agk_asm_objects(STORM_ASM_OBJECTS ${CMAKE_SOURCE_DIR}/src/stormcopy.s)
	list(APPEND SOURCES ${CMAKE_SOURCE_DIR}/src/stormhw.c ${STORM_ASM_OBJECTS})
endif()
add_executable(first ${SOURCES})
target_link_libraries(first ace agk)
if(AGK_GC_SECTIONS)
	target_link_options(first PRIVATE -Wl,--gc-sections)
endif()

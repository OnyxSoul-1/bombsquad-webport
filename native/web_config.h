// PORT BY ONYX$OUL-1
// Web target, not an alias for Linux or Android. Main/scene/renderer stay native.
#pragma once
#ifndef __EMSCRIPTEN__
#error This target requires Emscripten.
#endif
#define BA_PLATFORM_WEB 1
#define BA_PLATFORM "web"
#define BA_ARCH "wasm32"
#define BA_VARIANT "generic"
#define BA_VARIANT_GENERIC 1
#define BA_MONOLITHIC_BUILD 1
#define BA_DEFINE_MAIN 1
#define BA_CONTAINS_PYTHON_DIST 1
#define BA_ENABLE_AUDIO 1
#define BA_ENABLE_OPENGL 1
#define BA_OPENGL_IS_ES 1
#define BA_SDL_BUILD 1
#define BA_ENABLE_SDL_JOYSTICKS 1
#define BA_ENABLE_EXECINFO_BACKTRACES 0
#define BA_ENABLE_STDIO_CONSOLE 0
#define BA_ENABLE_AUTOMATION 0
#define BA_ENABLE_DISCORD 0
#define dTRIMESH_ENABLED 1
#define dNODEBUG 1
#ifndef NDEBUG
#define NDEBUG 1
#endif
#include "ballistica/shared/buildconfig/buildconfig_common.h"

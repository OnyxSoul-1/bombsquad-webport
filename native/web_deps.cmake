# PORT BY ONYX$OUL-1
# Included only in the Emscripten branch of ballisticakit-cmake/CMakeLists.txt.
# Keep the fork's actual BALLISTICA_SOURCES, ODE target, and monolithic main.
foreach(v IN ITEMS BA_WEB_PYTHON_SRC BA_WEB_PYTHON_BUILD BA_WEB_ZSTD_LIBRARY)
  if(NOT DEFINED ${v})
    message(FATAL_ERROR "Set ${v} to the matching wasm32 cross-build path.")
  endif()
endforeach()
if(NOT EXISTS "${BA_WEB_PYTHON_BUILD}/pyconfig.h" OR NOT EXISTS "${BA_WEB_PYTHON_SRC}/Include/Python.h")
  message(FATAL_ERROR "Missing CPython target configuration or headers.")
endif()
get_filename_component(ems_compiler_dir "${CMAKE_CXX_COMPILER}" DIRECTORY)
set(ba_emsys "${ems_compiler_dir}/cache/sysroot")
if(DEFINED ENV{EM_CACHE})
  set(ba_emsys "$ENV{EM_CACHE}/sysroot")
endif()
add_library(common_deps INTERFACE)
add_library(ba_deps INTERFACE)
add_library(Python3::Python INTERFACE IMPORTED)
target_include_directories(Python3::Python INTERFACE "${BA_WEB_PYTHON_BUILD}" "${BA_WEB_PYTHON_SRC}/Include")
set(pyaux "${BA_WEB_PYTHON_BUILD}/Modules")
set(pyhash)
foreach(obj IN ITEMS Hacl_Hash_MD5 Hacl_Hash_SHA1 Hacl_Hash_SHA2 Hacl_Hash_SHA3 Hacl_Hash_Blake2s Hacl_Hash_Blake2b Lib_Memzero0)
  list(APPEND pyhash "${pyaux}/_hacl/${obj}.o")
endforeach()
target_link_libraries(Python3::Python INTERFACE "${BA_WEB_PYTHON_BUILD}/libpython3.14.a" "${pyaux}/_decimal/libmpdec/libmpdec.a" "${pyaux}/expat/libexpat.a" ${pyhash} "${BA_WEB_ZSTD_LIBRARY}")
target_include_directories(common_deps INTERFACE "${PROJECT_ROOT_DIR}/src/external/zstd/include" "${ba_emsys}/include/AL")
target_compile_options(common_deps INTERFACE -pthread "$<$<COMPILE_LANGUAGE:CXX>:-fexceptions>" -fno-strict-aliasing)
target_link_libraries(ba_deps INTERFACE "${BA_WEB_ZSTD_LIBRARY}")
target_link_options(ba_deps INTERFACE -pthread -fexceptions -sUSE_SDL=3 -sUSE_OGG=1 -sUSE_VORBIS=1 -lopenal -sUSE_ZLIB=1 -sUSE_BZIP2=1 -sGL_ENABLE_GET_PROC_ADDRESS=1
 -sMIN_WEBGL_VERSION=2 -sMAX_WEBGL_VERSION=2 -sOFFSCREENCANVAS_SUPPORT=1 -sOFFSCREEN_FRAMEBUFFER=0 -sPROXY_TO_PTHREAD=1
 -sPTHREAD_POOL_SIZE=8 -sALLOW_MEMORY_GROWTH=1 -sMAXIMUM_MEMORY=536870912 -sINITIAL_MEMORY=100663296 -sSTACK_SIZE=5242880
 -sDEFAULT_PTHREAD_STACK_SIZE=4194304 -sFORCE_FILESYSTEM=1 -sASSERTIONS=1 -sEXIT_RUNTIME=1 -sEXPORTED_RUNTIME_METHODS=FS,callMain,ENV,requestFullscreen
 -sINVOKE_RUN=0 -sMODULARIZE=1 -sEXPORT_NAME=BombSquadModule -sEXPORT_ES6=1)

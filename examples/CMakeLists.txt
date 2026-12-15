cmake_minimum_required(VERSION 3.15)
project(capstone_examples LANGUAGES C CXX)

find_path(CAPSTONE_INCLUDE_DIR capstone/capstone.h)
find_file(CAPSTONE_STATIC_LIBRARY NAMES libcapstone.a capstone.lib capstone_static.lib
          PATH_SUFFIXES lib lib64)
if(NOT CAPSTONE_INCLUDE_DIR OR NOT CAPSTONE_STATIC_LIBRARY)
    message(FATAL_ERROR "Set CMAKE_PREFIX_PATH to the Capstone installation prefix")
endif()
add_library(capstone::capstone_static STATIC IMPORTED)
set_target_properties(capstone::capstone_static PROPERTIES
    IMPORTED_LOCATION "${CAPSTONE_STATIC_LIBRARY}"
    INTERFACE_INCLUDE_DIRECTORIES "${CAPSTONE_INCLUDE_DIR}")

add_executable(decode decode.c)
target_compile_features(decode PRIVATE c_std_99)
target_link_libraries(decode PRIVATE capstone::capstone_static)

add_executable(iterate iterate.cpp)
target_compile_features(iterate PRIVATE cxx_std_11)
target_link_libraries(iterate PRIVATE capstone::capstone_static)

add_executable(skipdata skipdata.c)
target_compile_features(skipdata PRIVATE c_std_99)
target_link_libraries(skipdata PRIVATE capstone::capstone_static)

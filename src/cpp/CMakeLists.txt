cmake_minimum_required(VERSION 3.14)
project(url_shortener_cpp VERSION 1.0 LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_POSITION_INDEPENDENT_CODE ON)

find_package(pybind11 QUIET)
if(NOT pybind11_FOUND)
    execute_process(COMMAND python3 -m pybind11 --cmakedir OUTPUT_VARIABLE pybind11_DIR OUTPUT_STRIP_TRAILING_WHITESPACE)
    find_package(pybind11 REQUIRED)
endif()

pybind11_add_module(url_shortener_cpp bindings.cpp bloom_filter.cpp hash_ring.cpp)
target_compile_options(url_shortener_cpp PRIVATE -O2 -Wall)

include(FetchContent)
FetchContent_Declare(googletest URL https://github.com/google/googletest/archive/refs/tags/v1.14.0.zip)
FetchContent_MakeAvailable(googletest)
enable_testing()

add_executable(test_bloom tests/test_bloom.cpp bloom_filter.cpp)
target_link_libraries(test_bloom GTest::gtest_main)
add_test(NAME BloomFilterTests COMMAND test_bloom)

add_executable(test_ring tests/test_ring.cpp hash_ring.cpp)
target_link_libraries(test_ring GTest::gtest_main)
add_test(NAME HashRingTests COMMAND test_ring)

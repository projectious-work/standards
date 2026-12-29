cmake_minimum_required(VERSION 3.25)
project(starter-app VERSION 0.1.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

add_library(app_warnings INTERFACE)
target_compile_options(app_warnings INTERFACE
  -pedantic-errors -Wall -Wextra -Wpedantic -Wconversion -Wshadow -Wnon-virtual-dtor
  -Wold-style-cast -Woverloaded-virtual -Wformat=2 -Werror)
# The checks of the standard library stay on in every build (LNG-CPP-014).
target_compile_definitions(app_warnings INTERFACE
  _GLIBCXX_ASSERTIONS _LIBCPP_HARDENING_MODE=_LIBCPP_HARDENING_MODE_FAST)

add_library(app_core STATIC src/tasks.cpp src/files.cpp)
target_include_directories(app_core PUBLIC include)
target_link_libraries(app_core PRIVATE app_warnings)

add_executable(starter-app src/main.cpp)
target_link_libraries(starter-app PRIVATE app_core app_warnings)

enable_testing()
if(NOT CMAKE_BUILD_TYPE STREQUAL "Release")
  include(cmake/dependencies.cmake)
  include(GoogleTest)
  add_executable(app_tests tests/tasks_test.cpp tests/files_test.cpp)
  target_link_libraries(app_tests PRIVATE app_core app_warnings GTest::gtest_main)
  gtest_discover_tests(app_tests)
  add_test(NAME cli COMMAND sh ${CMAKE_SOURCE_DIR}/tests/cli.sh $<TARGET_FILE:starter-app>
    ${CMAKE_BINARY_DIR}/cli-test)
endif()

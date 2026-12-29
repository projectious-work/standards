cmake_minimum_required(VERSION 3.25)
project(starter-app VERSION 0.1.0 LANGUAGES C)

set(CMAKE_C_STANDARD 17)
set(CMAKE_C_STANDARD_REQUIRED ON)
set(CMAKE_C_EXTENSIONS OFF)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)
add_compile_options(
  -pedantic-errors -Wall -Wextra -Wpedantic -Wconversion -Wshadow -Wformat=2 -Werror)

add_library(app_core STATIC src/tasks.c src/files.c)
target_include_directories(app_core PUBLIC include)

add_executable(starter-app src/main.c)
target_link_libraries(starter-app PRIVATE app_core)

enable_testing()
add_executable(test_tasks tests/test_tasks.c)
target_link_libraries(test_tasks PRIVATE app_core)
add_test(NAME tasks COMMAND test_tasks)
add_test(NAME cli COMMAND sh ${CMAKE_SOURCE_DIR}/tests/cli.sh $<TARGET_FILE:starter-app>
  ${CMAKE_BINARY_DIR}/cli-test)

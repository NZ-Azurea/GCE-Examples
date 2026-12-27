cmake_minimum_required(VERSION 3.21)
project(native_blocks LANGUAGES CXX)

set(RUST_LIBRARY "" CACHE FILEPATH "Cargo-built native_double DLL or shared library")
if(NOT EXISTS "${RUST_LIBRARY}")
    message(FATAL_ERROR "Build rust/Cargo.toml with Cargo, then pass -DRUST_LIBRARY=<absolute DLL or .so path>")
endif()
if(WIN32 AND NOT MINGW)
    message(FATAL_ERROR "This Windows sample requires GCC/MinGW (UCRT64).")
endif()

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
set(CMAKE_RUNTIME_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/bin")
add_compile_options(-Wall -Wextra -Werror)

add_library(native_double SHARED IMPORTED)
set_target_properties(native_double PROPERTIES IMPORTED_LOCATION "${RUST_LIBRARY}")
if(WIN32)
    # GNU ld accepts the exported C symbols directly from the Rust DLL.
    set_target_properties(native_double PROPERTIES IMPORTED_IMPLIB "${RUST_LIBRARY}")
endif()

add_library(native_increment SHARED cpp/increment.cpp)
add_executable(native_smoke cpp/smoke.cpp)
target_link_libraries(native_smoke PRIVATE native_double native_increment)
if(WIN32)
    add_custom_command(TARGET native_smoke POST_BUILD
        COMMAND "${CMAKE_COMMAND}" -E copy_if_different
        "${RUST_LIBRARY}" "$<TARGET_FILE_DIR:native_smoke>")
endif()

enable_testing()
add_test(NAME native_chain COMMAND native_smoke)

cmake_minimum_required(VERSION 3.21)
project(BaseOpenSkp LANGUAGES C CXX)
if(NOT WIN32 OR NOT CMAKE_SIZEOF_VOID_P EQUAL 8)
  message(FATAL_ERROR "Base OpenSKP requires Windows x64")
endif()
find_package(Python 3.12 EXACT REQUIRED COMPONENTS Interpreter Development.Module)
execute_process(COMMAND "${Python_EXECUTABLE}" -m pybind11 --cmakedir
  OUTPUT_VARIABLE pybind11_DIR OUTPUT_STRIP_TRAILING_WHITESPACE COMMAND_ERROR_IS_FATAL ANY)
find_package(pybind11 CONFIG REQUIRED)
include(FetchContent)
set(OPENSKP_BUILD_TESTS OFF CACHE BOOL "" FORCE)
set(OPENSKP_BUILD_EXAMPLES OFF CACHE BOOL "" FORCE)
set(BUILD_SHARED_LIBS OFF CACHE BOOL "" FORCE)
FetchContent_Declare(openskp
  GIT_REPOSITORY https://github.com/iamahsanmehmood/openskp.git
  GIT_TAG 13ae161fa0108647a04ad5730776120bb6fe8c83
  SOURCE_SUBDIR packages/cpp)
FetchContent_MakeAvailable(openskp)
target_compile_options(OpenSkp PRIVATE /utf-8 /bigobj)
pybind11_add_module(_openskp bindings.cpp)
target_link_libraries(_openskp PRIVATE OpenSkp::OpenSkp)
target_compile_options(_openskp PRIVATE /utf-8 /EHsc)
install(TARGETS _openskp LIBRARY DESTINATION . RUNTIME DESTINATION .)

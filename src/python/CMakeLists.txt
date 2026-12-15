set(package_dir "feelpp/${PROJECT_PYTHON_MODULE}")
set(binding "${CMAKE_CURRENT_SOURCE_DIR}/../cpp/_laplacian.cpp")

if(SKBUILD)
  python_add_library(_laplacian MODULE WITH_SOABI "${binding}")
  target_link_libraries(_laplacian PRIVATE pybind11::headers Feelpp::feelpp)
  target_include_directories(_laplacian PRIVATE ${MPI4PY_INCLUDE_DIR} ${PETSC4PY_INCLUDE_DIR})
  install(TARGETS _laplacian DESTINATION "${package_dir}")
  return()
endif()

# Keep the independent src/cpp/laplacian.py example out of the import package.
feelpp_add_pymodule(laplacian SRCS "${binding}" DESTINATION "${package_dir}")
set(wrappers "${package_dir}/__init__.py" "${package_dir}/laplacian.py")
feelpp_stage_python_files(TARGET stage_project_python DESTINATION "${package_dir}" FILES ${wrappers})
install(FILES ${wrappers} DESTINATION "${FEELPP_PYTHON_MODULE_PATH}/${package_dir}")

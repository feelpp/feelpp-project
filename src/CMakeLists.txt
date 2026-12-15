if(FEELPP_PROJECT_ENABLE_CPP)
  feelpp_add_testcase(cases PREFIX ${PROJECT_SHORTNAME} CATEGORY feelpp)
  add_subdirectory(cases/laplacian)
  add_subdirectory(cpp)
endif()

if(FEELPP_PROJECT_ENABLE_PYTHON)
  add_subdirectory(python)
endif()

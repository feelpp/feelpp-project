###  TEMPLATE.txt.tpl; coding: utf-8 ---

#  Author(s): Christophe Prud'homme <christophe.prudhomme@feelpp.org>
#       Date: 2020-06-03
#
#  Copyright (C) 2020-present Cemosis
#
# Distributed under the GPL(GNU Public License):
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program; if not, write to the Free Software
# Foundation, Inc., 675 Mass Ave, Cambridge, MA 02139, USA.
#
#
cmake_minimum_required(VERSION 3.21.0)

project(
  feelpp-project
  VERSION 4.0.0
  LANGUAGES NONE)

set(FEELPP_PROJECT_MIN_SDK "0.112.0")
set(PROJECT_PYTHON_MODULE "project")
option(FEELPP_PROJECT_ENABLE_CPP "Build the C++ applications" ON)
option(FEELPP_PROJECT_ENABLE_TOOLBOXES "Build the Electric example when available" ON)
option(FEELPP_PROJECT_ENABLE_PYTHON "Build the Python extension" ON)
option(FEELPP_PROJECT_ENABLE_TESTS "Register application tests" ON)
option(FEELPP_PROJECT_ENABLE_DOCS "Provide an Antora documentation target" OFF)

if(FEELPP_PROJECT_ENABLE_DOCS)
  find_program(NPM_EXECUTABLE npm REQUIRED)
  add_custom_target(docs
    COMMAND "${NPM_EXECUTABLE}" run antora
    WORKING_DIRECTORY "${PROJECT_SOURCE_DIR}"
    VERBATIM)
endif()

if(NOT FEELPP_PROJECT_ENABLE_CPP AND NOT FEELPP_PROJECT_ENABLE_PYTHON)
  return()
endif()

enable_language(C CXX)
include(GNUInstallDirs)

if(FEELPP_PROJECT_ENABLE_PYTHON)
  find_package(Python 3.10 REQUIRED COMPONENTS Interpreter Development.Module)
  find_package(pybind11 2.11 CONFIG REQUIRED)
endif()

set(sdk_components)
if(FEELPP_PROJECT_ENABLE_CPP AND FEELPP_PROJECT_ENABLE_TOOLBOXES)
  list(APPEND sdk_components OPTIONAL_COMPONENTS Toolboxes)
endif()
# 0.112.0 installs Feel++Config.cmake without a companion ConfigVersion file.
find_package(Feel++ CONFIG REQUIRED ${sdk_components}
  HINTS "${FEELPP_DIR}" ENV FEELPP_DIR
  PATHS /usr/local /usr
  PATH_SUFFIXES share/feelpp/feel/cmake/modules)
if(NOT FEELPP_VERSION_STRING OR FEELPP_VERSION_STRING VERSION_LESS FEELPP_PROJECT_MIN_SDK)
  message(FATAL_ERROR
    "Feel++ ${FEELPP_PROJECT_MIN_SDK} or newer is required. Found '${FEELPP_VERSION_STRING}'.")
endif()

if(FEELPP_PROJECT_ENABLE_TESTS AND FEELPP_PROJECT_ENABLE_CPP)
  enable_testing()
  if(NOT TARGET check)
    add_custom_target(check)
  endif()
endif()

set(EXTRA_VERSION "-preview.1")
set(PROJECT_SHORTNAME "fp")
add_subdirectory(src)

# The wheel contains the extension and its Python package only.
if(SKBUILD)
  return()
endif()

# Package versioning (separate from software version)
# This allows for package updates without changing software version

# Allow override from environment or command line
if(DEFINED ENV{PACKAGE_REVISION})
  set(PACKAGE_REVISION "$ENV{PACKAGE_REVISION}")
elseif(DEFINED ENV{GITHUB_RUN_NUMBER})
  # Better versioning schemes based on context
  if(DEFINED ENV{GITHUB_REF_TYPE} AND "$ENV{GITHUB_REF_TYPE}" STREQUAL "tag")
    # For tagged releases: use build number (e.g., v4.0.0 -> 4.0.0-preview.1-1)
    set(PACKAGE_REVISION "1")
  elseif(DEFINED ENV{GITHUB_REF_NAME} AND "$ENV{GITHUB_REF_NAME}" STREQUAL "master")
    # For master branch: use date-based revision (e.g., 4.0.0-preview.1-20250928.1)
    string(TIMESTAMP DATE_REVISION "%Y%m%d")
    math(EXPR DAILY_BUILD "$ENV{GITHUB_RUN_NUMBER} % 100")  # Daily build number (0-99)
    set(PACKAGE_REVISION "${DATE_REVISION}.${DAILY_BUILD}")
  else()
    # For PR/other branches: use short SHA + run number mod 1000
    if(DEFINED ENV{GITHUB_SHA})
      string(SUBSTRING "$ENV{GITHUB_SHA}" 0 7 SHORT_SHA)
      math(EXPR SHORT_RUN "$ENV{GITHUB_RUN_NUMBER} % 1000")
      set(PACKAGE_REVISION "git${SHORT_SHA}.${SHORT_RUN}")
    else()
      math(EXPR SHORT_RUN "$ENV{GITHUB_RUN_NUMBER} % 1000")
      set(PACKAGE_REVISION "${SHORT_RUN}")
    endif()
  endif()
else()
  set(PACKAGE_REVISION "1")
endif()

# Package epoch (rarely used, for version downgrades)
if(DEFINED ENV{PACKAGE_EPOCH})
  set(PACKAGE_EPOCH "$ENV{PACKAGE_EPOCH}")
else()
  set(PACKAGE_EPOCH "")
endif()

# Construct full package version following Debian policy
if(PACKAGE_EPOCH AND NOT PACKAGE_EPOCH STREQUAL "")
  set(FULL_PACKAGE_VERSION "${PACKAGE_EPOCH}:${PROJECT_VERSION}${EXTRA_VERSION}-${PACKAGE_REVISION}")
else()
  set(FULL_PACKAGE_VERSION "${PROJECT_VERSION}${EXTRA_VERSION}-${PACKAGE_REVISION}")
endif()

# Versioning information
message(STATUS "[feelpp-project] Software Version: ${PROJECT_VERSION}${EXTRA_VERSION}")
message(STATUS "[feelpp-project] Package Version: ${FULL_PACKAGE_VERSION}")
message(STATUS "[feelpp-project] Package Revision: ${PACKAGE_REVISION}")
if(DEFINED ENV{GITHUB_REF_TYPE})
  message(STATUS "[feelpp-project] Build Context: $ENV{GITHUB_REF_TYPE} ($ENV{GITHUB_REF_NAME})")
endif()

# extra ignored files
list(APPEND CPACK_SOURCE_IGNORE_FILES
  .git
  .gitignore
  .travis.yml
  .appveyor.yml
  )

# Map CMAKE_SYSTEM_PROCESSOR to Debian architecture names early
if(CMAKE_SYSTEM_PROCESSOR MATCHES "x86_64|amd64")
  set(DEBIAN_ARCH "amd64")
elseif(CMAKE_SYSTEM_PROCESSOR MATCHES "aarch64|arm64")
  set(DEBIAN_ARCH "arm64")
elseif(CMAKE_SYSTEM_PROCESSOR MATCHES "armv7|armhf")
  set(DEBIAN_ARCH "armhf")
else()
  set(DEBIAN_ARCH "${CMAKE_SYSTEM_PROCESSOR}")
endif()

set(CPACK_PACKAGE_NAME "${PROJECT_NAME}")
set(CPACK_SOURCE_PACKAGE_FILE_NAME "${PROJECT_NAME}-${PROJECT_VERSION}${EXTRA_VERSION}")

# Use Debian-style package naming with package revision
set(CPACK_PACKAGE_FILE_NAME "${PROJECT_NAME}_${FULL_PACKAGE_VERSION}_${DEBIAN_ARCH}")
set(CPACK_PACKAGE_DIRECTORY "${PROJECT_BINARY_DIR}/assets")
set(CPACK_PACKAGE_DESCRIPTION_SUMMARY "Cemosis feelpp-project template application")
set(CPACK_PACKAGE_DESCRIPTION "Cemosis provides a Feel++ template application.")
set(CPACK_PACKAGE_VENDOR "Cemosis")
set(CPACK_PACKAGE_CONTACT "Christophe Prud'homme <christophe.prudhomme@cemosis.fr>")
set(CPACK_PACKAGE_VERSION_MAJOR "${PROJECT_VERSION_MAJOR}")
set(CPACK_PACKAGE_VERSION_MINOR "${PROJECT_VERSION_MINOR}")
set(CPACK_PACKAGE_VERSION_PATCH "${PROJECT_VERSION_PATCH}")

set(CPACK_GENERATOR "TGZ;DEB")
set(CPACK_SOURCE_GENERATOR "TGZ")

# Debian-specific packaging configuration
set(CPACK_DEBIAN_PACKAGE_NAME "${PROJECT_NAME}")
set(CPACK_DEBIAN_PACKAGE_MAINTAINER "${CPACK_PACKAGE_CONTACT}")
set(CPACK_DEBIAN_PACKAGE_ARCHITECTURE "${DEBIAN_ARCH}")

# Match dependencies to the binaries installed by this configuration.
set(runtime_packages "libfeelpp1 (>= ${FEELPP_PROJECT_MIN_SDK})")
if(TARGET feelpp_${PROJECT_SHORTNAME}_toolbox)
  list(APPEND runtime_packages "libfeelpp-toolboxes1-electric (>= ${FEELPP_PROJECT_MIN_SDK})")
endif()
if(FEELPP_PROJECT_ENABLE_PYTHON)
  list(APPEND runtime_packages "python3-feelpp (>= ${FEELPP_PROJECT_MIN_SDK})" python3-mpi4py)
endif()
list(JOIN runtime_packages ", " CPACK_DEBIAN_PACKAGE_DEPENDS)

set(CPACK_DEBIAN_PACKAGE_DESCRIPTION_SUMMARY "${CPACK_PACKAGE_DESCRIPTION_SUMMARY}")
set(CPACK_DEBIAN_PACKAGE_DESCRIPTION "${CPACK_PACKAGE_DESCRIPTION}")
set(CPACK_DEBIAN_PACKAGE_PRIORITY "optional")
set(CPACK_DEBIAN_PACKAGE_SECTION "science")
set(CPACK_DEBIAN_PACKAGE_VERSION "${FULL_PACKAGE_VERSION}")

# Additional Debian package metadata
set(CPACK_DEBIAN_PACKAGE_HOMEPAGE "https://github.com/feelpp/feelpp-project")
set(CPACK_DEBIAN_PACKAGE_SHLIBDEPS ON)  # Automatically detect shared library dependencies

# set(CPACK_DEBIAN_PACKAGE_CONTROL_EXTRA "${CMAKE_SOURCE_DIR}/cmake/debian/postinst")
  
include(CPack)


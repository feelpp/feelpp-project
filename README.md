# Feel++ Template Project

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.12762669.svg)](https://doi.org/10.5281/zenodo.12762669)
![GitHub Release](https://img.shields.io/github/v/release/feelpp/feelpp-project)
![CI](https://github.com/feelpp/feelpp-project/workflows/CI/badge.svg)

Build a finite-element application with the Feel++ 0.112.0 SDK.
The examples solve heat transfer on a fin and an electric potential problem on a square.
The project and its SDK have independent version numbers.

## Check the examples without a native build

From the repository root, use [uv](https://docs.astral.sh/uv/) with Python 3.10 or later.
These tests read the CFG, JSON and geometry files without importing the solver.

```bash
PYTHONPATH=src/python uv run --no-project --no-build --with 'pytest>=7' python -m pytest -q tests
```

## Install the SDK

The reference environment is Ubuntu 24.04 on x86-64.
Open the repository in a [Dev Container](https://feelpp.github.io/feelpp-project/feelpp-project/quickstart.html) or use a native installation.
Follow the [signed APT repository instructions](https://docs.feelpp.org/user/latest/install/get.html#apt) for Noble.
Then install the SDK and the system Python bindings from the same release.

```bash
sudo apt install libfeelpp-dev=0.112.0-1 libfeelpp-toolboxes1-all-dev=0.112.0-1 \
  python3-feelpp=0.112.0-1 python3-dev python3-mpi4py pybind11-dev \
  cmake ninja-build clang rsync
/usr/bin/python3 -c 'import feelpp.core'
```

For a custom installation, set `FEELPP_DIR` to the SDK prefix and use the same C++23 compiler, MPI implementation and Python ABI as the SDK.

## Build and run the applications

The default preset builds the Laplacian executable, the Electric example when its target is available, and the Python extension.
To build the applications alone, add `-DFEELPP_PROJECT_ENABLE_PYTHON=OFF` when configuring.

```bash
cmake --preset default -DPython_EXECUTABLE=/usr/bin/python3
cmake --build --preset default
ctest --preset default
cmake --install build/default
build/default/install/bin/feelpp_fp_laplacian --config-file src/cases/laplacian/fin/fin4/fin2d.cfg
build/default/install/bin/feelpp_fp_toolbox --config-file src/cases/electric/2d.cfg
```

For the electric example, compare the computed potential with `sin(x*y)` using the L2 and H1 errors.
To omit that example, configure with `-DFEELPP_PROJECT_ENABLE_TOOLBOXES=OFF`.
See the [CMake guide](https://feelpp.github.io/feelpp-project/feelpp-project/env/cmake.html) for all build options.

## Install the Python package

The Python wheel builds the native Laplacian extension only.
The virtual environment shares the system bindings and MPI stack.

```bash
uv venv --python /usr/bin/python3 --system-site-packages
uv build --wheel --python .venv/bin/python
uv pip install --python .venv/bin/python dist/*.whl
.venv/bin/python -I -c 'from feelpp.project import laplacian'
```

Install the optional notebook dependencies with `uv pip install --python .venv/bin/python -r pyproject.toml --extra docs`.
See the [thermal fin notebook](https://feelpp.github.io/feelpp-project/feelpp-project/examples/fin.html) for a complete solver call.

## Package the application

On Ubuntu 24.04, create a Debian package from the default build and use its directory as the Docker build context.

```bash
cmake --build --preset default --target package
docker build -f Dockerfile -t feelpp-project:local build/default/assets
docker run --rm feelpp-project:local feelpp_fp_laplacian --help
```

The Dockerfile selects the Noble image for Feel++ 0.112.0 and installs the local package.
GitHub Actions uses the Debian artifact from the same workflow run.
See [the CI guide](https://feelpp.github.io/feelpp-project/feelpp-project/env/githubactions.html) for the available checks.

## Start a new project

Create a repository from this template.
If initialization has not already renamed it, run `./rename.sh your-project-name` once in a clean checkout and review the diff.
Check your repository URLs, executable prefix and Python import path before publishing.

## Contributing

Open an issue for the change, add a focused test, and explain which checks you ran in your pull request.
Update `README.adoc` and regenerate `README.md` with `npx downdoc@1.1.0-stable README.adoc` for the Python package metadata.

## License

See [LICENSE](LICENSE) and the notices in individual source files.

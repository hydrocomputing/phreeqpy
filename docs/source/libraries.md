# Using another version of PHREEQC

PhreeqPy already contains PHREEQC: the **default library** from the installed package
`phreeqcrm`. You need this page only if

* you need a certain version of PHREEQC, for example to reproduce older results,
* you changed the source code of PHREEQC, or
* you use [PhreeqPy-Slim](slim.md), which has no default library.

Then [download](#downloading-a-library) or [compile](#compiling-a-library) a library and
give its full path to `IPhreeqc`:

```python
phreeqc = IPhreeqc(dll_path="/path/to/libiphreeqc.so")
```

To use it in all your programs without writing the path into each one, see
[Settings](settings.md).

The library only affects `IPhreeqc`. [PhreeqcRM](phreeqcrm.ipynb) always uses
`phreeqcrm`.

## Downloading a library

The library collection contains prebuilt libraries. Show the ones for your platform and
download the newest one or a certain version:

```shell
phreeqpy list
phreeqpy download
phreeqpy download 3.8.6
```

This prints the path of the library, but does not change any settings. Use the path as
shown above.

These versions are available:

| Platform | Versions |
| --- | --- |
| `linux-64` | 3.7.3, 3.8.6, 3.9.0 |
| `linux-aarch64` | 3.7.3, 3.8.6, 3.9.0 |
| `win-64` | 3.7.3, 3.8.6, 3.9.0 |
| `osx-64` | 3.7.1, 3.7.3, 3.8.6, 3.9.0 |
| `osx-arm64` | 3.7.3, 3.8.6, 3.9.0 |

They need at least these systems:

| Platform | 3.8.6 and 3.9.0 | 3.7.1 and 3.7.3 |
| --- | --- | --- |
| `linux-64` | glibc 2.14, `libstdc++` of GCC 5 | glibc 2.29, `libstdc++` of GCC 5 |
| `linux-aarch64` | glibc 2.17, `libstdc++` of GCC 5 | glibc 2.29, `libstdc++` of GCC 11 |
| `win-64` | no other software | Microsoft Visual C++ Redistributable |
| `osx-64` | macOS 11 | macOS 10.9 |
| `osx-arm64` | macOS 11 | macOS 11 |

:::{note}
The Linux libraries do not work on Alpine Linux and other systems with musl instead of
glibc, although `phreeqpy list` shows them there. Use the default library, because
`phreeqcrm` is available for these systems, or compile the library yourself.
:::

## Compiling a library

You need a C++ compiler and [CMake](https://cmake.org). Download the source code from
the [releases of IPhreeqc](https://github.com/phreeqc-dev/iphreeqc/releases) and compile
it, for example version 3.9.0:

```shell
curl -LO https://github.com/phreeqc-dev/iphreeqc/releases/download/v3.9.0/iphreeqc-3.9.0-17591.tar.gz
tar -xzf iphreeqc-3.9.0-17591.tar.gz
cmake -S iphreeqc-3.9.0-17591 -B build -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=ON -DBUILD_TESTING=OFF
cmake --build build --config Release --target IPhreeqc --parallel
```

The library is

* `build/libIPhreeqc.so` on Linux,
* `build/libIPhreeqc.dylib` on macOS, and
* `build\Release\IPhreeqc.dll` on Windows with Visual Studio.

Python and the library must be built for the same kind of processor. A 32-bit Python
needs a 32-bit library.

This should also work for platforms without a prebuilt library, such as a 32-bit
Raspberry Pi, but has not been tested there. On a computer with little memory, omit
`--parallel`. Please
[tell us](https://github.com/hydrocomputing/phreeqpy/issues) about your experience.

## Differences between versions

Results can differ between versions of PHREEQC, mainly because the databases change. To
reproduce older results, use the library and the database of the same version. The
source code of IPhreeqc contains the databases in the directory `database`.

IPhreeqc 3.7.1 and 3.7.3
[cannot read some of the included databases](databases.md#older-libraries).

# Command line

The command `phreeqpy` helps you to use [another version of PHREEQC](libraries.md) and
shows what PhreeqPy uses. You do not need it for normal work with PhreeqPy. If your shell does not
find it, use `python -m phreeqpy` instead.

## `phreeqpy list`

Shows the libraries in the [library collection](libraries.md#downloading-a-library) for
your platform:

```console
$ phreeqpy list
IPhreeqc libraries for osx-arm64:
  3.7.3      1.0 MB
  3.8.6      1.0 MB
  3.9.0      1.0 MB  (newest)
```

## `phreeqpy download`

Downloads the newest library or the given version, checks it, and shows how to use it:

```console
$ phreeqpy download 3.8.6
/Users/me/.phreeqpy/dlls/3.8.6/osx-arm64/libiphreeqc-3.8.6.dylib

Use this library in one of these ways:

* In Python: IPhreeqc(dll_path='/Users/me/.phreeqpy/dlls/3.8.6/osx-arm64/libiphreeqc-3.8.6.dylib')
* Set the environment variable PHREEQPY_DLL_PATH to this path.
* For all programs, write this into /Users/me/.phreeqpy/phreeqpy.toml:

[iphreeqc]
dll_path = '/Users/me/.phreeqpy/dlls/3.8.6/osx-arm64/libiphreeqc-3.8.6.dylib'
```

It does not change any settings. If the file already exists, it is kept and not
downloaded again. To get a new copy, delete the file first.

## `phreeqpy info`

Shows which library and database are used, and in parentheses where this was set:

```console
$ phreeqpy info
Package:   phreeqpy 0.7.1
Python:    3.14.11 (/Users/me/project/.pixi/envs/default/bin/python)
Platform:  osx-arm64
Settings:  /Users/me/.phreeqpy/phreeqpy.toml (does not exist)
Library:   /Users/me/project/.pixi/envs/default/lib/python3.14/site-packages/phreeqcrm/_phreeqcrm.cpython-314-darwin.so (from: phreeqcrm)
Database:  /Users/me/project/.pixi/envs/default/lib/python3.14/site-packages/phreeqpy/databases/phreeqc.dat (from: included)
```

The database is the one that `IPhreeqc(auto_load_database=True)` loads. The command
does not check that the library can be loaded.

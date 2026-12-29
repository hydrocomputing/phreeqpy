# Settings

PhreeqPy works without any settings. Use them if you want a different IPhreeqc library or
database without writing its path into each program.

## Order

PhreeqPy uses the first of these that it finds:

| | IPhreeqc library | Database |
| --- | --- | --- |
| 1. In Python | `IPhreeqc(dll_path=...)` | `load_database(...)` |
| 2. Environment variable | `PHREEQPY_DLL_PATH` | `PHREEQPY_DATABASE_PATH` |
| 3. Settings file | `dll_path` | `database_path` |
| 4. Without settings | default library from `phreeqcrm` | included `phreeqc.dat` |

For the database, rows 2 to 4 apply to `IPhreeqc(auto_load_database=True)`.

A path must be the full path of an existing file. If it is wrong, you get a
`FileNotFoundError`. PhreeqPy does not try the next one, so you never work with a
different file from the one you chose.

The command [`phreeqpy info`](command-line.md) shows which library and database are used
and where they were set.

## Settings file

The settings file is `.phreeqpy/phreeqpy.toml` in your home directory. It applies to all
your programs that use PhreeqPy. PhreeqPy never creates or changes it. To use it, create
the directory, if it does not exist, and the file with a text editor. Both entries are
optional.

On Linux and macOS:

```toml
[iphreeqc]
dll_path = '/path/to/libiphreeqc.so'
database_path = '/path/to/phreeqc.dat'
```

On Windows, for example in `C:\Users\Name\.phreeqpy\phreeqpy.toml`:

```toml
[iphreeqc]
dll_path = 'C:\path\to\IPhreeqc.dll'
database_path = 'C:\path\to\phreeqc.dat'
```

:::{note}
Use single quotes for Windows paths, as shown here. In double quotes, TOML treats a
backslash as the start of a special character, as Python does in normal strings. For
example, `"C:\Users"` is an error, because `\U` starts a Unicode character.
:::

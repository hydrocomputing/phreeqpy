# Databases

PHREEQC needs a database with thermodynamic data. `IPhreeqc(auto_load_database=True)`
loads the included `phreeqc.dat`. You need this page only if you want another database.

PhreeqPy contains the databases of IPhreeqc 3.9.0, unchanged. They come with the
[notice of the USGS](https://github.com/hydrocomputing/phreeqpy/blob/main/NOTICE-PHREEQC).

## Loading another database

Create the instance without `auto_load_database` and load the database yourself:

```python
from phreeqpy.databases import get_database_path
from phreeqpy.iphreeqc.phreeqc_dll import IPhreeqc

phreeqc = IPhreeqc()
phreeqc.load_database(get_database_path("wateq4f.dat"))
```

For your own file, use its path instead: `phreeqc.load_database("/path/to/my.dat")`.

Loading a database removes everything that was defined before, such as solutions.

To make `auto_load_database=True` load another database in all your programs, see
[Settings](settings.md).

## Included databases

`phreeqpy.databases.DATABASES` contains all names:

```python
>>> from phreeqpy.databases import DATABASES
>>> len(DATABASES)
21
>>> DATABASES[:3]
('Amm.dat', 'ColdChem.dat', 'Concrete_PHR.dat')
```

The comments at the beginning of most files describe their content and sources.

`Concrete_PHR.dat` and `Concrete_PZ.dat` are not complete databases but additions to
`phreeqc.dat` and `pitzer.dat`. Load the other database first and then run the
addition:

```python
phreeqc.load_database(get_database_path("pitzer.dat"))
addition = get_database_path("Concrete_PZ.dat")
phreeqc.run_string(addition.read_text(encoding="latin-1"))
```

## Older libraries

IPhreeqc 3.7.1 and 3.7.3 cannot read `Amm.dat`, `phreeqc.dat`, `phreeqc_rates.dat`,
`pitzer.dat`, and `stimela.dat` from PhreeqPy. With these versions, use `wateq4f.dat` or
the databases that belong to them.

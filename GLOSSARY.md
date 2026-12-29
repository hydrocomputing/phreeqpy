# PhreeqPy

Python tools for the geochemical simulation program PHREEQC. This glossary
fixes the terms used in the code, the documentation, and the issues.

## Language

### Libraries

**IPhreeqc library**:
A compiled shared library that offers the IPhreeqc C interface to PHREEQC,
regardless of the operating system it was built for.
_Avoid_: DLL (except in existing names), shared object, binary

**Default library**:
The IPhreeqc library used when the user does not choose one. It is the one
contained in the installed `phreeqcrm` package, so PhreeqPy-Slim has none.
_Avoid_: Bundled library, built-in library

**Custom library**:
An IPhreeqc library that the user chooses instead of the default library,
whether self-compiled or taken from the library collection.
_Avoid_: Own DLL, external library

**Library collection**:
The prebuilt IPhreeqc libraries offered for download, for users who need a
different PHREEQC version or platform than the default library provides.
_Avoid_: DLL server, DLL repository

**Database**:
A PHREEQC file with thermodynamic data, such as `phreeqc.dat`.
_Avoid_: Data file

### Packages

**PhreeqPy**:
The package `phreeqpy`, complete with everything needed for IPhreeqc and
PhreeqcRM.
_Avoid_: Full version, PhreeqPy-Full

**PhreeqPy-Slim**:
The package `phreeqpy-slim`, which contains the same code and databases as
PhreeqPy but requires no other package. The user supplies a custom library.
_Avoid_: Core, light, minimal version

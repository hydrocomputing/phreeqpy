# Use the IPhreeqc library from phreeqcrm

PhreeqPy used to ship IPhreeqc libraries for all platforms in one package, which
grew with every platform and PHREEQC version. The compiled module of the
`phreeqcrm` package also exports the IPhreeqc C interface, so PhreeqPy depends on
`phreeqcrm` and loads that module by default. Users can still choose a custom
library, for example for another PHREEQC version. On platforms without
`phreeqcrm`, they can use PhreeqPy-Slim, which has no default library
([ADR 0002](0002-build-slim-as-a-second-complete-package.md)).

## Considered Options

- **Keep shipping the libraries**: rejected because every user downloads the
  libraries of all platforms.
- **Download a library on demand**: rejected as the default because a fresh
  installation would not work offline or without an extra step. It remains
  available as a way to get a custom library.

## Consequences

`phreeqcrm` does not promise to export the IPhreeqc C interface. The tests must
therefore check it on every supported platform, so that a change is noticed
before a release.

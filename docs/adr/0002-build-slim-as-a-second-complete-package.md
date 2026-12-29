# Build PhreeqPy-Slim as a second complete package

Some users need PhreeqPy without any dependencies, for example on platforms
without `phreeqcrm`. We build two complete packages, `phreeqpy` and
`phreeqpy-slim`, from the same source and with the same version. They differ only
in their name and their dependencies.

## Considered Options

- **`phreeqpy` as a thin package that requires `phreeqpy-slim`**: rejected
  because it breaks existing installations. In a test, upgrading from a complete
  `phreeqpy` with pip installed the files of the slim package first and then
  deleted them together with the old version.
- **Optional dependencies, `phreeqpy[rm]`**: rejected because a plain
  `pip install phreeqpy` would then have no default library.

## Consequences

Both packages provide the module `phreeqpy`, and pip does not prevent installing
both. The documentation must tell users to install only one of them.

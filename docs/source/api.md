# API

## IPhreeqc

```{eval-rst}
.. autoclass:: phreeqpy.iphreeqc.phreeqc_dll.IPhreeqc
   :members:
   :special-members: __init__

.. autoexception:: phreeqpy.iphreeqc.phreeqc_dll.PhreeqcException
```

## PhreeqcRM

```{eval-rst}
.. autoclass:: phreeqpy.phreeqcrm.rm_model.PhreeqcRMModel
   :members:

.. autoclass:: phreeqpy.phreeqcrm.rm_model.Concentrations
   :members:

.. autoclass:: phreeqpy.phreeqcrm.rm_model.RMVariables
   :members:

.. autoclass:: phreeqpy.phreeqcrm.rm_model.RMVariable
   :members:

.. autoclass:: phreeqpy.phreeqcrm.rm_model.BMIPhreeqcRM
```

## Databases

```{eval-rst}
.. automodule:: phreeqpy.databases
   :members:
```

## Library collection

The [command](https://github.com/hydrocomputing/phreeqpy#phreeqpy-slim) `phreeqpy`
uses these functions.

```{eval-rst}
.. automodule:: phreeqpy.iphreeqc.collection
   :members: list_libraries, download_library, get_platform, Library, CollectionError
```

## COM server

:::{warning}
Version 1.0 of PhreeqPy will remove this module. Use
{py:class}`phreeqpy.iphreeqc.phreeqc_dll.IPhreeqc` instead, which works on all
platforms.
:::

```{eval-rst}
.. autoclass:: phreeqpy.iphreeqc.phreeqc_com.IPhreeqc
   :members:
```

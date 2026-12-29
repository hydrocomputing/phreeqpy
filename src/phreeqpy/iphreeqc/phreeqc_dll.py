"""
Access PHREEQC-DLL via ctypes.

This is exchangeable with the COM interface.
"""

import ctypes
import errno
import os
import sys
from pathlib import Path

from phreeqpy.databases import find_database
from phreeqpy.iphreeqc.library import find_library


class IPhreeqc:
    """An instance of PHREEQC, accessed through an IPhreeqc library."""

    # All methods in `method_mapping` are added dynamically.
    # Therefore, pylint complains.
    # pylint: disable-msg=E1101
    def __init__(self, dll_path=None, auto_load_database=False):
        """
        Load the IPhreeqc library and create an IPhreeqc instance.

        The library is the first of these that is set:

        1. the argument `dll_path`
        2. the environment variable `PHREEQPY_DLL_PATH`
        3. `dll_path` in the section `[iphreeqc]` of `~/.phreeqpy/phreeqpy.toml`
        4. the default library, which is part of the package `phreeqcrm`

        If `auto_load_database` is true, this also loads a database, the first of:

        1. the environment variable `PHREEQPY_DATABASE_PATH`
        2. `database_path` in the same section of this file
        3. the included `phreeqc.dat`

        Raises `FileNotFoundError` if a path that was set is not an existing file.
        """
        library, library_source = find_library(dll_path)
        phreeqc = ctypes.cdll.LoadLibrary(str(library))
        c_int = ctypes.c_int
        method_mapping = [
            (
                "_accumulate_line",
                phreeqc.AccumulateLine,
                [c_int, ctypes.c_char_p],
                c_int,
            ),
            ("_add_error", phreeqc.AddError, [c_int, ctypes.c_char_p], c_int),
            (
                "_add_warning",
                phreeqc.AddWarning,
                [c_int, ctypes.c_char_p],
                c_int,
            ),
            (
                "_clear_accumlated_lines",
                phreeqc.ClearAccumulatedLines,
                [c_int],
                c_int,
            ),
            (
                "_create_iphreeqc",
                phreeqc.CreateIPhreeqc,
                [ctypes.c_void_p],
                c_int,
            ),
            ("_destroy_iphreeqc", phreeqc.DestroyIPhreeqc, [c_int], c_int),
            (
                "_get_component",
                phreeqc.GetComponent,
                [c_int, c_int],
                ctypes.c_char_p,
            ),
            ("_get_component_count", phreeqc.GetComponentCount, [c_int], c_int),
            (
                "_get_error_string",
                phreeqc.GetErrorString,
                [c_int],
                ctypes.c_char_p,
            ),
            (
                "_get_selected_output_column_count",
                phreeqc.GetSelectedOutputColumnCount,
                [c_int],
                c_int,
            ),
            (
                "_get_selected_output_row_count",
                phreeqc.GetSelectedOutputRowCount,
                [c_int],
                c_int,
            ),
            (
                "_get_value",
                phreeqc.GetSelectedOutputValue,
                [c_int, c_int, c_int, ctypes.POINTER(VAR)],
                c_int,
            ),
            (
                "_load_database",
                phreeqc.LoadDatabase,
                [c_int, ctypes.c_char_p],
                c_int,
            ),
            (
                "_load_database_string",
                phreeqc.LoadDatabaseString,
                [c_int, ctypes.c_char_p],
                c_int,
            ),
            ("_run_string", phreeqc.RunString, [c_int, ctypes.c_char_p], c_int),
            (
                "_set_selected_output_file_on",
                phreeqc.SetSelectedOutputFileOn,
                [c_int, c_int],
                c_int,
            ),
            (
                "_set_output_file_on",
                phreeqc.SetOutputFileOn,
                [c_int, c_int],
                c_int,
            ),
        ]
        for name, com_obj, argtypes, restype in method_mapping:
            com_obj.argtypes = argtypes
            com_obj.restype = restype
            setattr(self, name, com_obj)
        self.var = VAR()
        self.phc_error_count = 0
        self.phc_warning_count = 0
        self.phc_database_error_count = 0
        self.id_ = self.create_iphreeqc()
        if auto_load_database:
            database, source = find_database()
            try:
                self.load_database(database)
            except PhreeqcException as err:
                err.add_note(
                    f"Database: {database} (from: {source})\n"
                    f"Library: {library} (from: {library_source})\n"
                    "Older libraries, such as IPhreeqc 3.7.3, cannot read some of the "
                    "included databases."
                )
                raise

    @staticmethod
    def raise_ipq_error(error_code):
        """There was an error, raise an exception."""
        error_types = {
            0: "ok",
            -1: "out of memory",
            -2: "bad value",
            -3: "invalid argument type",
            -4: "invalid row",
            -5: "invalid_column",
            -6: "invalid instance id",
        }
        error_type = error_types[error_code]
        if error_type:
            raise PhreeqcException(error_type)

    def raise_string_error(self, errors):
        """Raise an exception with message from IPhreeqc error."""
        if errors > 1:
            msg = f"{errors} errors occurred.\n"
        elif errors == 1:
            msg = "An error occurred.\n"
        else:
            msg = "Wrong error number."
        raise PhreeqcException(msg + self.get_error_string())

    def accumulate_line(self, line):
        """Add a line to the input buffer."""
        errors = self._accumulate_line(self.id_, line.encode("utf-8"))
        if errors != 0:
            self.raise_string_error(errors)

    def add_error(self, phc_error_msg):
        """Add an error message to Phreeqc."""
        errors = self._add_error(self.id_, phc_error_msg.encode("utf-8"))
        if errors < 0:
            self.raise_string_error(errors)
        else:
            self.phc_error_count = errors

    def add_warning(self, phc_warn_msg):
        """Add a warning message to Phreeqc."""
        errors = self._add_warning(self.id_, phc_warn_msg.encode("utf-8"))
        if errors < 0:
            self.raise_string_error(errors)
        else:
            self.phc_warning_count = errors

    def clear_accumlated_lines(self):
        """Clear the input buffer."""
        errors = self._clear_accumlated_lines(self.id_)
        if errors != 0:
            self.raise_string_error(errors)

    @property
    def column_count(self):
        """Number of columns in selected output."""
        return self._get_selected_output_column_count(self.id_)

    def create_iphreeqc(self):
        """Create an IPhreeqc instance and return its id.

        Creating an object of this class already does this.
        """
        error_code = self._create_iphreeqc(ctypes.c_void_p())
        if error_code < 0:
            self.raise_ipq_error(error_code)
        id_ = error_code
        return id_

    def destroy_iphreeqc(self):
        """Delete the current instance of IPhreeqc."""
        error_code = self._destroy_iphreeqc(self.id_)
        if error_code < 0:
            self.raise_ipq_error(error_code)

    def get_component(self, index):
        """Return the name of one component."""
        component = self._get_component(self.id_, index).decode("utf-8")
        if not component:
            raise IndexError(f"No component for index {index}")
        return component

    @property
    def component_count(self):
        """Number of components."""
        return self._get_component_count(self.id_)

    def get_component_list(self):
        """Return all component names."""
        get_component = self.get_component
        return [get_component(index) for index in range(self.component_count)]

    def get_error_string(self):
        """Return the error messages of the last call."""
        # The message can quote input that is not UTF-8.
        return self._get_error_string(self.id_).decode("utf-8", errors="replace")

    def get_selected_output_value(self, row, col):
        """Return one value from selected output.

        Rows and columns count from 0. Row 0 contains the headings.
        """
        error_code = self._get_value(self.id_, row, col, self.var)
        if error_code != 0:
            self.raise_ipq_error(error_code)
        type_ = self.var.type
        value = self.var.value
        if type_ == 3:
            val = value.double_value
        elif type_ == 2:
            val = value.long_value
        elif type_ == 4:
            val = value.string_value.decode("utf-8")
        elif type_ == 0:
            val = None
        if type_ == 1:
            self.raise_ipq_error(value.error_code)
        return val

    def get_selected_output_array(self):
        """Return selected output as a list of rows.

        The first row contains the headings.
        """
        nrows = self.row_count
        ncols = self.column_count
        results = []
        for row in range(nrows):
            result_row = []
            for col in range(ncols):
                result_row.append(self.get_selected_output_value(row, col))
            results.append(result_row)
        return results

    def get_selected_output_row(self, row):
        """Return one row of selected output as a list.

        Row 0 contains the headings. Negative numbers count from the end.
        """
        if row < 0:
            row = self.row_count + row
        ncols = self.column_count
        results = []
        for col in range(ncols):
            results.append(self.get_selected_output_value(row, col))
        return results

    def get_selected_output_column(self, col):
        """Return one column of selected output as a list.

        The first value is the heading. Negative numbers count from the end.
        """
        if col < 0:
            col = self.column_count + col
        nrows = self.row_count
        results = []
        for row in range(nrows):
            results.append(self.get_selected_output_value(row, col))
        return results

    def set_selected_output_file_off(self):
        """Turn off writing to the selected output file."""
        self._set_selected_output_file_on(self.id_, 0)

    def set_selected_output_file_on(self):
        """Turn on writing to the selected output file."""
        self._set_selected_output_file_on(self.id_, 1)

    def set_output_file_off(self):
        """Turn off writing to the output file."""
        self._set_output_file_on(self.id_, 0)

    def set_output_file_on(self):
        """Turn on writing to the output file."""
        self._set_output_file_on(self.id_, 1)

    def load_database(self, database_name):
        """Load a database from the file `database_name`, a string or a `Path`.

        Raises `FileNotFoundError` if there is no such file and
        `PhreeqcException` if there are errors in the database.
        """
        try:
            if sys.platform == "win32":
                # PHREEQC opens files with the ANSI code page.
                encoded_name = os.fspath(database_name).encode("mbcs")
            else:
                encoded_name = os.fsencode(database_name)
        except UnicodeEncodeError:
            # PHREEQC cannot open this path, but Python can.
            content = Path(database_name).read_bytes()
            errors = self._load_database_string(self.id_, content)
        else:
            errors = self._load_database(self.id_, encoded_name)
        self.phc_database_error_count = errors
        if errors != 0:
            if not Path(database_name).is_file():
                raise FileNotFoundError(
                    errno.ENOENT, os.strerror(errno.ENOENT), str(database_name)
                )
            self.raise_string_error(errors)

    def load_database_string(self, input_string):
        """Load a database from a string.

        Raises `PhreeqcException` if there are errors in the database.
        """
        errors = self._load_database_string(
            self.id_, ctypes.c_char_p(input_string.encode("utf-8"))
        )
        self.phc_database_error_count = errors
        if errors != 0:
            self.raise_string_error(errors)

    @property
    def row_count(self):
        """Number of rows in selected output, including the headings."""
        return self._get_selected_output_row_count(self.id_)

    def run_string(self, cmd_string):
        """Run PHREEQC input from a string.

        Raises `PhreeqcException` with the message of PHREEQC if there are errors.
        """
        errors = self._run_string(self.id_, ctypes.c_char_p(cmd_string.encode("utf-8")))
        if errors != 0:
            self.raise_string_error(errors)


class VARUNION(ctypes.Union):
    # pylint: disable-msg=R0903
    # no methods
    """
    Union with types.

    See Var.h in PHREEQC source.
    """

    _fields_ = [
        ("long_value", ctypes.c_long),
        ("double_value", ctypes.c_double),
        ("string_value", ctypes.c_char_p),
        ("error_code", ctypes.c_int),
    ]


class VAR(ctypes.Structure):
    # pylint: disable-msg=R0903
    # no methods
    """
    Struct with data type and data values.

    See Var.h in PHREEQC source.
    """

    _fields_ = [("type", ctypes.c_int), ("value", VARUNION)]


class PhreeqcException(Exception):
    """PHREEQC reported an error."""

    pass

"""
New Interface for PHREEQC-COM-Server.

Make it exchangeable with ctypes interface.
"""


class IPhreeqc:
    """
    Wrapper for IPhreeqc COM server.

    It has the methods `load_database()`, `run_string()`,
    `get_selected_output_value()`, `get_selected_output_array()`, and
    `get_component_list()`, which work as in `phreeqc_dll`.
    """

    def __init__(self):
        """Connect with COM server."""
        try:
            from win32com.client import Dispatch
        except ModuleNotFoundError as err:
            raise ModuleNotFoundError(
                "The COM interface needs Windows and the package `pywin32`. "
                "Please install it.",
                name=err.name,
            ) from err

        phreeqc = Dispatch("IPhreeqcCOM.Object")
        self.phreeqc = phreeqc
        method_mapping = [
            (
                "load_database",
                phreeqc.LoadDatabase,
                "Load a database with given file_name.",
            ),
            ("run_string", phreeqc.RunString, "Run PHREEQC input from string."),
            (
                "get_selected_output_value",
                phreeqc.GetSelectedOutputValue,
                "Get one value from selected output at given row and column.",
            ),
            (
                "get_selected_output_array",
                phreeqc.GetSelectedOutputArray,
                "Get all values from selected output.",
            ),
            (
                "get_component_list",
                phreeqc.GetComponentList,
                "Return all component names.",
            ),
        ]
        for name, com_obj, _doc in method_mapping:
            setattr(self, name, com_obj)

    @property
    def row_count(self):
        """Get number of rows in selected output."""
        return self.phreeqc.RowCount()

    @property
    def column_count(self):
        """Get number of columns in selected output."""
        return self.phreeqc.ColumnCount()

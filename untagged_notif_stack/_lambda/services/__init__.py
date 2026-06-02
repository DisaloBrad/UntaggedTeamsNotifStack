import os
import importlib
import inspect

__all__ = []

# Get the current directory (services/)
package_dir = os.path.dirname(__file__)

for filename in os.listdir(package_dir):
    if filename.endswith(".py") and not filename.startswith("__"):
        module_name = filename[:-3]
        full_module_name = f"{__name__}.{module_name}"

        module = importlib.import_module(full_module_name)

        for name, obj in inspect.getmembers(module, inspect.isfunction):
            globals()[name] = obj
            __all__.append(name)

"""
Module Registry and Automatic Discovery Service.

Scans the modules/ directory at startup, loads metadata.yaml files, and registers
available engineering modules. Supports PyInstaller frozen bundle execution.
"""

from pathlib import Path
from typing import Dict, List, Optional, Type
import importlib
import importlib.util
import sys

from core.metadata.schema import ModuleMetadata
from core.metadata.loader import load_metadata_from_yaml
from core.modules.base import BaseModule


# Preferred display order for built-in modules
PREFERRED_MODULE_ORDER = [
    "ieee_p370_modified_time_gate",
    "s_parameter_deembedding",
]


class ModuleRegistry:
    """
    Singleton registry managing discovered engineering modules.
    """

    def __init__(self):
        self._metadata_map: Dict[str, ModuleMetadata] = {}
        self._module_path_map: Dict[str, Path] = {}
        self._static_class_map: Dict[str, Type[BaseModule]] = {}

    def _register_static_fallbacks(self) -> None:
        """
        Register built-in engineering modules directly as a fallback for
        PyInstaller frozen executables where dynamic folder scanning may not apply.
        """
        if "ieee_p370_modified_time_gate" not in self._metadata_map:
            try:
                from modules.ieee_p370_modified_time_gate.algorithm import IEEEP370ModifiedTimeGateModule
                mod_inst = IEEEP370ModifiedTimeGateModule()
                self._metadata_map[mod_inst.metadata.id] = mod_inst.metadata
                self._static_class_map[mod_inst.metadata.id] = IEEEP370ModifiedTimeGateModule
            except Exception as e:
                print(f"Static fallback registration warning (ieee_p370_modified_time_gate): {e}")

        if "s_parameter_deembedding" not in self._metadata_map:
            try:
                from modules.s_parameter_deembedding.algorithm import SParameterDeembeddingModule
                mod_inst = SParameterDeembeddingModule()
                self._metadata_map[mod_inst.metadata.id] = mod_inst.metadata
                self._static_class_map[mod_inst.metadata.id] = SParameterDeembeddingModule
            except Exception as e:
                print(f"Static fallback registration warning (s_parameter_deembedding): {e}")

    def _ordered_modules(self) -> List[ModuleMetadata]:
        """Return registered modules in a deterministic engineering order."""
        ordered: List[ModuleMetadata] = []
        seen = set()

        for mod_id in PREFERRED_MODULE_ORDER:
            if mod_id in self._metadata_map:
                ordered.append(self._metadata_map[mod_id])
                seen.add(mod_id)

        for mod_id in sorted(self._metadata_map.keys()):
            if mod_id not in seen:
                ordered.append(self._metadata_map[mod_id])

        return ordered

    def discover(self, modules_dir: Path) -> List[ModuleMetadata]:
        """
        Scan a directory for valid engineering modules containing metadata.yaml.
        Falls back to static registration if frozen in PyInstaller bundle.

        Args:
            modules_dir: Path to the root modules directory.

        Returns:
            List of discovered ModuleMetadata instances.
        """
        self._metadata_map.clear()
        self._module_path_map.clear()
        self._static_class_map.clear()

        # Check if modules_dir exists
        if modules_dir.exists() and modules_dir.is_dir():
            for subfolder in sorted(modules_dir.iterdir(), key=lambda p: p.name):
                if subfolder.is_dir() and not subfolder.name.startswith((".", "_")):
                    meta_file = subfolder / "metadata.yaml"
                    if meta_file.is_file():
                        try:
                            metadata = load_metadata_from_yaml(meta_file)
                            self._metadata_map[metadata.id] = metadata
                            self._module_path_map[metadata.id] = subfolder
                        except Exception as e:
                            print(f"Warning: Failed to load module metadata from {meta_file}: {e}")

        # Always ensure fallback static registration for PyInstaller frozen executables
        self._register_static_fallbacks()

        return self._ordered_modules()

    def get_metadata(self, module_id: str) -> Optional[ModuleMetadata]:
        """
        Retrieve metadata for a registered module ID.
        """
        return self._metadata_map.get(module_id)

    def list_modules(self) -> List[ModuleMetadata]:
        """
        List all currently registered modules.
        """
        return self._ordered_modules()

    def load_module_class(self, module_id: str) -> Optional[Type[BaseModule]]:
        """
        Dynamically import or return static BaseModule class for a given module ID.
        """
        if module_id in self._static_class_map:
            return self._static_class_map[module_id]

        if module_id not in self._module_path_map:
            if module_id == "ieee_p370_modified_time_gate":
                try:
                    from modules.ieee_p370_modified_time_gate.algorithm import IEEEP370ModifiedTimeGateModule
                    return IEEEP370ModifiedTimeGateModule
                except Exception:
                    pass
            elif module_id == "s_parameter_deembedding":
                try:
                    from modules.s_parameter_deembedding.algorithm import SParameterDeembeddingModule
                    return SParameterDeembeddingModule
                except Exception:
                    pass
            return None

        module_dir = self._module_path_map[module_id]
        algo_file = module_dir / "algorithm.py"

        if not algo_file.is_file():
            return None

        module_name = f"modules.{module_dir.name}.algorithm"

        if module_name in sys.modules:
            mod = sys.modules[module_name]
        else:
            spec = importlib.util.spec_from_file_location(module_name, str(algo_file))
            if spec is None or spec.loader is None:
                return None
            mod = importlib.util.module_from_spec(spec)
            sys.modules[module_name] = mod
            spec.loader.exec_module(mod)

        # Look for a subclass of BaseModule in the loaded module
        for attr in dir(mod):
            obj = getattr(mod, attr)
            if isinstance(obj, type) and issubclass(obj, BaseModule) and obj is not BaseModule:
                return obj

        return None


# Global registry singleton
registry = ModuleRegistry()

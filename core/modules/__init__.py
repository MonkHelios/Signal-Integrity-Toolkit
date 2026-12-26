"""
Module management and discovery package.
"""

from core.modules.base import BaseModule
from core.modules.discovery import ModuleRegistry, registry

__all__ = ["BaseModule", "ModuleRegistry", "registry"]

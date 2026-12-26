"""
Base class contract for all engineering modules.

Every engineering module in modules/ must implement this contract as specified in
docs/04_MODULE_ARCHITECTURE.md.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from core.metadata.schema import ModuleMetadata


class BaseModule(ABC):
    """
    Abstract base class for all Signal Integrity engineering modules.
    """

    def __init__(self, metadata: ModuleMetadata):
        self.metadata = metadata
        self.parameters: Dict[str, Any] = {}
        self.results: Dict[str, Any] = {}
        self.is_initialized: bool = False
        self.is_executed: bool = False

    @abstractmethod
    def initialize(self, parameters: Dict[str, Any]) -> None:
        """
        Initialize the module with user-provided parameters.

        Args:
            parameters: Dictionary mapping parameter IDs to values.
        """
        self.parameters = parameters
        self.is_initialized = True
        self.is_executed = False

    @abstractmethod
    def validate(self) -> List[Dict[str, Any]]:
        """
        Run input validation checks.

        Returns:
            List of validation dictionaries containing 'severity' ('pass', 'warning', 'error'),
            'name', 'message', and optional 'fix'.
        """
        pass

    @abstractmethod
    def execute(self, progress_callback: Optional[Any] = None) -> Dict[str, Any]:
        """
        Execute the core engineering algorithm.

        Args:
            progress_callback: Optional callback callable(step_id, step_index, total_steps, step_name)

        Returns:
            Dictionary containing computed engineering results (e.g., S-parameter networks).
        """
        pass

    @abstractmethod
    def get_results(self) -> Dict[str, Any]:
        """
        Return intermediate and final engineering results.
        """
        return self.results

    @abstractmethod
    def export(self, format_type: str, output_path: str) -> str:
        """
        Export computed results to the requested format (e.g., 's2p', 'csv', 'png').

        Args:
            format_type: Requested export format string.
            output_path: Target directory or file path.

        Returns:
            Path to exported file.
        """
        pass

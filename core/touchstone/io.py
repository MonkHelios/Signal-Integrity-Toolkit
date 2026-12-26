"""
Touchstone File I/O and Processing Framework.

Provides Touchstone reading, writing, frequency grid inspection, reference impedance
re-normalization, and format verification using scikit-rf (skrf.Network).
"""

from pathlib import Path
from typing import Union, Dict, Any, Tuple, Optional
import numpy as np
import skrf as skrf


class TouchstoneData:
    """
    Wrapper around skrf.Network encapsulating S-parameter frequency data,
    number of ports, reference impedance, and metadata.
    """

    def __init__(self, network: skrf.Network, file_path: Optional[Path] = None):
        self.network = network
        self.file_path = Path(file_path) if file_path else None

    @property
    def name(self) -> str:
        return self.network.name or (self.file_path.stem if self.file_path else "Network")

    @property
    def num_ports(self) -> int:
        return self.network.number_of_ports

    @property
    def frequencies(self) -> np.ndarray:
        """Frequency vector in Hz."""
        return self.network.f

    @property
    def parameters(self) -> np.ndarray:
        """S-parameter tensor of shape (num_ports, num_ports, n_freq)."""
        # skrf stores s as (n_freq, num_ports, num_ports), so transpose to (num_ports, num_ports, n_freq) to match MATLAB format
        return np.transpose(self.network.s, (1, 2, 0))

    @property
    def z0(self) -> np.ndarray:
        """Reference impedance vector or scalar."""
        return self.network.z0

    @property
    def f_min(self) -> float:
        return float(self.network.f[0])

    @property
    def f_max(self) -> float:
        return float(self.network.f[-1])

    @property
    def n_points(self) -> int:
        return len(self.network.f)

    @property
    def df(self) -> float:
        """Frequency step (Hz). Returns 0 if single point or non-uniform."""
        if self.n_points > 1:
            return float(self.network.f[1] - self.network.f[0])
        return 0.0

    def is_uniform(self) -> bool:
        """Check if frequency vector is uniformly spaced."""
        if self.n_points <= 2:
            return True
        diffs = np.diff(self.network.f)
        return bool(np.allclose(diffs, diffs[0], rtol=1e-5, atol=1.0))

    def has_dc(self) -> bool:
        """Check if 0 Hz (DC) point is present."""
        return self.f_min == 0.0

    def renormalize(self, z_new: Union[float, complex, np.ndarray]) -> "TouchstoneData":
        """
        Renormalize reference impedance to z_new.
        """
        net_copy = self.network.copy()
        net_copy.renormalize(z_new)
        return TouchstoneData(net_copy, self.file_path)

    def write_touchstone(self, file_path: Union[str, Path]) -> Path:
        """
        Write network to a Touchstone file (.s2p, .s4p, etc.).
        """
        path = Path(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        self.network.write_touchstone(filename=str(path))
        return path


def load_touchstone(file_path: Union[str, Path]) -> TouchstoneData:
    """
    Load a Touchstone file (.s1p, .s2p, .s4p, etc.) into a TouchstoneData object.

    Args:
        file_path: Path to Touchstone file.

    Returns:
        TouchstoneData object wrapping skrf.Network.
    """
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"Touchstone file not found: {path.absolute()}")

    try:
        net = skrf.Network(str(path))
        return TouchstoneData(net, path)
    except Exception as e:
        raise ValueError(f"Failed to parse Touchstone file {path.name}: {e}")


def create_touchstone_data(
    s_params: np.ndarray,
    frequencies: np.ndarray,
    z0: Union[float, complex, np.ndarray] = 50.0,
    name: str = "CreatedNetwork",
) -> TouchstoneData:
    """
    Create a TouchstoneData instance directly from S-parameter matrix and frequency vector.

    Args:
        s_params: Array of shape (num_ports, num_ports, n_freq) or (n_freq, num_ports, num_ports).
        frequencies: Frequency array in Hz.
        z0: Reference impedance (default 50 ohm).
        name: Network identifier.

    Returns:
        TouchstoneData object.
    """
    frequencies = np.asarray(frequencies, dtype=float)
    s_params = np.asarray(s_params, dtype=complex)

    # Convert shape (num_ports, num_ports, n_freq) -> (n_freq, num_ports, num_ports) if needed
    if s_params.ndim == 3:
        if s_params.shape[2] == len(frequencies):
            s_params = np.transpose(s_params, (2, 0, 1))

    net = skrf.Network(f=frequencies, f_unit="Hz", s=s_params, z0=z0, name=name)
    return TouchstoneData(net)

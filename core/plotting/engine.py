"""
Unified Plotting Engine using Plotly.

Generates interactive plots for both Desktop (PySide6 QWebEngine/Plotly HTML)
and Web (Streamlit plotly_chart) as specified in docs/02_GUI_SPECIFICATION.md.
"""

from typing import Dict, Any, List, Optional, Tuple, Union
import numpy as np
import scipy.interpolate
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from core.touchstone.io import TouchstoneData


class SIPlotter:
    """
    Unified Plotly figure generator for Signal Integrity plots.
    """

    @staticmethod
    def plot_sparameters(
        networks: Dict[str, TouchstoneData],
        ports: Optional[List[Tuple[int, int]]] = None,
        title: str = "S-Parameters Magnitude (dB)",
    ) -> go.Figure:
        """
        Generate multi-network S-parameter magnitude (dB) plot.
        """
        fig = go.Figure()

        for name, ts_data in networks.items():
            f_ghz = ts_data.frequencies / 1e9
            s_mat = ts_data.parameters  # (n_ports, n_ports, n_freq)
            n_ports = ts_data.num_ports

            target_ports = ports if ports else [(i, j) for i in range(n_ports) for j in range(n_ports)]

            for r, c in target_ports:
                if r < n_ports and c < n_ports:
                    s_param = s_mat[r, c, :]
                    mag_db = 20 * np.log10(np.abs(s_param) + 1e-12)
                    trace_label = f"{name} S{r+1}{c+1}"

                    fig.add_trace(
                        go.Scatter(
                            x=f_ghz,
                            y=mag_db,
                            mode="lines",
                            name=trace_label,
                            hovertemplate="%{x:.3f} GHz, %{y:.2f} dB",
                        )
                    )

        fig.update_layout(
            title=title,
            xaxis_title="Frequency (GHz)",
            yaxis_title="Magnitude (dB)",
            template="plotly_white",
            hovermode="x unified",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            margin=dict(l=60, r=40, t=60, b=50),
        )

        return fig

    @staticmethod
    def plot_comparison_2x2(
        deembedded: TouchstoneData,
        original: TouchstoneData,
        title: str = "DUT De-embedding Comparison",
    ) -> go.Figure:
        """
        Generate 2x2 subplot grid comparing S11, S12, S21, S22 magnitude (dB).
        """
        fig = make_subplots(
            rows=2,
            cols=2,
            subplot_titles=("S11 Magnitude", "S12 Magnitude", "S21 Magnitude", "S22 Magnitude"),
        )

        f_deemb = deembedded.frequencies / 1e9
        f_orig = original.frequencies / 1e9

        s_deemb = deembedded.parameters
        s_orig = original.parameters

        port_map = [(0, 0, 1, 1), (0, 1, 1, 2), (1, 0, 2, 1), (1, 1, 2, 2)]

        for r, c, row_idx, col_idx in port_map:
            mag_deemb = 20 * np.log10(np.abs(s_deemb[r, c, :]) + 1e-12)
            mag_orig = 20 * np.log10(np.abs(s_orig[r, c, :]) + 1e-12)

            show_leg = (row_idx == 1 and col_idx == 1)

            fig.add_trace(
                go.Scatter(
                    x=f_deemb,
                    y=mag_deemb,
                    mode="lines",
                    name="De-embedded",
                    line=dict(color="#1f77b4", width=2),
                    legendgroup="deembedded",
                    showlegend=show_leg,
                ),
                row=row_idx,
                col=col_idx,
            )

            fig.add_trace(
                go.Scatter(
                    x=f_orig,
                    y=mag_orig,
                    mode="lines",
                    name="Original",
                    line=dict(color="#ff7f0e", width=2, dash="dash"),
                    legendgroup="original",
                    showlegend=show_leg,
                ),
                row=row_idx,
                col=col_idx,
            )

            fig.update_xaxes(title_text="Frequency (GHz)", row=row_idx, col=col_idx)
            fig.update_yaxes(title_text="Magnitude (dB)", row=row_idx, col=col_idx)

        fig.update_layout(
            title_text=title,
            template="plotly_white",
            height=650,
            margin=dict(l=60, r=40, t=80, b=50),
        )

        return fig

    @staticmethod
    def plot_error_2x2(
        deembedded: TouchstoneData,
        original: TouchstoneData,
        title: str = "De-embedding Absolute Error (dB)",
    ) -> go.Figure:
        """
        Generate 2x2 subplot grid plotting absolute error |S_deemb - S_orig| in dB.
        """
        fig = make_subplots(
            rows=2,
            cols=2,
            subplot_titles=("S11 Error", "S12 Error", "S21 Error", "S22 Error"),
        )

        f_ghz = deembedded.frequencies / 1e9
        s_deemb = deembedded.parameters
        s_orig = original.parameters

        port_map = [(0, 0, 1, 1), (0, 1, 1, 2), (1, 0, 2, 1), (1, 1, 2, 2)]

        for r, c, row_idx, col_idx in port_map:
            err_complex = s_deemb[r, c, :] - s_orig[r, c, :]
            err_db = 20 * np.log10(np.abs(err_complex) + 1e-12)

            fig.add_trace(
                go.Scatter(
                    x=f_ghz,
                    y=err_db,
                    mode="lines",
                    name=f"S{r+1}{c+1} Error",
                    line=dict(color="#d62728", width=1.5),
                    showlegend=False,
                ),
                row=row_idx,
                col=col_idx,
            )

            fig.update_xaxes(title_text="Frequency (GHz)", row=row_idx, col=col_idx)
            fig.update_yaxes(title_text="Error (dB)", row=row_idx, col=col_idx)

        fig.update_layout(
            title_text=title,
            template="plotly_white",
            height=650,
            margin=dict(l=60, r=40, t=80, b=50),
        )

        return fig

    @staticmethod
    def plot_tdr_impedance(
        networks: Dict[str, TouchstoneData],
        title: str = "TDR Impedance Profile Z11(t)",
        z0: float = 50.0,
    ) -> go.Figure:
        """
        Generate TDR Instantaneous Impedance Profile Z11(t) plot in Ohms.

        Args:
            networks: Dict mapping trace names to TouchstoneData objects.
            title: Plot title explicitly stating which circuit is plotted.
            z0: Reference characteristic impedance (default 50.0 Ohms).

        Returns:
            Plotly go.Figure instance.
        """
        fig = go.Figure()
        colors = ["#2ca02c", "#ff7f0e", "#1f77b4", "#d62728"]

        for idx, (name, ts_data) in enumerate(networks.items()):
            f = ts_data.frequencies.copy()
            s11 = ts_data.parameters[0, 0, :].copy()

            if f[0] == 0:
                dcs11 = s11[0]
                f_full = f
                s11_full = s11
            else:
                sp = s11[:min(10, len(s11))]
                fp = f[:min(10, len(f))]
                snp = np.concatenate([np.conj(np.flip(sp)), sp])
                fnp = np.concatenate([-np.flip(fp), fp])
                fnew = np.concatenate([-np.flip(fp), [0.0], fp])
                cs = scipy.interpolate.CubicSpline(fnp, snp)
                dcs11 = float(np.real(cs(fnew)[len(sp)]))
                f_full = np.concatenate([[0.0], f])
                s11_full = np.concatenate([[dcs11], s11])

            # Hermitian symmetry for real time domain signal
            abs_val = np.concatenate([np.abs(s11_full), np.flip(np.abs(s11_full[1:]))])
            ang_val = np.concatenate([np.angle(s11_full), -np.flip(np.angle(s11_full[1:]))])
            s11_sym = abs_val * np.exp(1j * ang_val)

            # Impulse response & Step response
            t11_imp = np.fft.fftshift(np.fft.ifft(s11_sym).real)
            ustep = np.ones(len(t11_imp))
            step11 = np.convolve(ustep, t11_imp)[: len(t11_imp)]

            # Instantaneous Impedance Z11(t)
            z11_prof = z0 * (1.0 + step11) / (1.0 - step11 + 1e-12)

            t_ns = np.linspace(-1.0, 1.0, len(z11_prof))

            color = colors[idx % len(colors)]
            dash_style = "dash" if idx > 0 else "solid"

            fig.add_trace(
                go.Scatter(
                    x=t_ns,
                    y=z11_prof,
                    mode="lines",
                    name=name,
                    line=dict(color=color, width=2, dash=dash_style),
                    hovertemplate="%{x:.3f} ns, %{y:.2f} Ω",
                )
            )

        fig.update_layout(
            title=title,
            xaxis_title="Time (ns)",
            yaxis_title="Impedance (Ohms)",
            template="plotly_white",
            hovermode="x unified",
            margin=dict(l=60, r=40, t=60, b=50),
        )

        return fig

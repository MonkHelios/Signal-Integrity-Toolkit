"""
Streamlit Web Application Entrypoint (Version 5).

Provides a Web engineering workbench interface reusing the exact same core backend services
and layout philosophy as the Desktop app (specified in AGENTS.md and docs/02_GUI_SPECIFICATION.md).
Supports both:
- IEEE370 2X THRU (IEEE P370 Modified Time Gate)
- S-parameter de-embedding (FIX1-DUT-FIX2 with known FIX1 & FIX2)
"""

import sys
from pathlib import Path
import tempfile
import numpy as np
import streamlit as st

# Ensure root directory is in sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core.modules.discovery import registry
from core.touchstone.io import load_touchstone
from core.validation.framework import SIValidator, ValidationResult
from core.plotting.engine import SIPlotter


def init_session_state():
    """Initialize all Streamlit session state variables for Version 5 workflow."""
    if "workflow_stage" not in st.session_state:
        st.session_state.workflow_stage = "mode"
    if "completed_stages" not in st.session_state:
        st.session_state.completed_stages = []
    if "analysis_mode" not in st.session_state:
        st.session_state.analysis_mode = "single_ended"
    if "file_paths" not in st.session_state:
        st.session_state.file_paths = {}
    if "uploaded_file_names" not in st.session_state:
        st.session_state.uploaded_file_names = {}
    if "selected_module_id" not in st.session_state:
        st.session_state.selected_module_id = "ieee_p370_modified_time_gate"
    if "module_parameters" not in st.session_state:
        st.session_state.module_parameters = {}
    if "validation_results" not in st.session_state:
        st.session_state.validation_results = None
    if "module_results" not in st.session_state:
        st.session_state.module_results = None
    if "active_step_id" not in st.session_state:
        st.session_state.active_step_id = None


def _active_reference_key() -> str:
    if st.session_state.selected_module_id == "s_parameter_deembedding":
        return "sparam_reference"
    return "reference"


def save_uploaded_file(uploaded_file, key: str) -> Path:
    """Save an uploaded file to a temporary directory and track path."""
    tmp_dir = Path(tempfile.gettempdir()) / "si_uploads"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    target_path = tmp_dir / uploaded_file.name
    with open(target_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    st.session_state.file_paths[key] = str(target_path)
    st.session_state.uploaded_file_names[key] = uploaded_file.name
    st.session_state.module_results = None
    return target_path


def remove_uploaded_file(key: str):
    """Remove an uploaded file reference."""
    if key in st.session_state.file_paths:
        del st.session_state.file_paths[key]
    if key in st.session_state.uploaded_file_names:
        del st.session_state.uploaded_file_names[key]
    st.session_state.module_results = None
    st.rerun()


def _render_file_slot(label: str, key: str, uploader_key: str, del_key: str, disabled: bool = False):
    """Render a Touchstone file upload slot with an X-shaped remove button."""
    st.markdown(f"**{label}**")
    if key in st.session_state.uploaded_file_names:
        c1, c2 = st.columns([4, 1])
        c1.success(f"✓ {st.session_state.uploaded_file_names[key]}")
        if c2.button("✕", key=del_key, disabled=disabled):
            remove_uploaded_file(key)
    else:
        f_up = st.file_uploader(
            f"Upload {label}",
            type=["s2p", "s1p", "s4p", "s8p", "ts"],
            key=uploader_key,
            label_visibility="collapsed",
            disabled=disabled,
        )
        if f_up:
            save_uploaded_file(f_up, key)
            st.rerun()


def render_pipeline_ribbon():
    """
    Render top narrow Pipeline Ribbon (Stage 1 to 7).
    Order: Mode -> Module -> Upload -> Validation -> Configure -> Run -> Results.
    """
    stages = [
        ("mode", "1. Mode"),
        ("module", "2. Module"),
        ("upload", "3. Upload"),
        ("validation", "4. Validation"),
        ("configure", "5. Configure"),
        ("run", "6. Run"),
        ("results", "7. Results"),
    ]

    cols = st.columns(len(stages))
    for idx, (stage_id, label) in enumerate(stages):
        is_cur = (stage_id == st.session_state.workflow_stage)
        is_done = (stage_id in st.session_state.completed_stages)

        if is_cur:
            prefix = "● "
            button_style = "primary"
        elif is_done:
            prefix = "✓ "
            button_style = "secondary"
        else:
            prefix = "○ "
            button_style = "secondary"

        if cols[idx].button(f"{prefix}{label}", key=f"ribbon_{stage_id}", type=button_style, use_container_width=True):
            if is_done or is_cur:
                st.session_state.workflow_stage = stage_id
                st.rerun()


def run_validation_for_active_module():
    """Run validation checks for all Touchstone datasets of the active module."""
    all_results = []
    if st.session_state.selected_module_id == "s_parameter_deembedding":
        targets = [
            ("FIX1-DUT-FIX2", "sparam_fdf"),
            ("FIX1", "sparam_fix1"),
            ("FIX2", "sparam_fix2"),
        ]
        loaded_ts = {}
        for label, key in targets:
            path = st.session_state.file_paths.get(key)
            if not path:
                all_results.append(
                    ValidationResult(
                        check_name=f"[{label}] File Presence",
                        status="FAIL",
                        details=f"{label} Touchstone file is not uploaded.",
                    )
                )
                continue
            try:
                ts = load_touchstone(path)
                loaded_ts[label] = ts
                for r in SIValidator.validate_all(ts):
                    all_results.append(
                        ValidationResult(
                            check_name=f"[{label}] {r.check_name}",
                            status=r.status,
                            details=r.details,
                            metric_value=r.metric_value,
                            suggested_fix=r.suggested_fix,
                        )
                    )
            except Exception as e:
                all_results.append(
                    ValidationResult(
                        check_name=f"[{label}] File Read",
                        status="FAIL",
                        details=f"Failed to parse {label}: {e}",
                    )
                )

        if len(loaded_ts) == 3:
            fdf_ts = loaded_ts["FIX1-DUT-FIX2"]
            fix1_ts = loaded_ts["FIX1"]
            fix2_ts = loaded_ts["FIX2"]
            if fdf_ts.num_ports == fix1_ts.num_ports == fix2_ts.num_ports and fdf_ts.num_ports % 2 == 0:
                all_results.append(
                    ValidationResult(
                        check_name="Port Compatibility Check",
                        status="PASS",
                        details=f"All 3 networks match ({fdf_ts.num_ports}-port Touchstone files).",
                    )
                )
            else:
                all_results.append(
                    ValidationResult(
                        check_name="Port Compatibility Check",
                        status="FAIL",
                        details=(
                            f"Port mismatch: FIX1-DUT-FIX2={fdf_ts.num_ports}, "
                            f"FIX1={fix1_ts.num_ports}, FIX2={fix2_ts.num_ports}."
                        ),
                    )
                )
    else:
        if "fixture" in st.session_state.file_paths:
            ts = load_touchstone(st.session_state.file_paths["fixture"])
            all_results = SIValidator.validate_all(ts)

    st.session_state.validation_results = all_results


def render_parameters_pane(available_modules):
    """Render left Parameters Pane based on current workflow stage."""
    st.markdown("### PARAMETERS")
    stage = st.session_state.workflow_stage

    if stage == "mode":
        st.markdown("#### 1. Mode Selection")
        mode = st.radio(
            "Select Analysis Mode:",
            ["Single Ended", "Differential"],
            index=0 if st.session_state.analysis_mode == "single_ended" else 1,
        )
        st.session_state.analysis_mode = "single_ended" if mode == "Single Ended" else "differential"

        if st.button("▶ Continue to Module Selection", type="primary", use_container_width=True):
            if "mode" not in st.session_state.completed_stages:
                st.session_state.completed_stages.append("mode")
            st.session_state.workflow_stage = "module"
            st.rerun()

    elif stage == "module":
        st.markdown("#### 2. Module Selection")
        mod_options = {f"{mod.name} ({mod.category})": mod.id for mod in available_modules}
        labels = list(mod_options.keys())
        ids = list(mod_options.values())

        if mod_options:
            default_idx = ids.index(st.session_state.selected_module_id) if st.session_state.selected_module_id in ids else 0
            selected_name = st.selectbox("Select Engineering Module:", labels, index=default_idx)
            new_mod_id = mod_options[selected_name]
            if new_mod_id != st.session_state.selected_module_id:
                st.session_state.selected_module_id = new_mod_id
                st.session_state.module_results = None

            cur_meta = registry.get_metadata(st.session_state.selected_module_id)
            if cur_meta:
                st.info(f"**{cur_meta.name}**\n\n{cur_meta.description}")

        if st.button("▶ Continue to Touchstone Upload", type="primary", use_container_width=True):
            if "module" not in st.session_state.completed_stages:
                st.session_state.completed_stages.append("module")
            st.session_state.workflow_stage = "upload"
            st.rerun()

    elif stage == "upload":
        st.markdown("#### 3. Touchstone Upload")

        # Active Upload Section selector synced with selected_module_id
        section_choice = st.radio(
            "Active Upload Section:",
            ["IEEE370 2X THRU", "S-parameter de-embedding"],
            index=1 if st.session_state.selected_module_id == "s_parameter_deembedding" else 0,
            horizontal=False,
        )
        target_mod_id = (
            "s_parameter_deembedding"
            if section_choice == "S-parameter de-embedding"
            else "ieee_p370_modified_time_gate"
        )
        if target_mod_id != st.session_state.selected_module_id:
            st.session_state.selected_module_id = target_mod_id
            st.session_state.module_results = None
            st.rerun()

        is_sparam = (st.session_state.selected_module_id == "s_parameter_deembedding")

        # Section 1: IEEE370 2X THRU
        with st.container(border=True):
            st.markdown("##### IEEE370 2X THRU")
            _render_file_slot("2X-Thru Fixture (*.s2p)", "fixture", "up_fix", "del_fix", disabled=is_sparam)
            _render_file_slot("FIX-DUT-FIX Total (*.s2p)", "fixture_dut_fixture", "up_fdf", "del_fdf", disabled=is_sparam)
            _render_file_slot("Reference File (Optional)", "reference", "up_ref", "del_ref", disabled=is_sparam)
            st.caption("ⓘ Optional: Upload reference DUT file only if you have benchmark data and wish to compare tool performance.")

        # Section 2: S-parameter de-embedding
        with st.container(border=True):
            st.markdown("##### S-parameter de-embedding")
            _render_file_slot("FIX1-DUT-FIX2 (*.s2p)", "sparam_fdf", "up_sp_fdf", "del_sp_fdf", disabled=not is_sparam)
            _render_file_slot("FIX1 (*.s2p)", "sparam_fix1", "up_sp_fix1", "del_sp_fix1", disabled=not is_sparam)
            _render_file_slot("FIX2 (*.s2p)", "sparam_fix2", "up_sp_fix2", "del_sp_fix2", disabled=not is_sparam)
            _render_file_slot("Reference File (Optional)", "sparam_reference", "up_sp_ref", "del_sp_ref", disabled=not is_sparam)
            st.caption("ⓘ Optional: Upload reference DUT file only if you have benchmark data and wish to compare tool performance.")

        if is_sparam:
            ready = all(k in st.session_state.file_paths for k in ["sparam_fdf", "sparam_fix1", "sparam_fix2"])
        else:
            ready = all(k in st.session_state.file_paths for k in ["fixture", "fixture_dut_fixture"])

        if st.button("▶ Continue to Validation", type="primary", disabled=not ready, use_container_width=True):
            if "upload" not in st.session_state.completed_stages:
                st.session_state.completed_stages.append("upload")
            st.session_state.workflow_stage = "validation"
            st.rerun()

    elif stage == "validation":
        st.markdown("#### 4. Validation")
        st.caption("Run automated quality checks on uploaded Touchstone files.")

        try:
            run_validation_for_active_module()
            st.success("Validation completed. Review checks in the Validation tab.")
        except Exception as e:
            st.error(f"Validation Error: {e}")

        if st.button("▶ Continue to Configure", type="primary", use_container_width=True):
            if "validation" not in st.session_state.completed_stages:
                st.session_state.completed_stages.append("validation")
            st.session_state.workflow_stage = "configure"
            st.rerun()

    elif stage == "configure":
        st.markdown("#### 5. Configure")
        cur_meta = registry.get_metadata(st.session_state.selected_module_id)
        if cur_meta:
            for p in cur_meta.parameters:
                if p.type == "boolean":
                    cur_val = st.session_state.module_parameters.get(p.id, bool(p.default))
                    new_val = st.checkbox(p.label, value=bool(cur_val), help=p.tooltip or "", key=f"cfg_{p.id}")
                    st.session_state.module_parameters[p.id] = new_val
                elif p.type == "touchstone":
                    fname = st.session_state.uploaded_file_names.get(p.id)
                    if fname:
                        st.markdown(f"**{p.label}:** :green[{fname}]")
                    else:
                        st.markdown(f"**{p.label}:** :red[Not Uploaded]")

        if st.button("⚡ Execute Algorithm", type="primary", use_container_width=True):
            if "configure" not in st.session_state.completed_stages:
                st.session_state.completed_stages.append("configure")
            st.session_state.module_results = None
            st.session_state.workflow_stage = "run"
            st.rerun()

    elif stage == "run":
        st.markdown("#### 6. Execution")
        execute_backend_module()

        if st.session_state.module_results and "s_dut_deembedded" in st.session_state.module_results:
            st.success("Algorithm execution complete.")
            s_dut = st.session_state.module_results["s_dut_deembedded"]
            ext = f"s{s_dut.num_ports}p"
            with tempfile.NamedTemporaryFile(suffix=f".{ext}", delete=False) as tmp:
                tmp_path = Path(tmp.name)
                s_dut.write_touchstone(tmp_path)
                with open(tmp_path, "rb") as f_data:
                    st.download_button(
                        label=f"💾 Export De-embedded DUT (.{ext})",
                        data=f_data.read(),
                        file_name=f"DUT_deembedded.{ext}",
                        mime="text/plain",
                        use_container_width=True,
                        key="dl_dut_run",
                    )

        if st.button("▶ Review Results", type="primary", use_container_width=True, disabled=st.session_state.module_results is None):
            if "run" not in st.session_state.completed_stages:
                st.session_state.completed_stages.append("run")
            st.session_state.workflow_stage = "results"
            st.rerun()

    elif stage == "results":
        st.markdown("#### 7. Results")
        st.success("✓ Stage Complete. De-embedding finished.")

        if st.session_state.module_results and "s_dut_deembedded" in st.session_state.module_results:
            s_dut = st.session_state.module_results["s_dut_deembedded"]
            ext = f"s{s_dut.num_ports}p"
            with tempfile.NamedTemporaryFile(suffix=f".{ext}", delete=False) as tmp:
                tmp_path = Path(tmp.name)
                s_dut.write_touchstone(tmp_path)
                with open(tmp_path, "rb") as f_data:
                    st.download_button(
                        label=f"💾 Export De-embedded DUT (.{ext})",
                        data=f_data.read(),
                        file_name=f"DUT_deembedded.{ext}",
                        mime="text/plain",
                        use_container_width=True,
                        key="dl_dut_results",
                    )


def render_engineering_workflow_panel():
    """Render right Engineering Workflow Panel showing step-by-step progress."""
    st.markdown("### ENGINEERING WORKFLOW")

    if not st.session_state.selected_module_id:
        st.caption("Select an engineering module to view workflow steps.")
        return

    cur_meta = registry.get_metadata(st.session_state.selected_module_id)
    if not cur_meta:
        return

    steps = cur_meta.workflow

    stage = st.session_state.workflow_stage
    if stage in ["mode", "module", "upload"]:
        active_id = steps[0].id if steps else None
        completed_ids = []
    elif stage == "validation":
        active_id = steps[1].id if len(steps) > 1 else steps[0].id
        completed_ids = [s.id for s in steps[:1]]
    elif stage == "configure":
        active_id = steps[2].id if len(steps) > 2 else steps[-1].id
        completed_ids = [s.id for s in steps[:2]]
    elif stage in ["run", "results"]:
        if st.session_state.module_results:
            active_id = None
            completed_ids = [s.id for s in steps]
        else:
            active_id = steps[3].id if len(steps) > 3 else steps[-1].id
            completed_ids = [s.id for s in steps[:3]]
    else:
        active_id = None
        completed_ids = []

    for step in steps:
        if step.id in completed_ids:
            st.markdown(f":green[**✓  {step.name}**]")
        elif step.id == active_id:
            st.markdown(f":blue[**►  {step.name}**]")
        else:
            st.markdown(f":gray[□  {step.name}]")


def execute_backend_module():
    """Execute the selected core backend module dynamically using metadata parameters."""
    if not st.session_state.selected_module_id:
        return

    if st.session_state.module_results is not None:
        return

    cls = registry.load_module_class(st.session_state.selected_module_id)
    if not cls:
        st.error("Failed to load backend algorithm module.")
        return

    cur_meta = registry.get_metadata(st.session_state.selected_module_id)
    module_instance = cls()

    params = {}
    if cur_meta:
        for p in cur_meta.parameters:
            if p.type == "touchstone":
                if p.id in st.session_state.file_paths:
                    params[p.id] = st.session_state.file_paths[p.id]
            else:
                params[p.id] = st.session_state.module_parameters.get(p.id, p.default)

    module_instance.initialize(params)
    val_issues = module_instance.validate()
    if any(issue["severity"] == "error" for issue in val_issues):
        err_msg = "\n".join(i["message"] for i in val_issues if i["severity"] == "error")
        st.error(err_msg)
        return

    def on_progress(step_id: str, step_index: int, total_steps: int, step_name: str):
        st.session_state.active_step_id = step_id

    try:
        results = module_instance.execute(progress_callback=on_progress)
        st.session_state.module_results = results
    except Exception as e:
        st.error(f"Algorithm Execution Error: {e}")


def main():
    st.set_page_config(page_title="IEEE P370 Toolkit v5", layout="wide")
    init_session_state()

    st.title("IEEE P370 & Signal Integrity Toolkit")

    # Discover modules
    modules_dir = Path(__file__).resolve().parent.parent / "modules"
    available_modules = registry.discover(modules_dir)

    # 1. Pipeline Ribbon
    render_pipeline_ribbon()
    st.markdown("---")

    # 2. Main 3-column Layout (Parameters Sidebar, Plot Workspace, Engineering Workflow)
    col_params, col_main, col_wf = st.columns([1.3, 3.1, 1.1])

    with col_params:
        render_parameters_pane(available_modules)

    with col_wf:
        render_engineering_workflow_panel()

    with col_main:
        tabs = st.tabs(["Frequency", "Time", "Error", "Validation", "Engineering Notes", "Logs"])

        stage = st.session_state.workflow_stage
        res = st.session_state.module_results
        ref_key = _active_reference_key()
        fdf_label = (
            "FIX1-DUT-FIX2 Total Measurement"
            if st.session_state.selected_module_id == "s_parameter_deembedding"
            else "FIX-DUT-FIX Total Measurement"
        )

        # Frequency Tab
        with tabs[0]:
            st.subheader("Frequency Domain Plot Workspace")
            if res and "s_dut_deembedded" in res:
                s_deemb = res["s_dut_deembedded"]
                ref_path = st.session_state.file_paths.get(ref_key)

                if ref_path and Path(ref_path).is_file():
                    s_ref = load_touchstone(ref_path)
                    fig_freq = SIPlotter.plot_comparison_2x2(
                        s_deemb, s_ref, title="Qualitative Results: Python De-embedded DUT vs Reference Original DUT"
                    )
                else:
                    s_fdf = res["s_fdf"]
                    fig_freq = SIPlotter.plot_sparameters(
                        {"De-embedded DUT": s_deemb, fdf_label: s_fdf},
                        title="S-Parameters: De-embedded DUT vs Total Measurement",
                    )
                st.plotly_chart(fig_freq, use_container_width=True)
            else:
                st.info("Upload Touchstone files and execute algorithm to view S-parameter plots.")

        # Time Tab (TDR Impedance Profile Z11(t) in Ohms)
        with tabs[1]:
            st.subheader("Time Domain / TDR Impedance Workspace")
            if res:
                if stage == "run" and "s_fdf" in res:
                    s_fdf = res["s_fdf"]
                    fig_tdr = SIPlotter.plot_tdr_impedance(
                        {fdf_label: s_fdf},
                        title=f"TDR Impedance Profile Z11(t): {fdf_label}",
                    )
                    st.plotly_chart(fig_tdr, use_container_width=True)
                elif "s_dut_deembedded" in res:
                    s_deemb = res["s_dut_deembedded"]
                    ref_path = st.session_state.file_paths.get(ref_key)

                    if ref_path and Path(ref_path).is_file():
                        s_ref = load_touchstone(ref_path)
                        fig_tdr = SIPlotter.plot_tdr_impedance(
                            {
                                "Python De-embedded DUT": s_deemb,
                                "Reference Original DUT": s_ref,
                            },
                            title="TDR Impedance Profile Z11(t): Python De-embedded DUT vs Reference Original DUT",
                        )
                    else:
                        fig_tdr = SIPlotter.plot_tdr_impedance(
                            {"De-embedded DUT": s_deemb},
                            title="TDR Impedance Profile Z11(t): De-embedded DUT",
                        )
                    st.plotly_chart(fig_tdr, use_container_width=True)
            else:
                st.info("Upload Touchstone files and execute algorithm to view TDR Impedance Profile Z11(t).")

        # Error Tab
        with tabs[2]:
            st.subheader("Absolute Error Plot Workspace")
            if res and "s_dut_deembedded" in res:
                ref_path = st.session_state.file_paths.get(ref_key)
                if ref_path and Path(ref_path).is_file():
                    s_deemb = res["s_dut_deembedded"]
                    s_ref = load_touchstone(ref_path)
                    fig_err = SIPlotter.plot_error_2x2(
                        s_deemb, s_ref, title="Quantitative Results: Point-by-Point Absolute Error (dB)"
                    )
                    st.plotly_chart(fig_err, use_container_width=True)
                else:
                    st.info("Upload optional Reference DUT Touchstone file to view quantitative point-by-point error comparison.")
            else:
                st.info("De-embedding execution results required to compute error metrics.")

        # Validation Tab
        with tabs[3]:
            st.subheader("Engineering Validation Report")
            if st.session_state.validation_results:
                for r in st.session_state.validation_results:
                    color = "green" if r.status == "PASS" else ("orange" if r.status == "WARNING" else "red")
                    st.markdown(f":{color}[**{r.check_name}** ({r.status})]: {r.details}")
            else:
                st.info("Run validation stage to inspect dataset passivity and reciprocity.")

        # Engineering Notes Tab
        with tabs[4]:
            st.subheader("Engineering Notes & Assumptions")
            cur_meta = registry.get_metadata(st.session_state.selected_module_id) if st.session_state.selected_module_id else None
            if cur_meta:
                for note in cur_meta.engineering_notes:
                    st.markdown(f"- {note}")
            else:
                st.markdown("- Select an engineering module to view notes and assumptions.")

        # Session Logs Tab
        with tabs[5]:
            st.subheader("Session Logs")
            st.code(
                f"Current Stage: {st.session_state.workflow_stage}\n"
                f"Completed Stages: {st.session_state.completed_stages}\n"
                f"Loaded Files: {list(st.session_state.file_paths.keys())}\n"
                f"Selected Module: {st.session_state.selected_module_id}"
            )


if __name__ == "__main__":
    main()

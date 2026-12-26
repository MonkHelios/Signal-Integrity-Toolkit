# Engineering Modules (`modules/`)

Every Signal Integrity algorithm in this toolkit lives in its own self-contained folder under `modules/` and is automatically discovered at startup by `core/modules/discovery.py` (`ModuleRegistry`).

---

## Module Hierarchy

```text
modules/
├── ieee_p370_modified_time_gate/     # Active Module 1: IEEE P370 2X-Thru Modified Time Gate
│   ├── metadata.yaml                 # Declarative UI parameters, 9 workflow steps, notes
│   ├── algorithm.py                  # IEEEP370ModifiedTimeGateModule(BaseModule)
│   └── README.md                     # Mathematical overview & function reference
│
└── s_parameter_deembedding/          # Active Module 2: Direct FIX1-DUT-FIX2 De-embedding
    ├── metadata.yaml                 # Declarative UI parameters, 6 workflow steps, notes
    ├── algorithm.py                  # SParameterDeembeddingModule(BaseModule)
    └── README.md                     # Mathematical overview & function reference
```

### Planned Future Modules
- `ieee_p370_asymmetric_2xthru/` — 2X-Thru de-embedding with asymmetric fixtures (Fix A + Fix B)
- `ieee_p370_1x_open_short/` — 1X Open & Short fixture de-embedding
- `tdr_peeling/` — Layer-peeling TDR impedance extraction
- `mixed_mode/` — Single-ended to mixed-mode (SDD/SDC/SCD/SCC) conversion

---

## Adding a New Module (3-Step Contract)

1. **Create a folder** `modules/<your_module_id>/` with `__init__.py`, `metadata.yaml`, and `algorithm.py`.
2. **Define `metadata.yaml`** declaring `id`, `name`, `category`, `parameters`, `workflow` steps, `plots`, `tooltips`, and `engineering_notes` (see `core/metadata/schema.py`).
3. **Implement a `BaseModule` subclass** in `algorithm.py`:
   - `initialize(parameters)` — Store validated parameter dictionary.
   - `validate()` — Return list of `{"severity", "name", "message"}` checks.
   - `execute(progress_callback=None)` — Run pure Python/NumPy/SciPy/`skrf` math (zero GUI imports!), invoke `progress_callback(step_id, idx, total, name)` at each step, and return a results dict containing `"s_dut_deembedded"` and `"s_fdf"`.
   - `export(format_type, output_path)` — Export `.sNp` Touchstone outputs.
4. *(Optional for PyInstaller `.exe` builds)* Add a static fallback entry in `core/modules/discovery.py` and `hiddenimports` in `IEEE_P370_Toolkit.spec`.

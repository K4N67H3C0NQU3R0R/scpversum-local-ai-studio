# SCPVERSUM Local AI Studio

An early-stage, open-source toolkit for planning local AI video production, designed with independent creators and consumer hardware in mind.

## Current features (v0.1.0)

- Inspect NVIDIA GPU total and free VRAM via `nvidia-smi` (if installed).
- Define shots, prompts, intended models, resolution, duration and frame rate in JSON.
- Validate shot settings and calculate frame counts and uncompressed RGB output size.
- Export a reusable production manifest as JSON and CSV.

This version is a planning utility, not a video generator. It does not install models, estimate inference VRAM, or verify model-specific frame and resolution constraints. The RGB size estimate is not a GPU memory or compressed video size estimate. No cloud services or API keys are required.

## Quick start

Install Python 3.10 or later. No third-party Python packages are needed. Open a terminal in this directory:

```sh
python studio.py gpu
python studio.py plan example.json
python -m unittest -v
```

On Windows you can use `py` in place of `python`. The plan command creates `output/plan.json` and `output/plan.csv`. Edit `example.json` or create a new shot list to plan your own video. The tool will overwrite these two output files on repeated runs; select another directory with `--output my-project` if needed.

## Roadmap (proposed, not implemented)

- Model-specific resolution and frame count validation.
- Optional ComfyUI integration and configurable WAN/LTX workflow adapters.
- Hardware-aware presets, measured on real consumer GPUs.
- Graphical shot editor and queue management.
- Optional audio and lip-sync workflow integration.

Models and their weights are not included; their respective licenses and hardware requirements must be checked separately.

## Contributing

Bug reports, reproducible test cases, and pull requests are welcome. For new model integrations, include a tested example and document hardware requirements. Avoid committing credentials, model weights, or copyrighted media without permission.

## License

MIT. See LICENSE. The project is not affiliated with any model vendor or the SCP Wiki.

# Contributing

Thanks for contributing. This project mixes computational geometry, toolpath generation, and machine kinematics, so small changes can have large downstream effects. The best contributions are explicit, well-tested, and careful about geometry validity.

## Development Setup

```powershell
cd C:\Users\ahmme\.vscode\hybrid_multi_axis_printer
C:\Users\ahmme\.vscode\.venv\Scripts\python.exe -m pip install -e .[dev]
```

## Recommended Workflow

1. Open an issue or discussion before large architectural changes.
2. Add or update tests for any behavior change.
3. Run the full test suite locally.
4. If your change affects geometry or G-code, run the sample pipeline and inspect the generated visualization report.

## Quality Bar

- Keep deformation numerically stable.
- Avoid silent coordinate-frame changes.
- Prefer explicit engineering assumptions over hidden heuristics.
- Preserve the end-to-end pipeline, not just isolated modules.

## Testing

```powershell
C:\Users\ahmme\.vscode\.venv\Scripts\python.exe -m pytest
C:\Users\ahmme\.vscode\.venv\Scripts\python.exe .\examples\run_sample_pipeline.py
```

## Pull Requests

- Explain the user-facing or machine-facing impact.
- Call out any new assumptions.
- Mention performance tradeoffs if you touched volumetric processing, slicing, or collision logic.
- Include screenshots or the generated HTML report when changing visualization behavior.

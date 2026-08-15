# Security Policy

## Reporting

If you discover a security issue, please do not open a public issue with exploit details.

Instead, report it privately to the maintainer or repository owner and include:

- affected version or commit
- reproduction steps
- impact
- suggested mitigation if available

## Scope Notes

This repository is primarily a research and engineering codebase for geometry processing and machine control. Security-sensitive areas include:

- subprocess execution in slicer adapters
- file parsing
- generated machine instructions
- future firmware integration layers

Please assume generated G-code can control real hardware. Safety-relevant bugs should be treated as high priority.

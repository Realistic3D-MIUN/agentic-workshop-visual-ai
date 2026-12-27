# Stereo depth error report

Simulated comparison of stereo depth error versus distance for three baselines (the data is simulated).

- Rebuild everything: `python build.py` (simulation, data.json, report.html, report.pdf, page-1.png, then the test). Standard library only; Playwright is needed for the PDF/PNG (`--no-render` skips it).
- Test only: `python test_report.py` (fails if a number in the text or the figures no longer matches data.json).
- Edit prose in `template.html`; numbers are `{{key}}` placeholders filled from data.json.

# Build and install from source

The required release input is the exact six native .setting files in Transitions/Dot Speed Ramp.

Run offline deterministic QA:

    python3 tools/check_release.py

To build into an isolated folder (not installed Resolve templates):

    python3 tools/generate.py build/local
    python3 tools/verify_serialized.py build/local
    python3 tools/make_macros.py build/local

The six native candidate templates appear in build/local/templates. Compare those to Transitions/Dot Speed Ramp before use. For native validation use a separate Resolve project with two synthetic clips and adequate handles. Apply each named template from Effects Library and test 20, 32, 40 and 48 frame durations with actual output and known markers. Do not modify real projects for a test. Keep source content and audio unchanged.

The optional generator tools/make_demo_sources.py uses Pillow, NumPy, and FFmpeg to create original silent 60 fps motion clips. The comparison in media/ is composed from actual Resolve exports, not from this script alone.

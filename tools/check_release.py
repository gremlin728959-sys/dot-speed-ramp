#!/usr/bin/env python3
"""Offline deterministic rebuild/verification; writes only to a temporary directory."""
from pathlib import Path
import hashlib, json, shutil, subprocess, sys, tempfile
ROOT=Path(__file__).resolve().parents[1]
TOOLS=ROOT/'tools'
TEMPLATES=ROOT/'Transitions'/'Dot Speed Ramp'
NAMES=('Glide','Hero','Lead','Snap','Tail','Twin')
EXPECTED={f'Dot Speed Ramp - {n}.setting' for n in NAMES}

def verify_equal(expected_dir, actual_dir):
    expected_files={p.name for p in expected_dir.glob('*.setting')}
    actual_files={p.name for p in actual_dir.glob('*.setting')}
    if expected_files != EXPECTED or actual_files != EXPECTED:
        raise ValueError('incorrect template inventory')
    for n in sorted(EXPECTED):
        if (expected_dir/n).read_bytes() != (actual_dir/n).read_bytes():
            raise ValueError('template byte mismatch: '+n)

def run():
    with tempfile.TemporaryDirectory(prefix='dot-speed-ramp-qa-') as tmp:
        tmp=Path(tmp)
        for script in ('generate.py','verify_serialized.py','make_macros.py'):
            subprocess.run([sys.executable,str(TOOLS/script),str(tmp)],check=True)
        rebuilt=tmp/'templates';verify_equal(TEMPLATES,rebuilt)
        # Negative test: independently tamper with a COPY, never an approved template.
        altered=tmp/'negative';shutil.copytree(rebuilt,altered)
        p=altered/'Dot Speed Ramp - Glide.setting'
        s=p.read_text();p.write_text(s.replace('Value = 1','Value = 0.9',1))
        try:verify_equal(TEMPLATES,altered)
        except ValueError:pass
        else:raise AssertionError('tampered template accepted')
        math_qa=json.loads((tmp/'offline_qa.json').read_text())
        expr_qa=json.loads((tmp/'serialized_qa.json').read_text())
        assert math_qa['total_checks']==3630
        assert expr_qa['expression_cases']==5040
        reports=json.loads((ROOT/'docs/pack-native-qa.json').read_text())
        assert len(reports)==11
        for row in reports.values():
            assert row['status']['JobStatus']=='Complete'
            template=TEMPLATES/f"Dot Speed Ramp - {row['profile']}.setting"
            assert hashlib.sha256(template.read_bytes()).hexdigest()==row['template_sha']
        decoded=json.loads((ROOT/'docs/pack-export-verification.json').read_text())
        markers=json.loads((ROOT/'docs/pack-source-marker-qa.json').read_text())
        ui=json.loads((ROOT/'docs/ui-drag-drop-qa.json').read_text())
        assert set(decoded)==set(reports)==set(markers)
        assert sum(x['actual_source_marker_exact_nonblended_frames'] for x in markers.values())==276
        assert ui['ui_drag_drop'] and ui['duration_verified']==32 and ui['timeline_frames']==240
        result={'templates_byte_identical':6,'tamper_negative_test':'PASS','mathematical_checks':3630,'expression_cases':5040,'historical_native_export_receipts':11,'historical_decoded_markers':276,'historical_gui_drag_drop':True,'fresh_native_host_execution':False}
        print(json.dumps(result,indent=2))
if __name__=='__main__':run()

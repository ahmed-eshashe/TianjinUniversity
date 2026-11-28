"""Summarize saved native pickup evidence; never changes a run's outcome."""
from pathlib import Path
import argparse
import json
import math

W = Path(__file__).resolve().parent


def summarize(path):
    def read(name, default=None):
        p = path / name
        return json.loads(p.read_text()) if p.exists() else default

    result = read('result.json', {})
    trajectory = read('trajectory.json', [])
    last = result.get('last', trajectory[-1] if trajectory else {})
    settled = [r for r in trajectory if r['phase'] == 'settle']
    held = [r for r in trajectory if r['phase'] == 'hold']
    configuration = read('selected_execution_configuration.json', read('configuration.json', {}))
    args = configuration.get('args', {})
    prediction = read('visual_prediction.json', {})
    selection = read('grasp_profile_selection.json', {})
    interrupted = (path / 'USER_INTERRUPTED.json').exists()
    failure = path / 'failure.txt'
    state = ('interrupted' if interrupted else 'passed' if result.get('success')
             else 'failed' if result or failure.exists() else 'running_or_unfinished')
    return {
        'path': str(path), 'outcome': state,
        'teacher': bool(args.get('teacher_target', False)),
        'profile': selection.get('profile'),
        'selector_confidence': selection.get('confidence'),
        'image_target_accepted': prediction.get('accepted'),
        'ground_truth_pose_input': prediction.get('ground_truth_pose_input'),
        'handle_rise_mm': 1000 * (last['handle_height_m'] - settled[-1]['handle_height_m']) if settled and last else None,
        'whole_tool_clearance_mm': 1000 * last['minimum_tool_height_m'] if last else None,
        'continuous_unsupported_hold_counter_s': last.get('hold_s'),
        'stationary_hold_observed_lower_bound_s': min(last.get('hold_s', 0), last['sim_s'] - held[0]['sim_s']) if held and last.get('phase') == 'hold' else None,
        'hold_max_slip_mm': 1000 * max((r.get('slip_m', 0) for r in held), default=0) if held else None,
        'hold_max_rotation_deg': math.degrees(max((r.get('rotation_drift_rad', 0) for r in held), default=0)) if held else None,
        'final_support_N': last.get('support_N'),
        'max_observed_contact_N': result.get('maximum_contact_load_N'),
        'wall_s': result.get('wall_s'),
        'failure': failure.read_text().splitlines()[-1] if failure.exists() else None,
        'source_hash': read('configuration.json', {}).get('source_hash'),
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('tags', nargs='+')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    rows = [summarize(p) for tag in args.tags for p in sorted((W / 'datasets' / tag).iterdir())
            if p.is_dir() and (p / 'configuration.json').exists()]
    text = json.dumps(rows, indent=2)
    if args.output:
        args.output.write_text(text + '\n')
    print(text)

"""Local AI video shot planner. Python 3.10+, standard library only."""
import argparse
import csv
import json
import shutil
import subprocess
from pathlib import Path


def gpu_info():
    exe = shutil.which('nvidia-smi')
    if not exe:
        return {'gpus': [], 'note': 'nvidia-smi not found; NVIDIA GPU information unavailable.'}
    try:
        result = subprocess.run([exe, '--query-gpu=name,memory.total,memory.free', '--format=csv,noheader,nounits'], capture_output=True, text=True, check=True, timeout=10)
        gpus = []
        for name, total, free in csv.reader(result.stdout.splitlines(), skipinitialspace=True):
            gpus.append({'name': name.strip(), 'total_vram_mib': int(total), 'free_vram_mib': int(free)})
        return {'gpus': gpus}
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        return {'gpus': [], 'note': f'GPU query failed: {exc}'}


def validate_shot(shot):
    if not isinstance(shot, dict):
        raise ValueError('Each shot must be an object.')
    for key in ('id', 'prompt'):
        if not isinstance(shot.get(key), str) or not shot[key].strip():
            raise ValueError(f'Shot requires a nonempty {key}.')
    out = dict(shot)
    for key, default, low, high in [('width', 1080, 64, 4096), ('height', 1920, 64, 4096), ('fps', 24, 1, 120), ('seconds', 6, 1, 120)]:
        val = out.get(key, default)
        if type(val) is not int or not low <= val <= high:
            raise ValueError(f'{key} must be an integer from {low} to {high}.')
        out[key] = val
    out['frames'] = out['seconds'] * out['fps']
    # Uncompressed 8-bit RGB output size, NOT model VRAM or disk requirement.
    out['raw_rgb_mib'] = round(out['frames'] * out['width'] * out['height'] * 3 / 1024**2, 2)
    return out


def make_plan(data):
    if not isinstance(data, dict) or not isinstance(data.get('shots'), list) or not data['shots']:
        raise ValueError('Input requires a nonempty shots array.')
    shots = [validate_shot(s) for s in data['shots']]
    if len({s['id'] for s in shots}) != len(shots):
        raise ValueError('Shot IDs must be unique.')
    return {'version': 1, 'project': data.get('project', 'Untitled'), 'total_seconds': sum(s['seconds'] for s in shots), 'total_frames': sum(s['frames'] for s in shots), 'shots': shots}


def export_csv(plan, path):
    fields = ['id', 'prompt', 'model', 'width', 'height', 'fps', 'seconds', 'frames', 'raw_rgb_mib']
    with path.open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
        writer.writeheader()
        for shot in plan['shots']:
            # Avoid spreadsheet formula injection from user-provided strings.
            writer.writerow({k: ("'" + v if isinstance(v, str) and v.lstrip().startswith(('=', '+', '-', '@')) else v) for k,v in shot.items()})


def main():
    p = argparse.ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest='command', required=True)
    commands.add_parser('gpu', help='Query NVIDIA GPU memory')
    plan = commands.add_parser('plan', help='Validate and export a shot list')
    plan.add_argument('input', type=Path)
    plan.add_argument('--output', type=Path, default=Path('output'))
    args = p.parse_args()
    if args.command == 'gpu':
        print(json.dumps(gpu_info(), indent=2)); return 0
    try:
        result = make_plan(json.loads(args.input.read_text(encoding='utf-8')))
        args.output.mkdir(parents=True, exist_ok=True)
        (args.output / 'plan.json').write_text(json.dumps(result, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
        export_csv(result, args.output / 'plan.csv')
        print(f"Planned {len(result['shots'])} shots, {result['total_seconds']} seconds. Exports: {args.output}")
        return 0
    except (OSError, ValueError) as exc:
        p.exit(2, f'Error: {exc}\n')


if __name__ == '__main__':
    raise SystemExit(main())

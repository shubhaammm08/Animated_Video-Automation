#!/usr/bin/env python3
"""Project-local B8 entry point. No installed Skill or original project required."""
import os
import pathlib
import sys

runtime = pathlib.Path(__file__).resolve().parent
project = runtime.parent
sys.path.insert(0, str(runtime / 'scripts'))
os.environ['B8_RUNTIME_ROOT'] = str(runtime)
import b8_workflow as workflow
workflow.ROOT = runtime

args = sys.argv[1:]
if args and args[0] not in ('help', 'init', 'demo', '-h', '--help'):
    # Resolve an explicit PROJECT from the caller's directory before setting a
    # predictable project working directory for relative output/review options.
    if len(args) > 1 and not args[1].startswith('-'):
        value = pathlib.Path(args[1]).resolve()
        args[1] = str(value)
        project = value if value.is_dir() else value.parent
    elif args[0] != 'doctor':
        args.insert(1, str(project / 'project.json'))
workflow.REFERENCE = project / 'references' / 'b8'
os.chdir(project)
sys.argv = [str(runtime / 'run.py')] + args
try:
    status = workflow.main()
except (ValueError, OSError, KeyError, TypeError) as exc:
    print(str(exc), file=sys.stderr)
    sys.exit(2)
sys.exit(status or 0)

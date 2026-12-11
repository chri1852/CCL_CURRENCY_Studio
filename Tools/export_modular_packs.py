"""Export Core or convert an existing Studio build ZIP/folder to a Project Pack."""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'Source/AuthorTools/Studio'))
from modular_exports import export_core, export_project


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('core').add_argument('output')
    project = commands.add_parser('project')
    project.add_argument('source')
    project.add_argument('project_id')
    project.add_argument('output')
    args = parser.parse_args()
    try:
        if args.command == 'core':
            destination = export_core(args.output, print)
        else:
            destination = export_project(args.source, args.output, args.project_id, print)
    except (RuntimeError, ValueError, OSError, KeyError) as error:
        parser.exit(1, f'Export failed: {error}\n')
    print(destination)


if __name__ == '__main__':
    main()

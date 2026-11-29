import argparse, sys
from . import __version__, mediawiki, db_make, db_template, collect_title, collect_lang, search_title, lua, cache, wikt_entry, wikt_cites, wikt_reach

MODULES = [mediawiki, db_make, db_template, collect_title, collect_lang, search_title, wikt_entry, wikt_cites, wikt_reach, lua, cache]
COMMANDS = {m.__name__.rsplit(".", 1)[-1].replace("_", "-"): m for m in MODULES}

def build_parser():
    parser = argparse.ArgumentParser(prog="mediawiki-tools")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    subparsers = parser.add_subparsers(dest="command", metavar="COMMAND")
    for name, module in COMMANDS.items():
        subparsers.add_parser(name, parents=[module.build_parser(add_help=False)],
                               help=module.HELP, description=module.HELP)
    return parser

def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.command:
        parser.print_help()
        sys.exit(1)
    COMMANDS[args.command].run(args)

if __name__ == "__main__":
    main()

import argparse, re, sys

HELP = "run a wiki Lua module (Module:...) from the dump (needs the lua extra)"

def build_parser(add_help=True):
    parser = argparse.ArgumentParser(
        prog="mediawiki-tools lua", description=HELP, add_help=add_help,
        epilog="examples: lua hi-translit tr हृदय / lua -t fer sga-IPA show fi0nd")
    parser.add_argument("module", metavar="MODULE", help="module name without 'Module:'")
    parser.add_argument("func", metavar="FUNC", help="exported function")
    parser.add_argument("args", nargs="*", metavar="ARG",
                        help="arguments; with -t, template arguments (NAME=VALUE for named ones)")
    parser.add_argument("-w", "--wiki", default="enwiktionary", help="wiki of the DB (default: enwiktionary)")
    parser.add_argument("-t", "--title", metavar="PAGE",
                        help="call FUNC as {{#invoke:MODULE|FUNC}} on PAGE, from a template with ARGs "
                             "(with --stdin, - takes PAGE from each line)")
    parser.add_argument("--luajit", action="store_true", help="use LuaJIT instead of Lua 5.1")
    parser.add_argument("--stdin", action="store_true",
                        help="read one call per line from stdin: tab-separated ARGs appended to the given ones "
                             "(with -t -, PAGE is the first field); prints one line per call "
                             "(newlines as \\n, errors as ERROR<TAB>message)")
    return parser

NAMED = re.compile(r"^([^=|{}\[\]]+)=(.*)$", re.S)

def run(args):
    try:
        from .scribunto import Scribunto, ScribuntoError
        lua = Scribunto(args.wiki, runtime="luajit21" if args.luajit else "lua51")
    except ModuleNotFoundError as e:
        if e.name and e.name.startswith("lupa"):
            sys.exit("lupa is not installed: install mediawiki-tools[lua]")
        raise

    def one(title, values):
        if title is None:
            return lua.call(args.module, args.func, *values)
        pos, named = [], {}
        for v in values:
            m = NAMED.match(v)
            if m: named[m[1].strip()] = m[2]
            else: pos.append(v)
        return lua.invoke(args.module, args.func, title, *pos, **named)

    if not args.stdin:
        try:
            print(one(args.title, args.args))
        except ScribuntoError as e:
            sys.exit(f"error: {e}")
        return
    for line in sys.stdin:
        fields = line.rstrip("\n").split("\t")
        title = fields.pop(0) if args.title == "-" else args.title
        try:
            r = one(title, list(args.args) + fields)
            print(str(r).replace("\\", "\\\\").replace("\n", "\\n"))
        except ScribuntoError as e:
            print("ERROR\t" + str(e).replace("\n", " "))
        sys.stdout.flush()

def main(argv):
    run(build_parser().parse_args(argv))

if __name__ == "__main__":
    main(sys.argv[1:])

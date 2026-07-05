import io, re, sqlite3, xml.etree.ElementTree as ET

def target_spos_slen(db):
    with open(db, "rb") as f: pass
    with sqlite3.connect(db) as conn:
        cur = conn.cursor()
        target = cur.execute("SELECT value FROM settings WHERE key = 'target'").fetchone()[0]
        spos, slen = [], []
        for r in cur.execute("SELECT sid, spos, slen FROM streams"):
            spos.append(r[1])
            slen.append(r[2])
    return target, spos, slen

pattern1 = re.compile('<([a-z]+).*?>(.+)</')
pattern2 = re.compile('<redirect title="(.+?)"')

def getpages(data):
    with io.StringIO(data.decode("utf-8")) as t:
        title, ns, id, rd = "", 0, 0, None
        while (line := t.readline()):
            line = line.lstrip()
            if (m := pattern1.match(line)):
                tag = m[1]
                if tag == "title":
                    title = entity(m[2])
                elif tag == "ns":
                    ns = int(m[2])
                    id = 0
                    rd = None
                elif id == 0 and tag == "id":
                    id = int(m[2])
                elif tag == "text":
                    yield title, ns, id, rd, iter([m[2]])
            elif (m := pattern2.match(line)):
                rd = entity(m[1])
            elif line.startswith("<text "):
                p = line.find(">")
                if line[p - 1] == "/": continue
                first = line[p + 1:]
                def f():
                    line = first
                    while line:
                        if line.endswith("</text>\n"):
                            line = line[:-8]
                            if line: yield line
                            break
                        else:
                            yield line
                        line = t.readline()
                text = f()
                yield title, ns, id, rd, text
                for _ in text: pass

def getpages_xml(data):
    xml = data.decode("utf-8")
    pages = ET.fromstring(f"<pages>{xml}</pages>")
    for page in pages:
        title = page.find("title").text
        redir = page.find("redirect")
        rd = redir.attrib["title"] if redir else None
        ns = int(page.find("ns").text)
        id = int(page.find("id").text)
        with io.StringIO(page.find("revision/text").text) as text:
            yield title, ns, id, rd, text

def splittext(pattern, text):
    line = next(text, "")
    while line:
        m = pattern.match(line)
        line = next(text, "")
        if m:
            def g():
                nonlocal line
                while line and not pattern.match(line):
                    yield line
                    line = next(text, "")
            yield m[1].strip(), g()

def entity(s):
    if s.find("&") < 0: return s
    return (s.replace("&quot;", '"')
             .replace("&lt;", "<")
             .replace("&gt;", ">")
             .replace("&nbsp;", " ")
             .replace("&amp;", "&")
             .replace("&#039;", "'"))

def removens(t):
    i = t.find(":")
    return t if i < 0 else t[i + 1:]

pcomment = re.compile("<!--.*?-->")
pbracket = re.compile("{{{.+?}}}")
pparam   = re.compile(r"\{\{\{\s*([^{}|]+?)\s*(?:\|([^{}]*))?\}\}\}")
plink    = re.compile(r"\[\[(.+?)\]\]")

def substitute_params(body, args):
    """Replace {{{name}}} / {{{name|default}}} / {{{1}}} in a template body with the actual arguments.

    To handle nesting where the default value is itself another parameter reference,
    such as {{{a|{{{b}}}}}}, repeat the substitution until nothing changes (a fixed point).
    """
    positional = [a for a in args if "=" not in a]
    named = dict(a.split("=", 1) for a in args if "=" in a)
    def rep(m):
        key = m[1]
        if key in named:
            return named[key]
        if key.isdigit() and 0 < int(key) <= len(positional):
            return positional[int(key) - 1]
        return m[2] if m[2] is not None else ""
    while True:
        new_body = pparam.sub(rep, body)
        if new_body == body:
            return new_body
        body = new_body

def replace(templates, s, depth=None):
    """Resolve templates and internal links.

    depth: maximum nesting depth of template expansion (None for unlimited).
    A parameter for experimenting with and investigating the expansion of recursively
    nested templates (e.g. coordinate-label templates on map images) by limiting the depth.
    Once the limit is reached, templates are treated as if unresolved (the last pipe
    segment if there are parameters, otherwise left as-is).
    """
    s = pcomment.sub("", s)
    s = pbracket.sub("", s)
    while (m := plink.search(s)):
        s = s[:m.start()] + m[1].split("|")[-1] + s[m.end():]
    expandable = depth is None or depth > 0
    next_depth = None if depth is None else depth - 1

    def f(s):
        # Match {{ }} in a single pass with a stack (resolved from the inside out).
        # The old implementation "processed the whole remainder with f() and then fed part of it to f() again",
        # reprocessing the same range many times over, so merely adding sibling unresolved templates
        # made the number of calls grow exponentially (e.g. 0.5 s for 20, timeout for 40).
        out = ""
        stack = []  # start positions of unmatched "{{" (indices into out)
        i, n = 0, len(s)
        while i < n:
            two = s[i:i + 2]
            if two == "{{":
                stack.append(len(out))
                out += "{{"
                i += 2
            elif two == "}}" and stack:
                start = stack.pop()
                inner = out[start + 2:]
                s3 = inner.split("|")
                if len(s3) > 1:
                    t = templates.get(s3[0].strip(), None) if expandable else None
                    if t:
                        out = out[:start] + replace(templates, substitute_params(t, s3[1:]), next_depth)
                    else:
                        out = out[:start] + s3[-1]
                else:
                    t = templates.get(s3[0], None) if expandable else None
                    if t:
                        out = out[:start] + replace(templates, t, next_depth)
                    else:
                        out += "}}"  # leave unresolved templates as "{{...}}"
                i += 2
            else:
                out += s[i]
                i += 1
        return out
    return f(s)

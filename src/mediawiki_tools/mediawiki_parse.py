import html, io, re, sqlite3, xml.etree.ElementTree as ET

def resolve_target(db, target):
    """Resolve the settings target (the dump path). A relative path is relative to the DB file's directory"""
    import os
    return target if os.path.isabs(target) else os.path.join(os.path.dirname(os.path.abspath(db)), target)

def target_spos_slen(db):
    with open(db, "rb") as f: pass
    with sqlite3.connect(db) as conn:
        cur = conn.cursor()
        target = resolve_target(db, cur.execute("SELECT value FROM settings WHERE key = 'target'").fetchone()[0])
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
                    title = html.unescape(m[2])
                elif tag == "ns":
                    ns = int(m[2])
                    id = 0
                    rd = None
                elif id == 0 and tag == "id":
                    id = int(m[2])
                elif tag == "text":
                    yield title, ns, id, rd, iter([m[2]])
            elif (m := pattern2.match(line)):
                rd = html.unescape(m[1])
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

def removens(t):
    i = t.find(":")
    return t if i < 0 else t[i + 1:]

# Comments may span lines
pcomment = re.compile("<!--.*?-->", re.DOTALL)
plink    = re.compile(r"\[\[(.+?)\]\]")

def split_toplevel(s, sep="|"):
    """Split s by sep, but not at a sep nested inside {{...}} or {{{...}}}
    (e.g. so as not to misfire when extracting the caption of [[File:x.png|caption {{Foo|bar}}]]
    or splitting the arguments of a template call {{Foo|[[Page|Text]]}}).
    """
    parts, buf, depth, i, n = [], "", 0, 0, len(s)
    while i < n:
        two = s[i:i + 2]
        if two in ("{{", "[["):
            depth += 1
            buf += two
            i += 2
        elif two in ("}}", "]]") and depth > 0:
            depth -= 1
            buf += two
            i += 2
        elif s[i] == sep and depth == 0:
            parts.append(buf)
            buf = ""
            i += 1
        else:
            buf += s[i]
            i += 1
    parts.append(buf)
    return parts

def substitute_params(body, args):
    """Replace {{{name}}} / {{{name|default}}} / {{{1}}} in a template body with the actual arguments.

    A default value may contain not only nested parameter references such as {{{a|{{{b}}}}}}
    but also unexpanded template calls ({{...}}) such as {{{1|Special:Search/{{PAGENAME}}}}},
    so the extent of {{{...}}} is determined by a scanner that tracks brace matching rather than
    a simple regular expression. The default value after the name separator is not expanded here;
    expanding {{...}} in it is left to the subsequent replace().
    """
    positional = [a for a in args if "=" not in a]
    named = dict(a.split("=", 1) for a in args if "=" in a)
    def value_for(name, has_default, default):
        if name in named:
            return named[name]
        if name.isdigit() and 0 < int(name) <= len(positional):
            return positional[int(name) - 1]
        return default if has_default else ""
    def scan(s):
        out, i, n = "", 0, len(s)
        while i < n:
            if s[i:i + 3] == "{{{":
                depth = 1
                j = i + 3
                while j < n and depth > 0:
                    if s[j:j + 3] == "{{{":
                        depth += 1
                        j += 3
                    elif s[j:j + 3] == "}}}":
                        depth -= 1
                        j += 3
                    elif s[j:j + 2] == "{{":
                        k, d2 = j + 2, 1
                        while k < n and d2 > 0:
                            if s[k:k + 2] == "{{":
                                d2 += 1
                                k += 2
                            elif s[k:k + 2] == "}}":
                                d2 -= 1
                                k += 2
                            else:
                                k += 1
                        j = k
                    else:
                        j += 1
                inner = scan(s[i + 3:j - 3])
                name, sep, default = inner.partition("|")
                out += value_for(name.strip(), sep == "|", default)
                i = j
            else:
                out += s[i]
                i += 1
        return out
    return scan(body)

pmagicword = re.compile(r"^(?:subst:|safesubst:|<noinclude/>)*#")
pformatnum = re.compile(r"^(?:subst:|safesubst:|<noinclude/>)*formatnum:\s*", re.IGNORECASE)

# Remove reference tags and non-text tags (discarding their content)
pref     = re.compile(r"<ref\b[^>]*/>|<ref\b[^>]*>.*?</ref>", re.IGNORECASE | re.DOTALL)
# timeline is EasyTimeline extension syntax (not Wikitext) whose content would
# pass through as plain text, so remove it with its content like gallery/math.
pdroptag = re.compile(r"<(gallery|math|timeline)\b[^>]*>.*?</\1>", re.IGNORECASE | re.DOTALL)
# Remove presentational tags (keeping their content, regardless of tag name)
pkeeptag = re.compile(r"</?[a-zA-Z][^>]*>")
pbr      = re.compile(r"<br\s*/?>", re.IGNORECASE)
# Remove category links (metadata, not body text)
pcategory = re.compile(r"\[\[(?:Kategorio|Category):[^\]]*\]\]", re.IGNORECASE)
# Remove interlanguage links (e.g. [[tr:İsmin hâlleri#...]]). They can be told apart from
# [[File:...]] etc. (which start with an uppercase letter) because the language code is 2-3 lowercase letters (+ region subtag).
pinterlang = re.compile(r"\[\[[a-z]{2,3}(?:-[a-z]+)*:[^\]]*\]\]")
ptable    = re.compile(r"\{\|.*?\|\}", re.DOTALL)
# Remnants of unresolved templates that replace() could not resolve (magic words, etc.)
punresolved   = re.compile(r"\{\{[^{}]*\}\}")
# A heading is a whole line; "<==>" in the middle of a line is text
pheading      = re.compile(r"^={2,}[ \t]*(.*?)[ \t]*={2,}[ \t]*$", re.MULTILINE)
pextlink_text = re.compile(r"\[https?://[^\s\]]+\s+([^\]]+)\]")
pextlink_bare = re.compile(r"\[https?://[^\s\]]+\]")
pquote        = re.compile(r"'{2,}")
plistmarker   = re.compile(r"^[*#:;]+\s*")
# Horizontal rule: four or more hyphens at the start of a line (text after it stays)
phr           = re.compile(r"^-{4,}")
# Exclude remnant lines of table/template syntax (lines starting with |, !, {, })
droplineprefixes = ("|", "!", "{", "}")

def strip_quotes(line):
    """Remove the bold/italic markup of one line as MediaWiki's Parser::doQuotes() reads it,
    keeping the apostrophes it shows as text:
    - '''' is an apostrophe followed by ''' (L''''Interkonsento''' -> L'Interkonsento);
    - more than 5 are apostrophes followed by ''''';
    - when both the italics and the bolds are odd in number, one ''' is an apostrophe
      followed by '': preferably after a single-letter word (l'''europa'' -> l'europa),
      else after a longer word, else after a space."""
    parts = pquote.split(line)
    if len(parts) == 1:
        return line
    runs = pquote.findall(line)
    keep = [""] * len(runs)
    italics = bolds = 0
    for i, run in enumerate(runs):
        n = len(run)
        if n == 4:
            keep[i], n = "'", 3
        elif n > 5:
            keep[i], n = "'" * (n - 5), 5
        runs[i] = n
        italics += n in (2, 5)
        bolds += n in (3, 5)
    if italics % 2 and bolds % 2:
        single = multi = space = None
        for i, n in enumerate(runs):
            if n != 3:
                continue
            before = parts[i]
            if before[-1:] == " ":
                if space is None:
                    space = i
            elif before[-2:-1] == " ":
                single = i
                break
            elif multi is None:
                multi = i
        i = next((j for j in (single, multi, space) if j is not None), None)
        if i is not None:
            keep[i] += "'"
    return "".join(p + (keep[i] if i < len(keep) else "") for i, p in enumerate(parts))

def strip(templates, text):
    """Strip markup from Wikitext, producing simple plain text"""
    if not text:
        return ""

    # Remove reference/non-text tags (with their content)
    text = pref.sub("", text)
    text = pdroptag.sub("", text)

    # Remove category links and interlanguage links
    text = pcategory.sub("", text)
    text = pinterlang.sub("", text)

    # Simple removal of tables (those present before template expansion)
    text = ptable.sub("", text)

    # Resolve comments, templates, and internal links
    text = replace(templates, text)

    # Reference/non-text tags inside templates appear only after expansion ({{POLeIDO}} in
    # iowiki is a <ref>), so remove them again; otherwise pkeeptag would keep their content.
    text = pref.sub("", text)
    text = pdroptag.sub("", text)

    # Tables generated only as a result of template expansion ({{Maxim granda urbi|...}} etc.)
    # do not exist before expansion, so remove tables again after expansion.
    text = ptable.sub("", text)

    # Remove remnants of unresolved templates (built-in magic words, etc.)
    while True:
        new_text = punresolved.sub("", text)
        if new_text == text:
            break
        text = new_text

    # Convert <br> to a newline, then remove other presentational tags (keeping their content)
    text = pbr.sub("\n", text)
    text = pkeeptag.sub("", text)

    # Remove heading markup (== text ==)
    text = pheading.sub(r"\1", text)

    # Replace external links [URL text] -> text
    text = pextlink_text.sub(r"\1", text)
    text = pextlink_bare.sub("", text)

    # Remove bold/italic ('', '''), keeping apostrophes that MediaWiki shows as text
    text = "\n".join(strip_quotes(line) for line in text.split("\n"))

    # Strip horizontal rules and list markers but keep the line's text
    lines = []
    for line in text.split("\n"):
        line = phr.sub("", line).strip()
        # A line of apostrophes only (left of a run of more than 5) has no text
        if not line.strip("' ") or line.startswith(droplineprefixes):
            continue
        line = plistmarker.sub("", line).strip()
        if line:
            lines.append(line)

    return "\n".join(lines)

def replace(templates, s):
    """Resolve templates and internal links."""
    s = pcomment.sub("", s)
    while (m := plink.search(s)):
        s = s[:m.start()] + split_toplevel(m[1])[-1] + s[m.end():]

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
                s3 = split_toplevel(inner)
                name = s3[0].strip()
                if pmagicword.match(name):
                    # Parser functions such as {{#if:}}, {{#invoke:}}, {{#switch:}}
                    # have no entity in the templates table; treating them as unresolved templates
                    # would leave the last pipe segment (part of the arguments) behind,
                    # so remove them together with their content.
                    out = out[:start]
                elif (m := pformatnum.match(name)):
                    out = out[:start] + name[m.end():]
                elif len(s3) > 1:
                    t = templates.get(name, None)
                    if t:
                        out = out[:start] + replace(templates, substitute_params(t, s3[1:]))
                    else:
                        out = out[:start] + s3[-1]
                else:
                    t = templates.get(name, None)
                    if t:
                        out = out[:start] + replace(templates, substitute_params(t, []))
                    else:
                        out += "}}"  # leave unresolved templates as "{{...}}"
                i += 2
            else:
                out += s[i]
                i += 1
        return out
    return f(s)

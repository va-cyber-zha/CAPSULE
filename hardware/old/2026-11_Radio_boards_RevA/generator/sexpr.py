"""Minimal S-expression reader/writer for KiCad files."""
import re

_tok = re.compile(r'\s*(\(|\)|"(?:\\.|[^"\\])*"|[^\s()"]+)', re.S)


class Sym(str):
    """Bare (unquoted) atom."""


def parse(text):
    pos = 0
    stack = [[]]
    for m in _tok.finditer(text):
        t = m.group(1)
        if t == '(':
            stack.append([])
        elif t == ')':
            lst = stack.pop()
            stack[-1].append(lst)
        elif t.startswith('"'):
            stack[-1].append(t[1:-1].replace('\\"', '"').replace('\\\\', '\\'))
        else:
            stack[-1].append(Sym(t))
    return stack[0][0]


def q(s):
    return '"' + str(s).replace('\\', '\\\\').replace('"', '\\"') + '"'


def fmt(x):
    if isinstance(x, float):
        s = f"{x:.4f}".rstrip('0').rstrip('.')
        return s if s not in ('-0', '') else '0'
    if isinstance(x, int):
        return str(x)
    return str(x)


def dump(node, indent=0):
    """Serialize nested lists. Plain str -> quoted, Sym -> bare, numbers -> bare."""
    if not isinstance(node, list):
        if isinstance(node, Sym):
            return str(node)
        if isinstance(node, (int, float)):
            return fmt(node)
        return q(node)
    if not node:
        return '()'
    simple = all(not isinstance(c, list) for c in node)
    if simple:
        return '(' + ' '.join(dump(c) for c in node) + ')'
    pad = '\t' * (indent + 1)
    parts = [dump(node[0])]
    out = '(' + parts[0]
    for c in node[1:]:
        if isinstance(c, list):
            out += '\n' + pad + dump(c, indent + 1)
        else:
            out += ' ' + dump(c)
    out += '\n' + '\t' * indent + ')'
    return out


def find(node, key):
    for c in node:
        if isinstance(c, list) and c and c[0] == key:
            return c
    return None


def findall(node, key):
    return [c for c in node if isinstance(c, list) and c and c[0] == key]

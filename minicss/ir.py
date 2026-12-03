"""Composition IR: for every (element, property), all opinions sorted strong to weak.

Strength (strong to weak):
    inline > selected theme > rules in this file > imported rules > default
Inside theme, rules and imports: #id > .class > type.
Same strength: the rule written later wins.

The tree has rules that point at many elements. The IR has no rules any more:
each element carries its own sorted list of opinions, with defaults filled in.
"""
from dataclasses import dataclass

from .schema import ELEMENT_SCHEMA
from .sema import matches, selector_text, value_text

INLINE, THEME, RULE, IMPORT, DEFAULT = 4, 3, 2, 1, 0
SPECIFICITY = {"id": 2, "class": 1, "type": 0}


@dataclass
class Opinion:
    source: str     # e.g. "theme(dark) text", "rule #title", "inline", "default"
    value: object
    rank: tuple     # (level, specificity, order); larger is stronger

    def __str__(self):
        return f"{self.source}={value_text(self.value)}"


@dataclass
class ElementIR:
    path: str
    type: str
    stacks: dict    # property name -> list[Opinion], strongest first

    def resolved(self):
        return {prop: stack[0].value for prop, stack in self.stacks.items()}


def _layers(document, sema):
    """(level, label, rules) for every rule layer, weakest first, so that
    enumerate() gives later rules a higher order number."""
    yield IMPORT, "import", [rule for rule, _source in sema.imported_rules]
    yield RULE, "rule", document.rules
    for theme in document.themes:
        if theme.name == sema.selected_theme:
            yield THEME, f"theme({theme.name})", theme.rules


def build_ir(document, sema):
    rules = []   # (rank, label, rule)
    order = 0
    for level, label, layer_rules in _layers(document, sema):
        for rule in layer_rules:
            order += 1
            rank = (level, SPECIFICITY[rule.selector.kind], order)
            rules.append((rank, f"{label} {selector_text(rule.selector)}", rule))

    result = []
    for info in sema.elements:
        el = info.element
        schema = ELEMENT_SCHEMA[el.type]
        stacks = {prop: [Opinion("default", default, (DEFAULT, 0, 0))]
                  for prop, (_type, default) in schema.items()}
        for i, decl in enumerate(el.inline):
            stacks[decl.name].append(Opinion("inline", decl.value, (INLINE, 0, i)))
        for rank, label, rule in rules:
            if matches(rule.selector, el):
                for decl in rule.decls:
                    stacks[decl.name].append(Opinion(label, decl.value, rank))
        for stack in stacks.values():
            stack.sort(key=lambda o: o.rank, reverse=True)
        result.append(ElementIR(info.path, el.type, stacks))
    return result


def format_ir(elements):
    lines = []
    for el in elements:
        lines.append(f"{el.path} ({el.type})")
        for prop, stack in el.stacks.items():
            lines.append(f"  {prop:<10} : " + " | ".join(str(o) for o in stack))
    return "\n".join(lines)

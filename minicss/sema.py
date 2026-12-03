"""Semantic analysis for miniCSS: imports, paths, declarations and selectors."""
from dataclasses import dataclass
from pathlib import Path

from .ast import Bool, Length, build_ast
from .errors import CompileError
from .frontend import parse
from .schema import ELEMENT_SCHEMA, TYPE_NAMES


@dataclass
class ElementInfo:
    path: str
    element: object


@dataclass
class SemanticIssue:
    code: str
    message: str
    line: int
    column: int
    filename: str
    warning: bool = False

    def format(self):
        level = "warning" if self.warning else "error"
        return (f"{self.filename}:{self.line}:{self.column}: "
                f"{level}[{self.code}]: {self.message}")


@dataclass
class SemanticResult:
    elements: list
    imported_rules: list
    imported_files: list
    themes: list
    selected_theme: str | None
    issues: list

    @property
    def errors(self):
        return [item for item in self.issues if not item.warning]

    @property
    def warnings(self):
        return [item for item in self.issues if item.warning]


def _position(node):
    return max(1, getattr(node, "line", 1)), max(1, getattr(node, "column", 1))


def _issue(issues, code, message, node, filename, warning=False):
    line, column = _position(node)
    issues.append(SemanticIssue(code, message, line, column, str(filename), warning))


def _load_imports(document, filename, issues, stack, visited, collected_rules):
    """Load imported style files depth-first; imported rules stay weaker than local rules.

    filename is the name shown in messages; stack holds resolved paths for cycle checks.
    """
    for imp in document.imports:
        shown = (Path(filename).parent / imp.path).as_posix()
        target = Path(shown).resolve()
        if target in stack:
            _issue(issues, "SEM007",
                   f"import cycle detected through '{imp.path}'", imp, filename)
            continue
        if not target.is_file():
            _issue(issues, "SEM001",
                   f"imported file '{imp.path}' not found", imp, filename)
            continue
        if target in visited:
            continue
        visited.add(target)
        try:
            text = target.read_text(encoding="utf-8")
            imported_doc = build_ast(parse(text))
        except UnicodeDecodeError:
            _issue(issues, "SEM001",
                   f"cannot read imported file '{imp.path}' as UTF-8", imp, filename)
            continue
        except CompileError as exc:
            issues.append(SemanticIssue(
                exc.code, exc.message, exc.line, exc.column, str(shown)))
            continue
        _load_imports(imported_doc, shown, issues, stack + (target,), visited,
                      collected_rules)
        # Imported themes are not selected by the importing document; imports
        # contribute style rules, matching the project specification.
        collected_rules.extend((rule, str(shown)) for rule in imported_doc.rules)


def _walk_elements(elements, parent_path="", output=None, ids=None, issues=None,
                   filename="<input>"):
    if output is None:
        output = []
    if ids is None:
        ids = {}
    if issues is None:
        issues = []
    for element in elements:
        name = element.id if element.id else f"{element.type}_{len(output) + 1}"
        path = f"{parent_path}/{name}"
        output.append(ElementInfo(path, element))
        if element.type not in ELEMENT_SCHEMA:
            _issue(issues, "SEM003",
                   f"unknown element type '{element.type}'", element, filename)
        if element.id:
            if element.id in ids:
                first_line, _ = ids[element.id]
                _issue(issues, "SEM006",
                       f"id '#{element.id}' is already used (line {first_line})",
                       element, filename)
            else:
                ids[element.id] = _position(element)
        _walk_elements(element.children, path, output, ids, issues, filename)
    return output


def _matches(selector, element):
    if selector.kind == "id":
        return element.id == selector.name
    if selector.kind == "class":
        return selector.name in element.classes
    if selector.kind == "type":
        return element.type == selector.name
    return False


def _value_text(value):
    if isinstance(value, Length):
        return f"{value.px}px"
    if isinstance(value, Bool):
        return "true" if value.value else "false"
    return str(value.value)


def _type_error(decl, expected, filename, issues):
    _issue(issues, "SEM005",
           f"property '{decl.name}' expects {TYPE_NAMES[expected]}, "
           f"got {TYPE_NAMES[type(decl.value)]} '{_value_text(decl.value)}'",
           decl, filename)


def _validate_decl(decl, element_type, filename, issues):
    schema = ELEMENT_SCHEMA.get(element_type)
    if schema is None:
        return
    if decl.name not in schema:
        _issue(issues, "SEM004",
               f"property '{decl.name}' is not allowed on '{element_type}'",
               decl, filename)
        return
    expected, _default = schema[decl.name]
    if not isinstance(decl.value, expected):
        _type_error(decl, expected, filename, issues)


def _validate_unmatched_decl(decl, types, filename, issues):
    """A rule with no matching element: the property must exist on one of the
    types the selector could mean, with the right value type."""
    expected = [ELEMENT_SCHEMA[t][decl.name][0] for t in types
                if decl.name in ELEMENT_SCHEMA[t]]
    if not expected:
        _issue(issues, "SEM004", f"unknown property '{decl.name}'", decl, filename)
    elif not any(isinstance(decl.value, e) for e in expected):
        _type_error(decl, expected[0], filename, issues)


def _validate_rule(rule, elements, filename, issues):
    matched_types = sorted({info.element.type for info in elements
                            if _matches(rule.selector, info.element)})
    if matched_types:
        for element_type in matched_types:
            for decl in rule.decls:
                _validate_decl(decl, element_type, filename, issues)
        return
    _issue(issues, "SEM008",
           f"rule '{_selector_text(rule.selector)}' matches no element",
           rule, filename, warning=True)
    sel = rule.selector
    if sel.kind == "type" and sel.name not in ELEMENT_SCHEMA:
        return
    types = [sel.name] if sel.kind == "type" else list(ELEMENT_SCHEMA)
    for decl in rule.decls:
        _validate_unmatched_decl(decl, types, filename, issues)


def _selector_text(selector):
    if selector.kind == "id":
        return f"#{selector.name}"
    if selector.kind == "class":
        return f".{selector.name}"
    return selector.name


def analyze(document, filename):
    """Return a SemanticResult. All semantic errors are accumulated, not raised."""
    filename = str(filename)
    issues = []
    elements = _walk_elements(document.tree, issues=issues, filename=filename)

    # Inline declarations are checked against the element they are attached to.
    for info in elements:
        for decl in info.element.inline:
            _validate_decl(decl, info.element.type, filename, issues)

    imported_rules = []
    visited = set()
    _load_imports(document, filename, issues, (Path(filename).resolve(),), visited,
                  imported_rules)

    # The selected theme must exist in the main document.
    selected_theme = document.uses[0].name if document.uses else None
    for use in document.uses:
        if not any(theme.name == use.name for theme in document.themes):
            _issue(issues, "SEM002",
                   f"theme '{use.name}' is not defined", use, filename)

    # Rules from imported files are checked as rules, but remain a weaker layer.
    for rule, source in imported_rules:
        _validate_rule(rule, elements, source, issues)
    for rule in document.rules:
        _validate_rule(rule, elements, filename, issues)

    # Validate every declared theme, not only the selected one. A currently
    # inactive theme must not hide an invalid property or stale selector.
    for theme in document.themes:
        for rule in theme.rules:
            _validate_rule(rule, elements, filename, issues)

    imported_files = sorted({source for _rule, source in imported_rules})
    # A rule that matches several elements of one type reports a problem once.
    unique = {(i.filename, i.line, i.column, i.code, i.message): i for i in issues}
    issues = sorted(unique.values(), key=lambda i: (i.filename != filename, i.filename,
                                                    i.line, i.column))
    return SemanticResult(elements, imported_rules, imported_files, document.themes,
                          selected_theme, issues)

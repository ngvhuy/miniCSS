"""Write a fully resolved miniCSS document with inline values only (proposal Layer 7)."""
from .ast import String
from .ir import build_ir
from .sema import value_text


def format_value(value):
    # miniCSS strings have no escape sequences, so quoting is enough.
    return f'"{value.value}"' if isinstance(value, String) else value_text(value)


def render_flattened(document, semantic_result):
    """Return flattened source. Caller must ensure semantic analysis has no errors."""
    resolved = {el.path: el.resolved() for el in build_ir(document, semantic_result)}
    path_by_element = {id(info.element): info.path for info in semantic_result.elements}
    lines = ["tree {"]

    def render_element(element, depth):
        indent = "  " * depth
        parts = [element.type]
        if element.id:
            parts.append(f"#{element.id}")
        if element.content is not None:
            parts.append(f'"{element.content}"')
        values = resolved[path_by_element[id(element)]]
        parts.append("[" + "; ".join(f"{prop}: {format_value(v)}"
                                     for prop, v in values.items()) + "]")
        head = indent + " ".join(parts)

        if element.children:
            lines.append(head + " {")
            for child in element.children:
                render_element(child, depth + 1)
            lines.append(indent + "}")
        else:
            lines.append(head + ";")

    for element in document.tree:
        render_element(element, 1)
    lines.append("}")
    return "\n".join(lines) + "\n"

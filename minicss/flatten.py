"""Write a fully resolved miniCSS document with inline values only."""
from .ast import Bool, Color, Int, Length, String
from .ir import build_ir
from .schema import ELEMENT_SCHEMA


def format_value(value):
    if isinstance(value, Color):
        return value.value
    if isinstance(value, Length):
        return f"{value.px}px"
    if isinstance(value, Int):
        return str(value.value)
    if isinstance(value, Bool):
        return "true" if value.value else "false"
    if isinstance(value, String):
        # miniCSS string syntax currently does not define escape sequences.
        return f'"{value.value}"'
    raise TypeError(f"unsupported miniCSS value: {type(value).__name__}")


def _quote(text):
    # The current grammar accepts ordinary quoted strings without embedded
    # quote/newline characters; preserve the source language's representation.
    return f'"{text}"'


def render_flattened(document, semantic_result):
    """Return flattened source. Caller must ensure semantic analysis has no errors."""
    stacks = build_ir(document, semantic_result)
    lines = ["tree {"]
    path_by_element = {id(info.element): info.path for info in semantic_result.elements}

    def render_element(element, path, depth):
        indent = "  " * depth
        parts = [element.type]
        if element.id:
            parts.append(f"#{element.id}")
        if element.content is not None:
            parts.append(_quote(element.content))

        properties = stacks.get(path, {})
        declarations = []
        for property_name in ELEMENT_SCHEMA.get(element.type, {}):
            opinions = properties.get(property_name, [])
            if opinions:
                declarations.append(
                    f"{property_name}: {format_value(opinions[0].value)}"
                )
        parts.append("[" + "; ".join(declarations) + "]")
        head = indent + " ".join(parts)

        if element.children:
            lines.append(head + " {")
            for child in element.children:
                render_element(child, path_by_element[id(child)], depth + 1)
            lines.append(indent + "}")
        else:
            lines.append(head + ";")

    for element in document.tree:
        render_element(element, path_by_element[id(element)], 1)

    lines.append("}")
    return "\n".join(lines) + "\n"

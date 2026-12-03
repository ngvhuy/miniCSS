"""Central schema for miniCSS element types and their style properties."""
from .ast import Color, Length, Int, Bool, String

ELEMENT_SCHEMA = {
    "page": {
        "background": (Color, Color("none")),
        "padding": (Length, Length(0)),
    },
    "box": {
        "background": (Color, Color("none")),
        "padding": (Length, Length(0)),
        "border": (Length, Length(0)),
        "visible": (Bool, Bool(True)),
    },
    "text": {
        "color": (Color, Color("black")),
        "size": (Int, Int(14)),
        "bold": (Bool, Bool(False)),
        "visible": (Bool, Bool(True)),
    },
    "image": {
        "width": (Length, Length(100)),
        "height": (Length, Length(100)),
        "src": (String, String("")),
        "visible": (Bool, Bool(True)),
    },
    "button": {
        "color": (Color, Color("black")),
        "background": (Color, Color("none")),
        "size": (Int, Int(14)),
        "visible": (Bool, Bool(True)),
    },
}

TYPE_NAMES = {
    Color: "color",
    Length: "length",
    Int: "int",
    Bool: "bool",
    String: "string",
}

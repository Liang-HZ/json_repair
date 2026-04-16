import math
from typing import TYPE_CHECKING

from .utils.constants import JSONReturnType
from .utils.json_context import ContextValues

NUMBER_CHARS: set[str] = set("0123456789-.eE/,_")
NUMBER_LITERAL_DELIMITERS: set[str] = set(",]}):")


if TYPE_CHECKING:
    from .json_parser import JSONParser


def _parse_number_like_literal(self: "JSONParser", start_index: int) -> str:
    literal = ""
    self.index = start_index
    char = self.get_char_at()
    while char and not char.isspace() and char not in NUMBER_LITERAL_DELIMITERS:
        literal += char
        self.index += 1
        char = self.get_char_at()
    return literal


def parse_number(self: "JSONParser") -> JSONReturnType:
    # <number> is a valid real number expressed in one of a number of given formats
    start_index = self.index
    number_str = ""
    char = self.get_char_at()
    is_array = self.context.current == ContextValues.ARRAY
    while char and char in NUMBER_CHARS and (not is_array or char != ","):
        if char != "_":
            number_str += char
        self.index += 1
        char = self.get_char_at()
    if (self.get_char_at() or "").isalpha():
        # This started like a number but is actually a bare literal/token; preserve it verbatim.
        return _parse_number_like_literal(self, start_index)
    if number_str and number_str[-1] in "-eE/,":
        # The number ends with a non valid character for a number/currency, rolling back one
        number_str = number_str[:-1]
        self.index -= 1
    try:
        if "," in number_str:
            return number_str
        if "." in number_str or "e" in number_str or "E" in number_str:
            parsed = float(number_str)
            if not math.isfinite(parsed):
                return number_str
            return parsed
        return int(number_str)
    except ValueError:
        return number_str

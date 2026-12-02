"""Validation shared by the standalone rule checker and Island's rule editor."""


def validate_term_whitespace(term):
    """Reject padding in a decoded rule operand, including scoped header/NSE text."""
    field, separator, value = term.partition(":")
    if not separator:
        return
    if field.lower() in {"http_headval", "nse.body"} and ":" in value:
        scope, _, value = value.partition(":")
        field = f"{field}:{scope}"
    if value != value.strip():
        raise ValueError(
            f"{field} has leading or trailing whitespace in {value!r}. "
            "The tag engine trims field values. Remove the surrounding whitespace."
        )

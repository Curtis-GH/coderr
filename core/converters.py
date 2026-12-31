"""URL path converters of the project."""


class IdConverter:
    """A database id; longer numbers do not fit and give a 404."""

    regex = '[0-9]{1,18}'

    def to_python(self, value):
        """Turns the matched text into a number."""
        return int(value)

    def to_url(self, value):
        """Turns a number back into its URL text."""
        return str(value)

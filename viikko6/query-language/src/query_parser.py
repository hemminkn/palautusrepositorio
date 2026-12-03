import re

from matchers import QueryBuilder


_TOKEN = re.compile(r"\s*(>=|=|<|[-+]?\d+|[A-Za-z_][A-Za-z0-9_]*)")
_IDENTIFIER = re.compile(r"[A-Za-z_][A-Za-z0-9_]*\Z")
_INTEGER = re.compile(r"[-+]?\d+\Z")


def _tokenize(query):
    if not isinstance(query, str):
        raise TypeError("query must be a string")

    tokens = []
    position = 0

    while position < len(query):
        if query[position:].isspace():
            break

        match = _TOKEN.match(query, position)
        if match is None:
            raise ValueError(f"Invalid syntax at position {position}")

        tokens.append(match.group(1))
        position = match.end()

    if not tokens:
        raise ValueError("Query must not be empty")

    return tokens


class _Parser:
    def __init__(self, query):
        self._tokens = _tokenize(query)
        self._position = 0

    def parse(self):
        groups = self._parse_or_expression()
        if self._position != len(self._tokens):
            raise ValueError(f"Unexpected token: {self._tokens[self._position]}")

        builders = [self._build_conjunction(group) for group in groups]
        if len(builders) == 1:
            return builders[0].build()
        return QueryBuilder().one_of(*builders).build()

    def _parse_or_expression(self):
        groups = [self._parse_and_expression()]

        while self._match("or"):
            groups.append(self._parse_and_expression())

        return groups

    def _parse_and_expression(self):
        conditions = [self._parse_condition()]

        while self._match("and"):
            conditions.append(self._parse_condition())

        return conditions

    def _build_conjunction(self, conditions):
        builder = QueryBuilder()
        for condition in conditions:
            builder = self._build_condition(condition, builder)
        return builder

    def _parse_condition(self):
        if self._position + 2 >= len(self._tokens):
            raise ValueError("Expected a complete condition")

        attribute, operator, value = self._tokens[self._position:self._position + 3]
        self._position += 3

        if attribute in ("and", "or"):
            raise ValueError(f"Expected an attribute, got: {attribute}")

        if operator == "=":
            if attribute != "team" or value in ("and", "or") or not _IDENTIFIER.fullmatch(value):
                raise ValueError("Only 'team = <team>' conditions support '='")
            return "plays_in", value

        if operator == ">=":
            if not _INTEGER.fullmatch(value):
                raise ValueError("Expected an integer after '>='")
            return "has_at_least", int(value), attribute

        if operator == "<":
            if not _INTEGER.fullmatch(value):
                raise ValueError("Expected an integer after '<'")
            return "has_fewer_than", int(value), attribute

        raise ValueError(f"Unsupported operator: {operator}")

    @staticmethod
    def _build_condition(condition, builder=None):
        if builder is None:
            builder = QueryBuilder()

        method, *arguments = condition
        if method == "plays_in":
            return builder.plays_in(*arguments)
        if method == "has_at_least":
            return builder.has_at_least(*arguments)
        if method == "has_fewer_than":
            return builder.has_fewer_than(*arguments)
        raise ValueError(f"Unsupported condition: {method}")

    def _match(self, expected):
        if self._position < len(self._tokens) and self._tokens[self._position] == expected:
            self._position += 1
            return True
        return False


def parse(query):
    return _Parser(query).parse()

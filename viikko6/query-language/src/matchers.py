class QueryBuilder:
    def __init__(self, matchers=None):
        self.matchers = matchers
        if self.matchers is None:
            self.matchers = []

    def plays_in(self, team):
        return QueryBuilder(self.matchers + [PlaysIn(team)])

    def has_at_least(self, value, attr):
        return QueryBuilder(self.matchers + [HasAtLeast(value, attr)])

    def has_fewer_than(self, value, attr):
        return QueryBuilder(self.matchers + [HasFewerThan(value, attr)])

    def one_of(self, *queries):
        queryhelp = []

        for query in queries:
            queryhelp.append(query.build())

        return QueryBuilder(self.matchers + [Or(*queryhelp)])

    def build(self):
        if len(self.matchers) == 0:
            return All()
        return And(*self.matchers)

class And:
    def __init__(self, *matchers):
        self._matchers = matchers

    def test(self, player):
        for matcher in self._matchers:
            if not matcher.test(player):
                return False

        return True

class All:
    def __init__(self):
        pass

    def test(self, player):
        return True

class Not:
    def __init__(self, operation):
        self.operation = operation

    def test(self, player):
        result = self.operation.test(player)
        return not result

class HasFewerThan:
    def __init__(self, value, attr):
        self._value = value
        self._attr = attr

    def test(self, player):
        player_value = getattr(player, self._attr)

        return player_value < self._value

class Or:
    def __init__(self, *operations):
        self._operations = operations

    def test(self, player):
        for operation in self._operations:
            if operation.test(player) == True:
                return True
        return False


class PlaysIn:
    def __init__(self, team):
        self._team = team

    def test(self, player):
        return player.team == self._team


class HasAtLeast:
    def __init__(self, value, attr):
        self._value = value
        self._attr = attr

    def test(self, player):
        player_value = getattr(player, self._attr)

        return player_value >= self._value


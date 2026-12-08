import unittest

from web import Game, GameFinishedError


class GameTest(unittest.TestCase):
    def test_human_round_updates_score_and_result(self):
        game = Game("human")

        result = game.play_round(["p", "k"])

        self.assertEqual(result["round"]["outcome"], "win")
        self.assertEqual(result["score"], {"player": 1, "opponent": 0, "draws": 0})

    def test_round_outcome_is_independent_of_overall_score(self):
        game = Game("human")

        game.play_round(["k", "p"])
        result = game.play_round(["p", "k"])

        self.assertEqual(result["round"]["outcome"], "win")

    def test_match_does_not_end_at_three_wins_without_two_win_lead(self):
        game = Game("human")

        moves = [["p", "k"], ["k", "p"], ["p", "k"], ["k", "p"], ["p", "k"]]
        for moves_in_round in moves:
            result = game.play_round(moves_in_round)

        self.assertEqual(result["score"], {"player": 3, "opponent": 2, "draws": 0})
        self.assertIsNone(result["winner"])

    def test_match_ends_when_player_reaches_three_and_leads_by_two(self):
        game = Game("human")

        for _ in range(3):
            result = game.play_round(["p", "k"])

        self.assertEqual(result["winner"], 1)
        self.assertEqual(game.state()["winner"], 1)
        self.assertEqual(result["score"]["player"], 3)
        self.assertEqual(result["score"]["opponent"], 0)
        with self.assertRaises(GameFinishedError):
            game.play_round(["p", "k"])

    def test_match_ends_when_player_gains_two_win_lead_after_three_points(self):
        game = Game("human")

        moves = [["p", "k"], ["k", "p"], ["p", "k"], ["k", "p"], ["p", "k"]]
        for moves_in_round in moves:
            result = game.play_round(moves_in_round)

        self.assertIsNone(result["winner"])
        result = game.play_round(["p", "k"])

        self.assertEqual(result["score"], {"player": 4, "opponent": 2, "draws": 0})
        self.assertEqual(result["winner"], 1)

    def test_draws_do_not_count_toward_match_end(self):
        game = Game("human")

        for _ in range(5):
            result = game.play_round(["k", "k"])

        self.assertEqual(result["score"]["draws"], 5)
        self.assertIsNone(result["winner"])

    def test_match_ends_when_opponent_reaches_three_and_leads_by_two(self):
        game = Game("human")

        for _ in range(3):
            result = game.play_round(["k", "p"])

        self.assertEqual(result["winner"], 2)
        self.assertEqual(result["score"]["opponent"], 3)

    def test_match_ends_when_opponent_gains_two_win_lead_after_three_points(self):
        game = Game("human")

        moves = [["k", "p"], ["p", "k"], ["k", "p"], ["p", "k"], ["k", "p"]]
        for moves_in_round in moves:
            result = game.play_round(moves_in_round)

        self.assertIsNone(result["winner"])
        result = game.play_round(["k", "p"])

        self.assertEqual(result["score"], {"player": 2, "opponent": 4, "draws": 0})
        self.assertEqual(result["winner"], 2)

    def test_draw_resets_the_win_lead(self):
        game = Game("human")

        game.play_round(["p", "k"])
        game.play_round(["k", "k"])
        game.play_round(["p", "k"])

        self.assertIsNone(game.state()["winner"])
        self.assertEqual(game.referee.eka_johto, 1)
        self.assertEqual(game.referee.toka_johto, 0)

    def test_opponent_win_resets_player_lead(self):
        game = Game("human")

        game.play_round(["p", "k"])
        game.play_round(["k", "p"])

        self.assertEqual(game.referee.eka_johto, 0)
        self.assertEqual(game.referee.toka_johto, 1)

    def test_ai_round_uses_existing_ai_and_tracks_draw(self):
        game = Game("ai")

        first = game.play_round(["s"])
        second = game.play_round(["s"])

        self.assertEqual(first["round"]["opponent_move"], "p")
        self.assertEqual(first["round"]["outcome"], "win")
        self.assertEqual(second["round"]["outcome"], "draw")
        self.assertEqual(second["score"]["draws"], 1)

    def test_invalid_moves_do_not_change_game_state(self):
        game = Game("human")

        with self.assertRaises(ValueError):
            game.play_round([[],"k"])

        self.assertEqual(game.state()["history"], [])

    def test_advanced_ai_learns_from_previous_player_move(self):
        game = Game("advanced")

        first = game.play_round(["s"])
        second = game.play_round(["p"])

        self.assertEqual(first["round"]["opponent_move"], "k")
        self.assertEqual(second["round"]["opponent_move"], "k")
        self.assertEqual(second["round"]["outcome"], "win")


if __name__ == "__main__":
    unittest.main()

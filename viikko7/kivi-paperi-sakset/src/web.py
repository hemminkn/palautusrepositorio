import json
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from tekoaly import Tekoaly
from tekoaly_parannettu import TekoalyParannettu
from tuomari import Tuomari


STATIC_DIR = Path(__file__).parent / "static"
MOVES = {"k", "p", "s"}
MODE_NAMES = {
    "human": "Ihminen vastaan ihminen",
    "ai": "Ihminen vastaan tekoäly",
    "advanced": "Ihminen vastaan parannettu tekoäly",
}


class GameFinishedError(Exception):
    pass


class Game:
    def __init__(self, mode):
        if not isinstance(mode, str) or mode not in MODE_NAMES:
            raise ValueError("Tuntematon pelimuoto.")

        self.mode = mode
        self.referee = Tuomari()
        self.ai = (
            Tekoaly()
            if mode == "ai"
            else TekoalyParannettu(10)
            if mode == "advanced"
            else None
        )
        self.history = []

    def play_round(self, moves):
        if self.referee.voittaja() is not None:
            raise GameFinishedError("Ottelu on jo päättynyt.")

        expected_moves = 2 if self.mode == "human" else 1
        if (
            not isinstance(moves, list)
            or len(moves) != expected_moves
            or any(not isinstance(move, str) or move not in MOVES for move in moves)
        ):
            raise ValueError("Valitse kivi, paperi tai sakset.")

        player_move = moves[0]
        opponent_move = moves[1] if self.mode == "human" else self.ai.anna_siirto()
        previous_scores = (self.referee.ekan_pisteet, self.referee.tokan_pisteet)
        previous_draws = self.referee.tasapelit
        self.referee.kirjaa_siirto(player_move, opponent_move)

        if self.mode == "advanced":
            self.ai.aseta_siirto(player_move)

        if self.referee.tasapelit > previous_draws:
            outcome = "draw"
        elif self.referee.ekan_pisteet > previous_scores[0]:
            outcome = "win"
        else:
            outcome = "loss"

        round_result = {
            "number": len(self.history) + 1,
            "player_move": player_move,
            "opponent_move": opponent_move,
            "outcome": outcome,
        }
        self.history.append(round_result)

        return {
            "round": round_result,
            "score": {
                "player": self.referee.ekan_pisteet,
                "opponent": self.referee.tokan_pisteet,
                "draws": self.referee.tasapelit,
            },
            "mode": self.mode,
            "winner": self.referee.voittaja(),
        }

    def state(self):
        return {
            "mode": self.mode,
            "mode_name": MODE_NAMES[self.mode],
            "score": {
                "player": self.referee.ekan_pisteet,
                "opponent": self.referee.tokan_pisteet,
                "draws": self.referee.tasapelit,
            },
            "history": self.history,
            "winner": self.referee.voittaja(),
        }


class GameRequestHandler(BaseHTTPRequestHandler):
    games = {}
    static_files = {
        "/": ("index.html", "text/html; charset=utf-8"),
        "/app.js": ("app.js", "text/javascript; charset=utf-8"),
        "/styles.css": ("styles.css", "text/css; charset=utf-8"),
    }

    def do_GET(self):
        path = urlsplit(self.path).path
        if path.startswith("/api/"):
            self._send_json(404, {"error": "Peliä ei löytynyt."})
            return

        static_file = self.static_files.get(path)
        if static_file is None:
            self._send_json(404, {"error": "Sivua ei löytynyt."})
            return

        filename, content_type = static_file
        content = (STATIC_DIR / filename).read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_POST(self):
        path = urlsplit(self.path).path
        try:
            body = self._read_json()
            if path == "/api/games":
                self._create_game(body)
                return

            parts = path.strip("/").split("/")
            if (
                len(parts) == 4
                and parts[0] == "api"
                and parts[1] == "games"
                and parts[3] == "round"
            ):
                self._play_round(parts[2], body)
                return

            self._send_json(404, {"error": "Pyyntöä ei löytynyt."})
        except GameFinishedError as error:
            self._send_json(409, {"error": str(error)})
        except ValueError as error:
            self._send_json(400, {"error": str(error)})

    def _create_game(self, body):
        if not isinstance(body, dict):
            raise ValueError("Pelitiedot puuttuvat.")

        game = Game(body.get("mode"))

        game_id = str(uuid.uuid4())
        self.games[game_id] = game
        self._send_json(201, {"id": game_id, **game.state()})

    def _play_round(self, game_id, body):
        game = self.games.get(game_id)
        if game is None:
            self._send_json(404, {"error": "Peliä ei löytynyt."})
            return
        if not isinstance(body, dict):
            raise ValueError("Siirrot puuttuvat.")

        result = game.play_round(body.get("moves"))
        self._send_json(200, result)

    def _read_json(self):
        try:
            content_length = int(self.headers.get("Content-Length", "0"))
        except ValueError as error:
            raise ValueError("Virheellinen pyyntö.") from error

        if content_length <= 0 or content_length > 1024:
            raise ValueError("Virheellinen pyyntö.")

        try:
            return json.loads(self.rfile.read(content_length))
        except (json.JSONDecodeError, UnicodeDecodeError) as error:
            raise ValueError("Pyyntö ei sisältänyt kelvollista JSON-dataa.") from error

    def _send_json(self, status, data):
        content = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def log_message(self, format_string, *args):
        print(f"{self.address_string()} - {format_string % args}")


def start_server():
    server = ThreadingHTTPServer(("127.0.0.1", 8765), GameRequestHandler)
    print("Kivi, paperi, sakset: http://127.0.0.1:8765")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nPeli suljettiin.")
    finally:
        server.server_close()


if __name__ == "__main__":
    start_server()

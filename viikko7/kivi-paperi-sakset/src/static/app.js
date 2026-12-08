const modeDetails = {
  human: {
    label: "Kaksinpeli",
    title: "Pelaaja vastaan pelaaja",
    subtitle: "Valitkaa molemmat siirtonne. Kumpi vie tämän kierroksen?",
    opponent: "Pelaaja 2",
    opponentName: "Pelaaja 2",
    hint: "Pelaaja 1, valitse siirto",
  },
  ai: {
    label: "Tekoäly",
    title: "Pelaaja vastaan tekoäly",
    subtitle: "Tekoäly luottaa kiertävään siirtosarjaan. Osaatko lukea sitä?",
    opponent: "Tekoäly",
    opponentName: "Tekoäly",
    hint: "Valitse siirto",
  },
  advanced: {
    label: "Oppiva tekoäly",
    title: "Pelaaja vastaan oppiva tekoäly",
    subtitle: "Tekoäly muistaa siirtosi. Vaihtele tyyliäsi ja pysy arvaamattomana.",
    opponent: "Tekoäly",
    opponentName: "Oppiva tekoäly",
    hint: "Valitse siirto",
  },
};

const moveDetails = {
  k: { name: "Kivi", symbol: "✊" },
  p: { name: "Paperi", symbol: "✋" },
  s: { name: "Sakset", symbol: "✌️" },
};

const state = {
  gameId: null,
  mode: null,
  moves: [null, null],
  busy: false,
  finished: false,
};

const homeView = document.querySelector("#home-view");
const gameView = document.querySelector("#game-view");
const historyList = document.querySelector("#history-list");
const moveButtons = document.querySelectorAll(".move-button");

document.querySelectorAll(".mode-card").forEach((card) => {
  card.addEventListener("click", () => startGame(card.dataset.mode));
});

document.querySelector("#back-button").addEventListener("click", () => {
  if (state.busy) return;
  state.gameId = null;
  state.mode = null;
  gameView.hidden = true;
  homeView.hidden = false;
});

moveButtons.forEach((button) => {
  button.addEventListener("click", () => chooseMove(Number(button.dataset.player), button.dataset.move));
});

async function request(path, options = {}) {
  const response = await fetch(path, {
    ...options,
    headers: { "Content-Type": "application/json", ...options.headers },
  });
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.error || "Pyyntö epäonnistui.");
  }
  return data;
}

async function startGame(mode) {
  if (state.busy) return;
  state.busy = true;
  document.querySelectorAll(".mode-card").forEach((card) => {
    card.disabled = true;
  });
  try {
    const game = await request("/api/games", {
      method: "POST",
      body: JSON.stringify({ mode }),
    });
    state.gameId = game.id;
    state.mode = mode;
    state.moves = [null, null];
    state.finished = false;
    document.querySelector("#home-error").hidden = true;
    renderNewGame(game);
    homeView.hidden = true;
    gameView.hidden = false;
    document.querySelector("#game-title").focus?.();
  } catch (error) {
    const homeError = document.querySelector("#home-error");
    homeError.textContent = error.message;
    homeError.hidden = false;
  } finally {
    state.busy = false;
    document.querySelectorAll(".mode-card").forEach((card) => {
      card.disabled = false;
    });
    updateSelectedMoves();
  }
}

function renderNewGame(game) {
  const details = modeDetails[game.mode];
  document.querySelector("#mode-label").textContent = details.label;
  document.querySelector("#game-title").textContent = details.title;
  document.querySelector("#game-subtitle").textContent = details.subtitle;
  document.querySelector("#opponent-caption").textContent = details.opponent;
  document.querySelector("#opponent-name").textContent = details.opponentName;
  document.querySelector("#turn-hint").textContent = details.hint;
  document.querySelector("#player-score").textContent = "0";
  document.querySelector("#opponent-score").textContent = "0";
  document.querySelector("#draw-score").textContent = "0 tasapeliä";
  document.querySelector("#round-label").textContent = "Kierros 01";
  document.querySelector("#player-symbol").textContent = "?";
  document.querySelector("#opponent-symbol").textContent = "?";
  document.querySelector("#player-move-label").textContent = "Valitse siirto";
  document.querySelector("#opponent-move-label").textContent = "Odottaa siirtoa";
  document.querySelector("#round-message-text").textContent = "Valitse ensimmäinen siirto";
  document.querySelector("#round-message").dataset.outcome = "";
  document.querySelector("#controls").hidden = false;
  document.querySelector("#player-two-controls").hidden = game.mode !== "human";
  document.querySelector("#player-one-controls").hidden = false;
  document.querySelector("#history-count").textContent = "0 PELATTU";
  historyList.replaceChildren();
  const emptyHistory = document.createElement("li");
  emptyHistory.id = "empty-history";
  emptyHistory.className = "empty-history";
  emptyHistory.textContent = "Ensimmäinen kierros odottaa sinua.";
  historyList.append(emptyHistory);
  updateSelectedMoves();
}

async function chooseMove(player, move) {
  if (state.busy || state.finished) return;
  state.moves[player] = move;
  updateSelectedMoves();

  if (state.mode !== "human") {
    await playRound([move]);
  } else if (player === 0) {
    document.querySelector("#turn-hint").textContent = "Pelaaja 2, valitse siirto";
    document.querySelector("#round-message-text").textContent = "Pelaaja 1 on valinnut. Pelaaja 2, oma vuoro!";
  } else {
    await playRound([...state.moves]);
  }
}

function updateSelectedMoves() {
  moveButtons.forEach((button) => {
    const player = Number(button.dataset.player);
    button.classList.toggle("selected", button.dataset.move === state.moves[player]);
    button.disabled = state.busy;
  });
  if (state.moves[0]) {
    document.querySelector("#player-symbol").textContent = moveDetails[state.moves[0]].symbol;
    document.querySelector("#player-move-label").textContent = moveDetails[state.moves[0]].name;
  }
  if (state.mode === "human" && state.moves[1]) {
    document.querySelector("#opponent-symbol").textContent = moveDetails[state.moves[1]].symbol;
    document.querySelector("#opponent-move-label").textContent = moveDetails[state.moves[1]].name;
  }
}

async function playRound(moves) {
  state.busy = true;
  const gameId = state.gameId;
  updateSelectedMoves();
  document.querySelector("#round-message-text").textContent = "Katsotaan, mitä kierroksella tapahtuu…";

  try {
    const result = await request(`/api/games/${gameId}/round`, {
      method: "POST",
      body: JSON.stringify({ moves }),
    });
    if (state.gameId !== gameId) return;
    state.moves = [null, null];
    renderRound(result);
  } catch (error) {
    if (state.gameId === gameId) showError(error);
  } finally {
    state.busy = false;
    updateSelectedMoves();
  }
}

function renderRound(result) {
  const { round, score } = result;
  const playerMove = moveDetails[round.player_move];
  const opponentMove = moveDetails[round.opponent_move];

  document.querySelector("#player-score").textContent = score.player;
  document.querySelector("#opponent-score").textContent = score.opponent;
  document.querySelector("#draw-score").textContent = `${score.draws} tasapeli${score.draws === 1 ? "" : "ä"}`;
  document.querySelector("#round-label").textContent = `Kierros ${String(round.number).padStart(2, "0")}`;
  document.querySelector("#player-symbol").textContent = playerMove.symbol;
  document.querySelector("#opponent-symbol").textContent = opponentMove.symbol;
  document.querySelector("#player-move-label").textContent = playerMove.name;
  document.querySelector("#opponent-move-label").textContent = opponentMove.name;

  const message = {
    win: "Kierros sinulle! Hyvä siirto.",
    loss: state.mode === "human" ? "Kierros pelaajalle 2." : "Tekoäly vie tämän kierroksen.",
    draw: "Tasapeli! Uusi kierros ratkaisee.",
  }[round.outcome];
  const roundMessage = document.querySelector("#round-message");
  roundMessage.dataset.outcome = round.outcome;
  document.querySelector("#round-message-text").textContent = message;

  const emptyHistory = document.querySelector("#empty-history");
  if (emptyHistory) emptyHistory.remove();
  const item = document.createElement("li");
  item.className = "history-item";
  const number = document.createElement("span");
  number.className = "history-number";
  number.textContent = String(round.number).padStart(2, "0");
  const moves = document.createElement("span");
  moves.className = "history-moves";
  moves.textContent = `${playerMove.name} vs. ${opponentMove.name}`;
  const outcome = document.createElement("span");
  outcome.className = `history-outcome outcome-${round.outcome}`;
  outcome.textContent = { win: "Voitto", loss: "Tappio", draw: "Tasapeli" }[round.outcome];
  item.append(number, moves, outcome);
  historyList.prepend(item);
  document.querySelector("#history-count").textContent = `${round.number} pelattu`;

  if (state.mode === "human") {
    document.querySelector("#turn-hint").textContent = "Pelaaja 1, valitse seuraava siirto";
  }

  if (result.winner !== null) {
    state.finished = true;
    document.querySelector("#controls").hidden = true;
    roundMessage.dataset.outcome = result.winner === 1 ? "win" : "loss";
    document.querySelector("#round-message-text").textContent =
      result.winner === 1
        ? state.mode === "human"
          ? "Pelaaja 1 voitti ottelun!"
          : "Voitit ottelun!"
        : state.mode === "human"
          ? "Pelaaja 2 voitti ottelun!"
          : `${modeDetails[state.mode].opponentName} voitti ottelun!`;
  }
}

function showError(error) {
  const message = document.querySelector("#round-message");
  message.dataset.outcome = "error";
  document.querySelector("#round-message-text").textContent = error.message;
}

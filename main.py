from env import Game, Player
from policy import RandomPlayer

if __name__ == "__main__":
    players: list[Player] = [
        RandomPlayer("Alice"),
        RandomPlayer("Bob"),
        RandomPlayer("Charlie"),
    ]
    game = Game(players)
    game.play()

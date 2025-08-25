from env import Game, Player
from policy import GreedyPlayer

if __name__ == "__main__":
    players: list[Player] = [
        GreedyPlayer("Alice"),
        GreedyPlayer("Bob"),
        GreedyPlayer("Charlie"),
    ]
    game = Game(players)
    game.play()

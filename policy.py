from dataclasses import dataclass
import random
from env import Card, Player, Rank, new_deck, score_hand
from typing import Literal


class RandomPlayer(Player):
    def get_first_move(
        self, discard_card: Card
    ) -> Literal["draw_from_deck", "draw_from_used"]:
        if random.random() < 0.5:
            return "draw_from_deck"
        else:
            return "draw_from_used"

    def swap(self, card: Card) -> tuple[Card, list[Card]]:
        if random.random() < 0.5:
            return card, self.hand
        else:
            discard_idx = random.randint(0, len(self.hand) - 1)
            discarded = self.hand.pop(discard_idx)
            self.hand.append(card)
            return discarded, self.hand


class GreedyPlayer(Player):
    def __init__(self, name: str):
        super().__init__(name)
        self.proxy_deck = set(new_deck())

    def watch_draw(self, card: Card):
        self.proxy_deck.remove(card)

    @dataclass
    class SwapResult:
        idx: int
        score: int

    def simulate_swaps(self, trump: Rank, card: Card) -> list[SwapResult]:
        scores = [self.SwapResult(idx=-1, score=score_hand(self.hand, trump))]
        for i in range(len(self.hand)):
            score = score_hand(self.hand[:i] + [card] + self.hand[i + 1 :], trump)
            scores.append(self.SwapResult(idx=i, score=score))
        return scores

    def best_swap(self, trump: Rank, card: Card) -> SwapResult:
        swap_results = self.simulate_swaps(trump, card)
        best_move = max(swap_results, key=lambda swap_result: swap_result.score)
        return best_move

    def get_expected_draw_score(self, trump: Rank) -> float:
        scores: list[int] = []
        for drawn_card in self.proxy_deck:
            scores.append(self.best_swap(trump, drawn_card).score)
        return sum(scores) / len(scores)

    def get_first_move(
        self, discard_card: Card, trump: Rank
    ) -> Literal["draw_from_deck", "draw_from_used"]:
        # all possible swaps
        swap_score = self.best_swap(trump, discard_card).score

        expected_draw_score = self.get_expected_draw_score(trump)

        if swap_score > expected_draw_score:
            return "draw_from_deck"
        else:
            return "draw_from_used"

    def swap(self, card: Card, trump: Rank) -> tuple[Card, list[Card]]:
        swap_idx = self.best_swap(trump, card).idx
        if swap_idx == -1:
            print("WARNING: best swap is -1")

        discarded = self.hand.pop(swap_idx)
        self.hand.append(card)

        return discarded, self.hand

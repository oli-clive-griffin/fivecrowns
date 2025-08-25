from dataclasses import dataclass
import random
from env import Card, Player, Rank, new_deck, score_hand
from typing import Literal


class RandomPlayer(Player):
    def get_first_move(
        self, discard_card: Card, trump: Rank
    ) -> Literal["deck", "discard"]:
        if random.random() < 0.5:
            return "deck"
        else:
            return "discard"

    def swap(self, card: Card, trump: Rank) -> tuple[Card, list[Card]]:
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
    
    def watch_reshuffle(self):
        self.proxy_deck = set(new_deck())

    @dataclass
    class SwapResult:
        idx: int | None
        score: int

    def simulate_swaps(self, trump: Rank, card: Card) -> list[SwapResult]:
        scores = [self.SwapResult(idx=None, score=score_hand(self.hand, trump))]
        for i in range(len(self.hand)):
            score = score_hand(swap(self.hand, i, card), trump)
            scores.append(self.SwapResult(idx=i, score=score))
        return scores

    def best_swap(self, trump: Rank, card: Card) -> SwapResult:
        swap_results = self.simulate_swaps(trump, card)
        best_move = min(swap_results, key=lambda swap_result: swap_result.score)
        return best_move

    def get_expected_draw_score(self, trump: Rank) -> float:
        scores: list[int] = []
        for drawn_card in self.proxy_deck:
            scores.append(self.best_swap(trump, drawn_card).score)
        return sum(scores) / len(scores)

    def get_first_move(
        self, discard_card: Card, trump: Rank
    ) -> Literal["deck", "discard"]:
        # all possible swaps
        discard_score = self.best_swap(trump, discard_card).score
        draw_score_expected = self.get_expected_draw_score(trump)
        if discard_score < draw_score_expected:  # lower is better
            return "discard"
        else:
            return "deck"

    def swap(self, card: Card, trump: Rank) -> tuple[Card, list[Card]]:
        swap_idx = self.best_swap(trump, card).idx
        if swap_idx is None:
            return card, self.hand

        discarded = self.hand.pop(swap_idx)
        self.hand.append(card)
        return discarded, self.hand
    
    def hand_assessment(self, discard_card: Card, trump: Rank) -> str:
        discard_swap = self.best_swap(trump, discard_card)
        discard_score = discard_swap.score
        draw_score_expected = self.get_expected_draw_score(trump)
        return f"\n    draw: {draw_score_expected:.2f}  discard: {discard_score}"

    # def hand_assessment(self, discard_card: Card, trump: Rank) -> str:
    #     discard_swap = self.best_swap(trump, discard_card)
    #     if discard_swap.idx is None:
    #         discard_hand_str = "[no swap]"
    #     else:
    #         discard_hand = swap(self.hand, discard_swap.idx, discard_card)
    #         discard_hand.sort(key=int)
    #         discard_hand_str = ' '.join(map(str, discard_hand))

    #     discard_score = discard_swap.score

    #     draw_score_expected = self.get_expected_draw_score(trump)

    #     return f"\n    draw: {draw_score_expected}\n    discard: {discard_hand_str} ({discard_score})"

        



def swap(l: list[Card], i: int, card: Card) -> list[Card]:
    return l[:i] + [card] + l[i + 1 :]
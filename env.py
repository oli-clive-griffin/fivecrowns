from abc import ABC, abstractmethod
from enum import Enum
import random
from typing import Literal


class Rank(Enum):
    THREE = "3"
    FOUR = "4"
    FIVE = "5"
    SIX = "6"
    SEVEN = "7"
    EIGHT = "8"
    NINE = "9"
    TEN = "10"
    JACK = "J"
    QUEEN = "Q"
    KING = "K"

    def __int__(self) -> int:
        if self == Rank.THREE:
            return 3
        elif self == Rank.FOUR:
            return 4
        elif self == Rank.FIVE:
            return 5
        elif self == Rank.SIX:
            return 6
        elif self == Rank.SEVEN:
            return 7
        elif self == Rank.EIGHT:
            return 8
        elif self == Rank.NINE:
            return 9
        elif self == Rank.TEN:
            return 10
        elif self == Rank.JACK:
            return 11
        elif self == Rank.QUEEN:
            return 12
        elif self == Rank.KING:
            return 13
        else:
            raise ValueError(f"Invalid rank: {self}")


class Suit(Enum):
    CLUB = "♣"
    SPADE = "♠"
    STAR = "★"
    HEART = "♥"
    DIAMOND = "♦"


RED = "\033[31m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
BLUE = "\033[34m"
BLACK = "\033[30m"
WHITE_BG = "\033[47m"
BOLD = "\033[1m"
END = "\033[0m"
COLORS = {
    Suit.CLUB: BLACK,
    Suit.SPADE: GREEN,
    Suit.STAR: YELLOW,
    Suit.HEART: RED,
    Suit.DIAMOND: BLUE,
}

class NormalCard:
    def __init__(self, rank: Rank, suit: Suit):
        self.rank = rank
        self.suit = suit

    def __str__(self) -> str:
        start = COLORS[self.suit]
        return f"{WHITE_BG} {start}{self.rank.value} {self.suit.value} {END}"
    
    def __repr__(self) -> str:
        return f"NormalCard({self.rank.value}, {self.suit.value})"

    def __int__(self) -> int:
        return int(self.rank)


class JokerCard:
    def __str__(self) -> str:
        return f"{WHITE_BG}{BOLD} JK {END}"

    def __int__(self) -> int:
        return 14


Card = NormalCard | JokerCard


def score_hand(hand: list[Card], trump: Rank) -> int:
    n = len(hand)
    if n == 0:
        return 0

    # per-card properties
    vals: list[int] = [int(c) for c in hand]
    ranks: list[int | None] = []
    suits: list[Suit | None] = []
    is_wild: list[bool] = []

    for c in hand:
        match c:
            case JokerCard():
                ranks.append(None)
                suits.append(None)
                is_wild.append(True)
            case NormalCard():
                ranks.append(int(c.rank))
                suits.append(c.suit)
                is_wild.append(c.rank == trump)
            case _:  # pyright: ignore[reportUnnecessaryComparison]
                raise ValueError(f"Invalid card: {c}")

    total = sum(vals)
    ALL = 1 << n

    def subset_value(mask: int) -> int:
        s = 0
        i = 0
        m = mask
        while m:
            if m & 1:
                s += vals[i]
            i += 1
            m >>= 1
        return s

    def is_valid_meld(mask: int) -> bool:
        cnt = mask.bit_count()
        if cnt < 3:
            return False

        non_ranks: list[int] = []
        non_suits: list[Suit] = []
        wilds = 0

        i = 0
        m = mask
        while m:
            if m & 1:
                if is_wild[i]:
                    wilds += 1
                else:
                    assert (rank := ranks[i]) is not None
                    non_ranks.append(rank)
                    assert (suit := suits[i]) is not None
                    non_suits.append(suit)
            i += 1
            m >>= 1

        # all wilds => valid (can form book or run)
        if len(non_ranks) == 0:
            return True

        # BOOK: all non-wild ranks equal
        if len(set(non_ranks)) == 1:
            return True

        # RUN: non-wilds must share suit and have distinct ranks; gaps must be fillable by wilds
        if len(set(non_suits)) == 1:
            if len(set(non_ranks)) != len(non_ranks):
                return False  # duplicate rank in same suit -> invalid run
            rs = sorted(non_ranks)
            needed = 0
            for a, b in zip(rs, rs[1:]):
                needed += b - a - 1  # internal gaps
            # we can fill internal gaps with wilds; also single non-wild + wilds -> can extend ends
            if needed <= wilds:
                # final check: total cards after filling internal gaps will be cnt >= 3 (already)
                return True

        return False

    # precompute meld masks and their values
    meld_masks: list[int] = []
    meld_value: dict[int, int] = {}
    for mask in range(1, ALL):
        if is_valid_meld(mask):
            meld_masks.append(mask)
            meld_value[mask] = subset_value(mask)

    # DP: maximum melded value for each mask
    dp = [-1] * ALL
    dp[0] = 0
    for mask in range(1, ALL):
        best = 0  # 0 means no meld used in this mask
        # try all candidate melds that fit inside mask
        for m in meld_masks:
            if (m & mask) == m:
                rem = mask ^ m
                if dp[rem] >= 0:
                    cand = dp[rem] + meld_value[m]
                    if cand > best:
                        best = cand
        dp[mask] = best

    max_melded = dp[ALL - 1]
    return total - max_melded


class Player(ABC):
    def __init__(self, name: str):
        self.name = name
        self.hand: list[Card] = []

    @abstractmethod
    def get_first_move(
        self, discard_card: Card, trump: Rank
    ) -> Literal["deck", "discard"]: ...

    @abstractmethod
    def swap(self, card: Card, trump: Rank) -> tuple[Card, list[Card]]: ...

    def watch_draw(self, card: Card): ...

    def watch_reshuffle(self): ...

    def hand_assessment(self, discard_card: Card, trump: Rank) -> str: return ""


def new_deck() -> list[Card]:
    base: list[Card] = [
        NormalCard(rank, suit)
        for rank in Rank.__members__.values()
        for suit in Suit.__members__.values()
    ]
    jokers: list[Card] = [JokerCard()] * 3
    return base + jokers


class Game:
    def __init__(self, players: list[Player]):
        self.deck: list[Card] = new_deck()
        self.used: list[Card] = []
        self.discard: list[Card] = []

        self.scores = {player: 0 for player in players}
        self.players = players

    def draw_card(self) -> Card:
        if len(self.deck) == 0:
            discard_used = self.discard[:-1]
            self.discard = self.discard[-1:] # handle case where discard is empty
            self.used.extend(discard_used)
            assert len(self.used) > 0, 'sanity check'
            self.deck = self.used
            random.shuffle(self.deck)
            self.used = []
            for player in self.players:
                player.watch_reshuffle()
        return self.deck.pop()

    def play(self):
        random.shuffle(self.deck)
        first_player = random.randint(0, len(self.players) - 1)
        for round in Rank.__members__.values():
            print(f"\n\n\nRound {round}")
            print("-" * 40)
            print("Scores:")
            for player, score in self.scores.items():
                print(f"{player.name:<10}: {score}")

            winner, scores = self.play_round(round, first_player)
            for player, score in scores.items():
                self.scores[player] += score
            first_player = winner

        print(f"\n\n\nFinal Scores:")
        for player, score in self.scores.items():
            print(f"{player.name:<10}: {score}")

    def play_round(
        self, round: Rank, first_player: int
    ) -> tuple[int, dict[Player, int]]:
        # deal
        for player in self.players:
            for _ in range(int(round)):
                player.hand.append(self.draw_card())

        assert len(self.discard) == 0
        self.discard = [self.draw_card()]

        player_idx = first_player

        def p():
            print("\n" * 2)
            self.print(round, player_idx)

        while True:
            p()
            player = self.players[player_idx]
            first_move = player.get_first_move(self.discard[-1], trump=round)
            card = self.draw_card() if first_move == "deck" else self.discard.pop()
            discarded, hand = player.swap(card, trump=round)
            print(f"{player.name} drew {card} from {first_move} and discarded {discarded}")
            self.discard.append(discarded)
            winner = player_idx
            player_idx = (player_idx + 1) % len(self.players)
            if score_hand(hand, round) == 0:
                print(f"\n{BOLD}{player.name} went out!{END}")
                break

        for _ in range(len(self.players) - 1):
            p()
            player = self.players[player_idx]
            first_move = player.get_first_move(self.discard[-1], round)
            card = self.draw_card() if first_move == "deck" else self.discard.pop()
            discarded, _ = player.swap(card, trump=round)
            print(f"{player.name} drew {card} from {first_move} and discarded {discarded}")
            self.discard.append(discarded)
            player_idx = (player_idx + 1) % len(self.players)

        scores = {player: score_hand(player.hand, round) for player in self.players}

        for player in self.players:
            self.used.extend(player.hand)
            player.hand = []
        self.used.extend(self.discard)
        self.discard.clear()

        return winner, scores

    def print(self, round: Rank, turn: int):
        discard = self.discard[-1]
        print(f"Discard: {discard}")
        for i, player in enumerate(self.players):
            sorted_hand = sorted(player.hand, key=int)
            header = " " if turn != i else ">"
            hand = ' '.join(map(str, sorted_hand))
            score = score_hand(player.hand, round)
            print(f"{header} {player.name}: {hand} ({score}) {player.hand_assessment(discard, round)}")

        print(f"Deck:    {'|' * len(self.deck)}")
        print(f"Discard: {'|' * len(self.discard)}")
        print(f"Used:    {'|' * len(self.used)}")

        input()


if __name__ == "__main__":
    hand: list[Card] = [
        NormalCard(Rank.FOUR, Suit.CLUB),
        NormalCard(Rank.JACK, Suit.CLUB),
        NormalCard(Rank.QUEEN, Suit.CLUB),
    ]

    print(score_hand(hand, Rank.THREE))

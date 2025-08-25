import unittest
from env import Card, Rank, Suit, NormalCard, JokerCard, score_hand


class TestHandScore(unittest.TestCase):
    def test_simple_book_no_wilds(self):
        trump = Rank.THREE
        h: list[Card] = [
            NormalCard(Rank.FIVE, Suit.CLUB),
            NormalCard(Rank.FIVE, Suit.SPADE),
            NormalCard(Rank.FIVE, Suit.HEART),
        ]
        self.assertEqual(score_hand(h, trump), 0)

    def test_simple_run_no_wilds(self):
        trump = Rank.KING
        h: list[Card] = [
            NormalCard(Rank.FIVE, Suit.HEART),
            NormalCard(Rank.SIX, Suit.HEART),
            NormalCard(Rank.SEVEN, Suit.HEART),
        ]
        self.assertEqual(score_hand(h, trump), 0)

    def test_book_with_joker(self):
        trump = Rank.THREE
        h: list[Card] = [
            NormalCard(Rank.NINE, Suit.CLUB),
            NormalCard(Rank.NINE, Suit.HEART),
            JokerCard(),
        ]
        self.assertEqual(score_hand(h, trump), 0)

    def test_run_with_joker_fill_gap(self):
        trump = Rank.KING
        h: list[Card] = [
            NormalCard(Rank.FIVE, Suit.DIAMOND),
            NormalCard(Rank.SEVEN, Suit.DIAMOND),
            JokerCard(),
        ]
        self.assertEqual(score_hand(h, trump), 0)

    def test_all_wilds_meld(self):
        trump = Rank.KING
        h: list[Card] = [JokerCard(), JokerCard(), JokerCard()]
        self.assertEqual(score_hand(h, trump), 0)

    def test_trump_as_wild_for_book(self):
        # two 8s and a 7 (trump) -> should form book of 8s using trump as wild
        trump = Rank.SEVEN
        h: list[Card] = [
            NormalCard(Rank.EIGHT, Suit.CLUB),
            NormalCard(Rank.EIGHT, Suit.SPADE),
            NormalCard(Rank.SEVEN, Suit.HEART),
        ]  # this seven is wild
        self.assertEqual(score_hand(h, trump), 0)

    def test_choice_overlap_best_book_vs_run(self):
        # 3♥,4♥,5♥,5♣,5♦ -> best is book of three 5s (15 value) leaving 3+4=7 deadwood -> score 7
        trump = Rank.KING
        h: list[Card] = [
            NormalCard(Rank.THREE, Suit.HEART),
            NormalCard(Rank.FOUR, Suit.HEART),
            NormalCard(Rank.FIVE, Suit.HEART),
            NormalCard(Rank.FIVE, Suit.CLUB),
            NormalCard(Rank.FIVE, Suit.DIAMOND),
        ]
        self.assertEqual(score_hand(h, trump), 7)

    def test_joker_as_deadwood_when_no_meld(self):
        # Joker + 3♣ + 9♦ -> cannot form meld -> total should be 14 + 3 + 9 = 26
        trump = Rank.KING
        h: list[Card] = [
            JokerCard(),
            NormalCard(Rank.THREE, Suit.CLUB),
            NormalCard(Rank.NINE, Suit.DIAMOND),
        ]
        self.assertEqual(score_hand(h, trump), 26)

    def test_mixed_with_trump_and_joker(self):
        # from earlier: this hand actually can be fully partitioned using both wilds -> score 0
        trump = Rank.SEVEN

        h: list[Card] = [
            JokerCard(),
            NormalCard(Rank.SEVEN, Suit.SPADE),  # trump
            NormalCard(Rank.FIVE, Suit.HEART),
            NormalCard(Rank.SIX, Suit.HEART),
            NormalCard(Rank.EIGHT, Suit.CLUB),
            NormalCard(Rank.EIGHT, Suit.DIAMOND),
        ]
        self.assertEqual(score_hand(h, trump), 0)

    def test_example_1(self):
        trump

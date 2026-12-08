"""Модель игральных карт, колоды и руки игрока/дилера."""

import random
from typing import List
from src.config import RANKS, SUITS, VALUES


class Card:
    """Представляет одну игральную карту."""

    def __init__(self, suit: str, rank: str) -> None:
        self.suit = suit
        self.rank = rank

    @property
    def is_red(self) -> bool:
        return self.suit in ("♥", "♦")

    def __str__(self) -> str:
        return f"{self.rank}{self.suit}"


class Deck:
    """Стандартная колода из 52 карт."""

    def __init__(self) -> None:
        self.cards: List[Card] = [Card(suit, rank) for suit in SUITS for rank in RANKS]
        self.shuffle()

    def shuffle(self) -> None:
        """Перемешивает карты в колоде."""
        random.shuffle(self.cards)

    def deal_card(self) -> Card:
        """Извлекает и возвращает верхнюю карту из колоды."""
        return self.cards.pop()


class Hand:
    """Набор карт на руках у игрока или дилера."""

    def __init__(self) -> None:
        self.cards: List[Card] = []

    def add_card(self, card: Card) -> None:
        """Добавляет карту в руку."""
        self.cards.append(card)

    def get_value(self) -> int:
        """Вычисляет сумму очков с учетом гибкого номинала туза (1 или 11)."""
        total = sum(VALUES[card.rank] for card in self.cards)
        has_ace = any(card.rank == "A" for card in self.cards)
        if has_ace and total + 10 <= 21:
            total += 10
        return total

"""Графический интерфейс и логика раундов игры «Блек Джек»."""

import tkinter as tk
from src.cards import Card, Deck, Hand
from src.config import (
    CARD_GAP,
    CARD_HEIGHT,
    CARD_WIDTH,
    DEFAULT_BET,
    INITIAL_BALANCE,
    PANEL_BG,
    TABLE_BG,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)


class BlackjackApp:
    """Основное окно и контроллер игры «Блек Джек»."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Блек Джек (Blackjack)")
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.root.resizable(False, False)

        self.balance = INITIAL_BALANCE
        self.wins = 0
        self.losses = 0
        self.in_play = False
        self.outcome_msg = ""
        self.prompt_msg = "Нажмите «Новая раздача» для старта"

        self.deck = Deck()
        self.player_hand = Hand()
        self.dealer_hand = Hand()

        self._setup_ui()
        self.deal()

    def _setup_ui(self) -> None:
        """Создает игровой стол и нижнюю панель с кнопками."""
        self.canvas = tk.Canvas(
            self.root,
            width=WINDOW_WIDTH,
            height=WINDOW_HEIGHT - 85,
            bg=TABLE_BG,
            highlightthickness=0,
        )
        self.canvas.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        bottom_panel = tk.Frame(self.root, bg=PANEL_BG, height=85)
        bottom_panel.pack(side=tk.BOTTOM, fill=tk.X)

        btn_style = {"font": ("Arial", 12, "bold"), "width": 18, "pady": 6}
        self.deal_btn = tk.Button(bottom_panel, text="Новая раздача (Deal)", command=self.deal, **btn_style)
        self.deal_btn.pack(side=tk.LEFT, padx=30, pady=18)

        self.hit_btn = tk.Button(bottom_panel, text="Взять карту (Hit)", command=self.hit, **btn_style)
        self.hit_btn.pack(side=tk.LEFT, padx=20, pady=18)

        self.stand_btn = tk.Button(bottom_panel, text="Хватит (Stand)", command=self.stand, **btn_style)
        self.stand_btn.pack(side=tk.LEFT, padx=20, pady=18)

    def deal(self) -> None:
        """Начинает новую раздачу карт."""
        if self.in_play:
            self.losses += 1
            self.balance -= DEFAULT_BET
            self.outcome_msg = "Вы сдались в прошлом раунде (-$10)."
        else:
            self.outcome_msg = ""

        self.deck = Deck()
        self.player_hand = Hand()
        self.dealer_hand = Hand()

        for _ in range(2):
            self.player_hand.add_card(self.deck.deal_card())
            self.dealer_hand.add_card(self.deck.deal_card())

        self.in_play = True
        self.prompt_msg = "Взять карту (Hit) или Хватит (Stand)?"
        self._render()

    def hit(self) -> None:
        """Выдает игроку дополнительную карту."""
        if not self.in_play:
            return

        self.player_hand.add_card(self.deck.deal_card())
        if self.player_hand.get_value() > 21:
            self.outcome_msg = "Перебор! Вы проиграли раунд."
            self.prompt_msg = "Сыграть еще раз?"
            self.in_play = False
            self.losses += 1
            self.balance -= DEFAULT_BET
        self._render()

    def stand(self) -> None:
        """Завершает ход игрока и запускает добор карт дилером."""
        if not self.in_play:
            return

        while self.dealer_hand.get_value() < 17:
            self.dealer_hand.add_card(self.deck.deal_card())

        player_score = self.player_hand.get_value()
        dealer_score = self.dealer_hand.get_value()

        if dealer_score > 21:
            self.outcome_msg = f"У дилера перебор ({dealer_score})! Вы победили!"
            self.wins += 1
            self.balance += DEFAULT_BET
        elif dealer_score >= player_score:
            self.outcome_msg = f"Дилер победил ({dealer_score} против {player_score})."
            self.losses += 1
            self.balance -= DEFAULT_BET
        else:
            self.outcome_msg = f"Вы победили ({player_score} против {dealer_score})!"
            self.wins += 1
            self.balance += DEFAULT_BET

        self.in_play = False
        self.prompt_msg = "Сыграть еще раз?"
        self._render()

    def _draw_card(self, card: Card, x: int, y: int, hidden: bool = False) -> None:
        """Рисует карту или рубашку карты на холсте."""
        if hidden:
            self.canvas.create_rectangle(
                x, y, x + CARD_WIDTH, y + CARD_HEIGHT, fill="#8b4513", outline="#ffffff", width=2
            )
            self.canvas.create_rectangle(
                x + 8, y + 8, x + CARD_WIDTH - 8, y + CARD_HEIGHT - 8, outline="#deb887", width=2
            )
            return

        self.canvas.create_rectangle(
            x, y, x + CARD_WIDTH, y + CARD_HEIGHT, fill="#ffffff", outline="#111111", width=2
        )
        color = "#d00000" if card.is_red else "#111111"
        self.canvas.create_text(
            x + 18, y + 20, text=f"{card.rank}\n{card.suit}", fill=color, font=("Arial", 13, "bold")
        )
        self.canvas.create_text(
            x + CARD_WIDTH / 2, y + CARD_HEIGHT / 2 + 6, text=card.suit, fill=color, font=("Arial", 28)
        )

    def _render(self) -> None:
        """Перерисовывает стол, карты и статистику."""
        self.canvas.delete("all")

        self.canvas.create_text(
            135, 35, text="BLACKJACK", fill="#00e5ff", font=("Arial", 24, "bold")
        )
        self.canvas.create_text(
            WINDOW_WIDTH - 210,
            35,
            text=f"Баланс: ${self.balance}  |  Победы: {self.wins}  |  Поражения: {self.losses}",
            fill="#ffffff",
            font=("Arial", 13, "bold"),
        )

        # Рука дилера
        dealer_title = "Дилер" if self.in_play else f"Дилер (очки: {self.dealer_hand.get_value()})"
        self.canvas.create_text(105, 95, text=dealer_title, fill="#ffffff", font=("Arial", 16, "bold"))
        for idx, card in enumerate(self.dealer_hand.cards):
            cx = 60 + idx * (CARD_WIDTH + CARD_GAP)
            self._draw_card(card, cx, 120, hidden=(self.in_play and idx == 0))

        # Сообщения о статусе
        self.canvas.create_text(
            WINDOW_WIDTH / 2, 280, text=self.outcome_msg, fill="#ffea00", font=("Arial", 16, "bold")
        )
        self.canvas.create_text(
            WINDOW_WIDTH / 2, 315, text=self.prompt_msg, fill="#e0fbfc", font=("Arial", 14)
        )

        # Рука игрока
        player_title = f"Игрок (очки: {self.player_hand.get_value()})"
        self.canvas.create_text(135, 355, text=player_title, fill="#ffffff", font=("Arial", 16, "bold"))
        for idx, card in enumerate(self.player_hand.cards):
            cx = 60 + idx * (CARD_WIDTH + CARD_GAP)
            self._draw_card(card, cx, 380, hidden=False)

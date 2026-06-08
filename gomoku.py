# -*- coding: utf-8 -*-
"""
五子棋小游戏
使用 pygame 实现。
两名玩家轮流在 15×15 棋盘上落子，先连成五子者获胜。
"""

import os
import sys

try:
    import pygame
except ImportError:
    print("缺少 pygame 模块，请先安装：pip install pygame")
    sys.exit(1)

# Windows 常见中文字体路径
FONT_CANDIDATES = [
    "C:/Windows/Fonts/msyh.ttc",
    "C:/Windows/Fonts/msyhbd.ttc",
    "C:/Windows/Fonts/msyhl.ttc",
    "C:/Windows/Fonts/simhei.ttf",
    "C:/Windows/Fonts/simsun.ttc",
    "C:/Windows/Fonts/simkai.ttf",
]

BOARD_SIZE = 15
CELL_SIZE = 40
MARGIN = 30
STONE_RADIUS = 16
STATUS_HEIGHT = 50
BTN_HEIGHT = 40
BTN_WIDTH = 120
PADDING = 10

BOARD_PX = MARGIN * 2 + CELL_SIZE * (BOARD_SIZE - 1)
WINDOW_WIDTH = BOARD_PX + PADDING * 2
WINDOW_HEIGHT = BOARD_PX + STATUS_HEIGHT + BTN_HEIGHT + PADDING * 3

EMPTY = 0
BLACK = 1
WHITE = 2

PLAYER_NAMES = {BLACK: "黑棋", WHITE: "白棋"}

BG_COLOR = (222, 184, 135)
LINE_COLOR = (74, 55, 40)
BLACK_STONE = (26, 26, 26)
WHITE_STONE = (245, 245, 245)
WHITE_OUTLINE = (136, 136, 136)
TEXT_COLOR = (40, 40, 40)
BTN_COLOR = (220, 220, 220)
BTN_HOVER = (200, 200, 200)
BTN_BORDER = (120, 120, 120)


class GomokuGame:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("五子棋")
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()

        self.font = load_chinese_font(20)
        self.small_font = load_chinese_font(18)
        self.title_font = load_chinese_font(36)

        self.board: list[list[int]] = []
        self.current_player = BLACK
        self.game_over = False
        self.winner_text = ""
        self.winning_cells: list[tuple[int, int]] = []

        self.btn_rect = pygame.Rect(
            (WINDOW_WIDTH - BTN_WIDTH) // 2,
            BOARD_PX + STATUS_HEIGHT + PADDING * 2,
            BTN_WIDTH,
            BTN_HEIGHT,
        )

        self.reset()

    def reset(self):
        self.board = [[EMPTY] * BOARD_SIZE for _ in range(BOARD_SIZE)]
        self.current_player = BLACK
        self.game_over = False
        self.winner_text = ""
        self.winning_cells = []

    def _board_offset(self) -> tuple[int, int]:
        return PADDING, PADDING

    def _cell_center(self, row: int, col: int) -> tuple[int, int]:
        ox, oy = self._board_offset()
        cx = ox + MARGIN + col * CELL_SIZE
        cy = oy + MARGIN + row * CELL_SIZE
        return cx, cy

    def _pos_to_cell(self, x: int, y: int) -> tuple[int, int] | None:
        ox, oy = self._board_offset()
        col = round((x - ox - MARGIN) / CELL_SIZE)
        row = round((y - oy - MARGIN) / CELL_SIZE)
        if 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE:
            return row, col
        return None

    def _find_winning_cells(self, row: int, col: int) -> list[tuple[int, int]] | None:
        player = self.board[row][col]
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]

        for dr, dc in directions:
            cells = [(row, col)]
            for sign in (1, -1):
                r, c = row + dr * sign, col + dc * sign
                while (
                    0 <= r < BOARD_SIZE
                    and 0 <= c < BOARD_SIZE
                    and self.board[r][c] == player
                ):
                    cells.append((r, c))
                    r += dr * sign
                    c += dc * sign
            if len(cells) >= 5:
                return cells
        return None

    def _place_stone(self, row: int, col: int) -> bool:
        if self.game_over or self.board[row][col] != EMPTY:
            return False

        self.board[row][col] = self.current_player

        winning_cells = self._find_winning_cells(row, col)
        if winning_cells:
            self.game_over = True
            self.winning_cells = winning_cells
            winner = PLAYER_NAMES[self.current_player]
            self.winner_text = f"{winner} 获胜！"
        else:
            self.current_player = WHITE if self.current_player == BLACK else BLACK

        return True

    def _draw_board(self):
        ox, oy = self._board_offset()
        board_rect = pygame.Rect(ox, oy, BOARD_PX, BOARD_PX)
        pygame.draw.rect(self.screen, BG_COLOR, board_rect)

        end = MARGIN + (BOARD_SIZE - 1) * CELL_SIZE
        for i in range(BOARD_SIZE):
            x = ox + MARGIN + i * CELL_SIZE
            pygame.draw.line(
                self.screen, LINE_COLOR, (x, oy + MARGIN), (x, oy + end), 1
            )
            y = oy + MARGIN + i * CELL_SIZE
            pygame.draw.line(
                self.screen, LINE_COLOR, (ox + MARGIN, y), (ox + end, y), 1
            )

        star_points = [3, 7, 11] if BOARD_SIZE == 15 else [3, BOARD_SIZE // 2, BOARD_SIZE - 4]
        for row in star_points:
            for col in star_points:
                cx, cy = self._cell_center(row, col)
                pygame.draw.circle(self.screen, LINE_COLOR, (cx, cy), 4)

    def _draw_stones(self):
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                stone = self.board[row][col]
                if stone == EMPTY:
                    continue
                cx, cy = self._cell_center(row, col)
                color = BLACK_STONE if stone == BLACK else WHITE_STONE
                outline = BLACK_STONE if stone == BLACK else WHITE_OUTLINE
                pygame.draw.circle(self.screen, color, (cx, cy), STONE_RADIUS)
                pygame.draw.circle(self.screen, outline, (cx, cy), STONE_RADIUS, 1)

        for row, col in self.winning_cells:
            cx, cy = self._cell_center(row, col)
            pygame.draw.circle(self.screen, (255, 215, 0), (cx, cy), STONE_RADIUS + 4, 3)

    def _draw_status(self):
        y = BOARD_PX + PADDING
        if self.game_over:
            text = f"游戏结束 — {self.winner_text}（点击「重新开始」再来一局）"
            color = (180, 30, 30)
        else:
            text = f"当前回合：{PLAYER_NAMES[self.current_player]}，请点击棋盘落子"
            color = TEXT_COLOR
        surface = self.font.render(text, True, color)
        rect = surface.get_rect(center=(WINDOW_WIDTH // 2, y + STATUS_HEIGHT // 2))
        self.screen.blit(surface, rect)

    def _draw_victory_banner(self):
        ox, oy = self._board_offset()
        overlay = pygame.Surface((BOARD_PX, BOARD_PX), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 140))
        self.screen.blit(overlay, (ox, oy))

        lines = ["游戏结束", self.winner_text]
        line_surfaces = [self.title_font.render(line, True, (255, 215, 0)) for line in lines]
        total_height = sum(s.get_height() for s in line_surfaces) + 12
        start_y = oy + (BOARD_PX - total_height) // 2

        for i, surface in enumerate(line_surfaces):
            rect = surface.get_rect(center=(WINDOW_WIDTH // 2, start_y + surface.get_height() // 2 + i * (surface.get_height() + 12)))
            shadow = self.title_font.render(lines[i], True, (0, 0, 0))
            shadow_rect = shadow.get_rect(center=(rect.centerx + 2, rect.centery + 2))
            self.screen.blit(shadow, shadow_rect)
            self.screen.blit(surface, rect)

    def _draw_button(self, mouse_pos: tuple[int, int]):
        hovered = self.btn_rect.collidepoint(mouse_pos)
        color = BTN_HOVER if hovered else BTN_COLOR
        pygame.draw.rect(self.screen, color, self.btn_rect, border_radius=4)
        pygame.draw.rect(self.screen, BTN_BORDER, self.btn_rect, 1, border_radius=4)
        label = self.small_font.render("重新开始", True, TEXT_COLOR)
        label_rect = label.get_rect(center=self.btn_rect.center)
        self.screen.blit(label, label_rect)

    def _draw(self, mouse_pos: tuple[int, int]):
        self.screen.fill((245, 245, 245))
        self._draw_board()
        self._draw_stones()
        if self.game_over:
            self._draw_victory_banner()
        self._draw_status()
        self._draw_button(mouse_pos)
        pygame.display.flip()

    def run(self):
        running = True
        while running:
            mouse_pos = pygame.mouse.get_pos()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.btn_rect.collidepoint(event.pos):
                        self.reset()
                    elif not self.game_over:
                        cell = self._pos_to_cell(*event.pos)
                        if cell:
                            self._place_stone(*cell)

            self._draw(mouse_pos)
            self.clock.tick(60)

        pygame.quit()


def load_chinese_font(size: int) -> pygame.font.Font:
    """从系统字体文件加载支持中文的字体。"""
    for path in FONT_CANDIDATES:
        if not os.path.isfile(path):
            continue
        try:
            font = pygame.font.Font(path, size)
            if font.render("中文", True, (0, 0, 0)).get_width() > size:
                return font
        except (OSError, pygame.error):
            continue

    for name in ("Microsoft YaHei", "SimHei", "SimSun", "KaiTi"):
        font = pygame.font.SysFont(name, size)
        if font.render("中文", True, (0, 0, 0)).get_width() > size:
            return font

    return pygame.font.Font(None, size)


def main():
    GomokuGame().run()


if __name__ == "__main__":
    main()

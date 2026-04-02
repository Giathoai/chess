import sys
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, parent_dir)
sys.path.insert(0, current_dir)

import pygame
import chess
from gui.interface import (
    draw_board,
    draw_pieces,
    load_images,
    draw_selected_square,
    draw_legal_moves,
    draw_arrow,
    square_center,
    mouse_pos_to_square,
)
from gui.menu import draw_menu
from core.constants import SQUARE_SIZE
from ai.alphabeta import get_best_move
from ai.mcts import mcts


def handle_ctrl_6_event(screen):
    video_surface = pygame.Surface((133, 100))
    video_surface.fill((0, 255, 0))
    pygame.draw.circle(video_surface, (255, 0, 0), (66, 50), 20)
    video_surface.set_colorkey((0, 255, 0))
    screen.blit(video_surface, (0, 0))


def draw_game_over(screen, result, width, height):
    font = pygame.font.SysFont(None, 64)
    if result == '1-0':
        text = "White Wins!"
    elif result == '0-1':
        text = "Black Wins!"
    else:
        text = "Draw!"

    text_surface = font.render(text, True, (255, 0, 0))
    text_rect = text_surface.get_rect(center=(width // 2, height // 2))

    overlay = pygame.Surface((width, height))
    overlay.set_alpha(128)
    overlay.fill((0, 0, 0))

    screen.blit(overlay, (0, 0))
    screen.blit(text_surface, text_rect)


def run():
    pygame.init()

    screen_width = 8 * SQUARE_SIZE
    screen_height = 8 * SQUARE_SIZE
    screen = pygame.display.set_mode((screen_width, screen_height))
    pygame.display.set_caption("Chess AI - CO3061")

    board = chess.Board()
    images = load_images(SQUARE_SIZE)

    state = 'MENU'
    ai_algo = 'alphabeta'
    depth = 3

    running = True
    selected_square = None

    # arrow state
    arrows = []
    right_dragging = False
    arrow_start_square = None
    arrow_current_pos = None

    while running:
        if state == 'MENU':
            btn1, btn2 = draw_menu(screen, screen_width, screen_height)
            pygame.display.flip()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        if btn1.collidepoint(event.pos):
                            ai_algo = 'alphabeta'
                            state = 'PLAYING'
                        elif btn2.collidepoint(event.pos):
                            ai_algo = 'mcts'
                            state = 'PLAYING'

        elif state == 'PLAYING':
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                elif event.type == pygame.KEYDOWN:
                    mods = pygame.key.get_mods()
                    if event.key == pygame.K_6 and (mods & pygame.KMOD_CTRL):
                        handle_ctrl_6_event(screen)

                elif event.type == pygame.MOUSEBUTTONDOWN and not board.is_game_over():
                    # left click: select / move
                    if event.button == 1 and board.turn == chess.WHITE:
                        square = mouse_pos_to_square(event.pos, SQUARE_SIZE)
                        if square is None:
                            continue

                        if selected_square is None:
                            piece = board.piece_at(square)
                            if piece and piece.color == board.turn:
                                selected_square = square
                        else:
                            move = chess.Move(selected_square, square)

                            if move in board.legal_moves:
                                board.push(move)
                                selected_square = None
                            else:
                                promo_move = chess.Move(selected_square, square, promotion=chess.QUEEN)
                                if promo_move in board.legal_moves:
                                    board.push(promo_move)
                                    selected_square = None
                                else:
                                    # cho phép chọn quân khác cùng màu ngay bằng click trái
                                    piece = board.piece_at(square)
                                    if piece and piece.color == board.turn:
                                        selected_square = square
                                    else:
                                        selected_square = None

                    # right click: start drawing arrow
                    elif event.button == 3:
                        square = mouse_pos_to_square(event.pos, SQUARE_SIZE)
                        if square is not None:
                            right_dragging = True
                            arrow_start_square = square
                            arrow_current_pos = event.pos

                elif event.type == pygame.MOUSEMOTION:
                    if right_dragging:
                        arrow_current_pos = event.pos

                elif event.type == pygame.MOUSEBUTTONUP:
                    if event.button == 3 and right_dragging:
                        end_square = mouse_pos_to_square(event.pos, SQUARE_SIZE)
                        if arrow_start_square is not None and end_square is not None and end_square != arrow_start_square:
                            arrows.append((arrow_start_square, end_square))

                        right_dragging = False
                        arrow_start_square = None
                        arrow_current_pos = None

            if board.turn == chess.BLACK and not board.is_game_over():
                draw_board(screen, SQUARE_SIZE)
                draw_pieces(screen, board, SQUARE_SIZE, images)
                draw_selected_square(screen, selected_square, SQUARE_SIZE)
                draw_legal_moves(screen, board, selected_square, SQUARE_SIZE)

                for start_sq, end_sq in arrows:
                    draw_arrow(screen, square_center(start_sq, SQUARE_SIZE), square_center(end_sq, SQUARE_SIZE))

                pygame.display.flip()

                if ai_algo == 'alphabeta':
                    best_move = get_best_move(board, depth)
                else:
                    best_move = mcts(board, 100)

                if best_move:
                    board.push(best_move)

            draw_board(screen, SQUARE_SIZE)

            # arrows saved
            for start_sq, end_sq in arrows:
                draw_arrow(screen, square_center(start_sq, SQUARE_SIZE), square_center(end_sq, SQUARE_SIZE))

            # arrow preview while dragging
            if right_dragging and arrow_start_square is not None and arrow_current_pos is not None:
                draw_arrow(
                    screen,
                    square_center(arrow_start_square, SQUARE_SIZE),
                    arrow_current_pos
                )

            draw_selected_square(screen, selected_square, SQUARE_SIZE)
            draw_legal_moves(screen, board, selected_square, SQUARE_SIZE)
            draw_pieces(screen, board, SQUARE_SIZE, images)

            if board.is_game_over():
                draw_game_over(screen, board.result(), screen_width, screen_height)

            pygame.display.flip()

    pygame.quit()


if __name__ == '__main__':
    run()
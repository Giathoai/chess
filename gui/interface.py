import pygame
import os
import math
import chess


def load_images(square_size):
    images = {}
    pieces = ['wp', 'wR', 'wN', 'wB', 'wQ', 'wK', 'bp', 'bR', 'bN', 'bB', 'bQ', 'bK']
    base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    for p in pieces:
        path = os.path.join(base_path, 'assets', 'pieces', f'{p}.png')
        if os.path.exists(path):
            img = pygame.image.load(path).convert_alpha()
            img.set_colorkey(img.get_at((0, 0)))
            images[p] = pygame.transform.scale(img, (square_size, square_size))
    return images


def draw_board(screen, square_size):
    colors = [(255, 255, 255), (128, 128, 128)]
    for r in range(8):
        for c in range(8):
            color = colors[(r + c) % 2]
            pygame.draw.rect(screen, color, (c * square_size, r * square_size, square_size, square_size))


def draw_pieces(screen, board, square_size, images):
    for r in range(8):
        for c in range(8):
            piece = board.piece_at(chess.square(c, 7 - r))
            if piece:
                color = 'w' if piece.color == chess.WHITE else 'b'
                p_type = piece.symbol().upper() if piece.piece_type != chess.PAWN else 'p'
                p_key = color + p_type
                if p_key in images:
                    screen.blit(images[p_key], (c * square_size, r * square_size))


def square_to_screen(square, square_size):
    col = chess.square_file(square)
    row = 7 - chess.square_rank(square)
    return col * square_size, row * square_size


def square_center(square, square_size):
    x, y = square_to_screen(square, square_size)
    return x + square_size // 2, y + square_size // 2


def get_legal_targets(board, from_square):
    targets = []
    for move in board.legal_moves:
        if move.from_square == from_square:
            targets.append(move.to_square)
    return targets


def draw_selected_square(screen, selected_square, square_size):
    if selected_square is None:
        return
    x, y = square_to_screen(selected_square, square_size)
    rect = pygame.Rect(x, y, square_size, square_size)
    pygame.draw.rect(screen, (255, 255, 0), rect, 3)


def draw_legal_moves(screen, board, selected_square, square_size):
    if selected_square is None:
        return

    blue = (50, 120, 255)
    targets = get_legal_targets(board, selected_square)

    for to_square in targets:
        x, y = square_to_screen(to_square, square_size)
        target_piece = board.piece_at(to_square)

        if target_piece is None:
            center = (x + square_size // 2, y + square_size // 2)
            pygame.draw.circle(screen, (255, 255, 0), center, square_size // 8)
        else:
            rect = pygame.Rect(x + 4, y + 4, square_size - 8, square_size - 8)
            pygame.draw.rect(screen, (255, 255, 0), rect, 3)


def draw_arrow(screen, start_pos, end_pos, color=(255, 80, 80), width=8):
    dx = end_pos[0] - start_pos[0]
    dy = end_pos[1] - start_pos[1]
    length = math.hypot(dx, dy)

    if length < 10:
        return

    angle = math.atan2(dy, dx)

    head_length = 22
    head_angle = math.pi / 7

    # line body
    end_line_x = end_pos[0] - head_length * math.cos(angle)
    end_line_y = end_pos[1] - head_length * math.sin(angle)
    pygame.draw.line(screen, color, start_pos, (end_line_x, end_line_y), width)

    # arrow head
    left = (
        end_pos[0] - head_length * math.cos(angle - head_angle),
        end_pos[1] - head_length * math.sin(angle - head_angle)
    )
    right = (
        end_pos[0] - head_length * math.cos(angle + head_angle),
        end_pos[1] - head_length * math.sin(angle + head_angle)
    )

    pygame.draw.polygon(screen, color, [end_pos, left, right])


def mouse_pos_to_square(pos, square_size):
    x, y = pos
    col = int(x // square_size)
    row = int(y // square_size)

    if not (0 <= col < 8 and 0 <= row < 8):
        return None

    return chess.square(col, 7 - row)
import pygame
import sys

# Initialize pygame
pygame.init()

# Constants
WIDTH, HEIGHT = 800, 800
BOARD_SIZE = 8
SQUARE_SIZE = WIDTH // BOARD_SIZE
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BROWN = (139, 69, 19)
LIGHT_BROWN = (222, 184, 135)
HIGHLIGHT = (100, 249, 83, 150)
RED = (255, 0, 0)

# Set up the display
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("2-Player Chess")
clock = pygame.time.Clock()

# Load piece images (you'll need to have these image files in the same directory)
# For simplicity, we'll use text representations, but you can replace with images
def load_pieces():
    pieces = {}
    # In a real implementation, you would load images here
    # For this example, we'll use text representations
    return pieces

class Piece:
    def __init__(self, color, piece_type, row, col):
        self.color = color  # 'white' or 'black'
        self.piece_type = piece_type  # 'pawn', 'rook', 'knight', 'bishop', 'queen', 'king'
        self.row = row
        self.col = col
        self.has_moved = False
    
    def get_possible_moves(self, board):
        moves = []
        if self.piece_type == 'pawn':
            moves = self.get_pawn_moves(board)
        elif self.piece_type == 'rook':
            moves = self.get_rook_moves(board)
        elif self.piece_type == 'knight':
            moves = self.get_knight_moves(board)
        elif self.piece_type == 'bishop':
            moves = self.get_bishop_moves(board)
        elif self.piece_type == 'queen':
            moves = self.get_queen_moves(board)
        elif self.piece_type == 'king':
            moves = self.get_king_moves(board)
        return moves
    
    def get_pawn_moves(self, board):
        moves = []
        direction = -1 if self.color == 'white' else 1
        
        # Move forward one square
        if 0 <= self.row + direction < BOARD_SIZE and board[self.row + direction][self.col] is None:
            moves.append((self.row + direction, self.col))
            
            # Move forward two squares from starting position
            if not self.has_moved and 0 <= self.row + 2*direction < BOARD_SIZE and board[self.row + 2*direction][self.col] is None:
                moves.append((self.row + 2*direction, self.col))
        
        # Capture diagonally
        for dc in [-1, 1]:
            if 0 <= self.row + direction < BOARD_SIZE and 0 <= self.col + dc < BOARD_SIZE:
                target = board[self.row + direction][self.col + dc]
                if target is not None and target.color != self.color:
                    moves.append((self.row + direction, self.col + dc))
        
        return moves
    
    def get_rook_moves(self, board):
        moves = []
        directions = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        
        for dr, dc in directions:
            for i in range(1, BOARD_SIZE):
                r, c = self.row + i*dr, self.col + i*dc
                if 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE:
                    if board[r][c] is None:
                        moves.append((r, c))
                    else:
                        if board[r][c].color != self.color:
                            moves.append((r, c))
                        break
                else:
                    break
        return moves
    
    def get_knight_moves(self, board):
        moves = []
        knight_moves = [
            (2, 1), (2, -1), (-2, 1), (-2, -1),
            (1, 2), (1, -2), (-1, 2), (-1, -2)
        ]
        
        for dr, dc in knight_moves:
            r, c = self.row + dr, self.col + dc
            if 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE:
                if board[r][c] is None or board[r][c].color != self.color:
                    moves.append((r, c))
        return moves
    
    def get_bishop_moves(self, board):
        moves = []
        directions = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
        
        for dr, dc in directions:
            for i in range(1, BOARD_SIZE):
                r, c = self.row + i*dr, self.col + i*dc
                if 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE:
                    if board[r][c] is None:
                        moves.append((r, c))
                    else:
                        if board[r][c].color != self.color:
                            moves.append((r, c))
                        break
                else:
                    break
        return moves
    
    def get_queen_moves(self, board):
        # Queen moves like a rook and bishop combined
        return self.get_rook_moves(board) + self.get_bishop_moves(board)
    
    def get_king_moves(self, board):
        moves = []
        directions = [
            (1, 0), (-1, 0), (0, 1), (0, -1),
            (1, 1), (1, -1), (-1, 1), (-1, -1)
        ]
        
        for dr, dc in directions:
            r, c = self.row + dr, self.col + dc
            if 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE:
                if board[r][c] is None or board[r][c].color != self.color:
                    moves.append((r, c))
        
        # Castling (simplified - doesn't check for check)
        if not self.has_moved:
            # Kingside castling
            if (board[self.row][self.col+1] is None and 
                board[self.row][self.col+2] is None and
                board[self.row][self.col+3] is not None and
                board[self.row][self.col+3].piece_type == 'rook' and
                not board[self.row][self.col+3].has_moved):
                moves.append((self.row, self.col+2))
            
            # Queenside castling
            if (board[self.row][self.col-1] is None and 
                board[self.row][self.col-2] is None and
                board[self.row][self.col-3] is None and
                board[self.row][self.col-4] is not None and
                board[self.row][self.col-4].piece_type == 'rook' and
                not board[self.row][self.col-4].has_moved):
                moves.append((self.row, self.col-2))
        
        return moves

class ChessGame:
    def __init__(self):
        self.board = [[None for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
        self.selected_piece = None
        self.possible_moves = []
        self.turn = 'white'
        self.game_over = False
        self.winner = None
        self.initialize_board()
    
    def initialize_board(self):
        # Initialize pawns
        for col in range(BOARD_SIZE):
            self.board[1][col] = Piece('black', 'pawn', 1, col)
            self.board[6][col] = Piece('white', 'pawn', 6, col)
        
        # Initialize other pieces
        back_row = ['rook', 'knight', 'bishop', 'queen', 'king', 'bishop', 'knight', 'rook']
        for col, piece_type in enumerate(back_row):
            self.board[0][col] = Piece('black', piece_type, 0, col)
            self.board[7][col] = Piece('white', piece_type, 7, col)
    
    def draw_board(self):
        # Draw chess board
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                color = LIGHT_BROWN if (row + col) % 2 == 0 else BROWN
                pygame.draw.rect(screen, color, (col * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))
        
        # Draw possible moves
        for row, col in self.possible_moves:
            pygame.draw.rect(screen, HIGHLIGHT, (col * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))
        
        # Draw selected piece
        if self.selected_piece:
            row, col = self.selected_piece.row, self.selected_piece.col
            pygame.draw.rect(screen, HIGHLIGHT, (col * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))
        
        # Draw pieces
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                piece = self.board[row][col]
                if piece:
                    self.draw_piece(piece, row, col)
        
        # Draw turn indicator
        font = pygame.font.SysFont('Arial', 24)
        turn_text = f"Turn: {self.turn.capitalize()}"
        text_surface = font.render(turn_text, True, BLACK)
        screen.blit(text_surface, (10, 10))
        
        # Draw game over message
        if self.game_over:
            font = pygame.font.SysFont('Arial', 48)
            if self.winner:
                game_over_text = f"{self.winner.capitalize()} wins!"
            else:
                game_over_text = "Game Over!"
            text_surface = font.render(game_over_text, True, RED)
            text_rect = text_surface.get_rect(center=(WIDTH//2, HEIGHT//2))
            screen.blit(text_surface, text_rect)
    
    def draw_piece(self, piece, row, col):
        # In a real implementation, you would draw images here
        # For this example, we'll use text representations
        font = pygame.font.SysFont('Arial', 36)
        
        # Map piece types to symbols
        symbols = {
            'pawn': 'P', 'rook': 'R', 'knight': 'N', 
            'bishop': 'B', 'queen': 'Q', 'king': 'K'
        }
        
        text_color = WHITE if piece.color == 'white' else BLACK
        text_surface = font.render(symbols[piece.piece_type], True, text_color)
        text_rect = text_surface.get_rect(center=(col * SQUARE_SIZE + SQUARE_SIZE//2, row * SQUARE_SIZE + SQUARE_SIZE//2))
        screen.blit(text_surface, text_rect)
    
    def handle_click(self, pos):
        if self.game_over:
            return
        
        col = pos[0] // SQUARE_SIZE
        row = pos[1] // SQUARE_SIZE
        
        # Check if click is within board bounds
        if not (0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE):
            return
        
        clicked_piece = self.board[row][col]
        
        # If a piece is already selected
        if self.selected_piece:
            # Check if the clicked square is a valid move
            if (row, col) in self.possible_moves:
                self.move_piece(self.selected_piece, row, col)
                self.selected_piece = None
                self.possible_moves = []
                self.switch_turn()
            # If clicking on another piece of the same color, select that piece instead
            elif clicked_piece and clicked_piece.color == self.turn:
                self.selected_piece = clicked_piece
                self.possible_moves = self.selected_piece.get_possible_moves(self.board)
            else:
                self.selected_piece = None
                self.possible_moves = []
        # If no piece is selected yet
        else:
            if clicked_piece and clicked_piece.color == self.turn:
                self.selected_piece = clicked_piece
                self.possible_moves = self.selected_piece.get_possible_moves(self.board)
    
    def move_piece(self, piece, new_row, new_col):
        # Handle castling
        if piece.piece_type == 'king' and abs(new_col - piece.col) == 2:
            # Kingside castling
            if new_col > piece.col:
                rook = self.board[piece.row][7]
                self.board[piece.row][5] = rook
                self.board[piece.row][7] = None
                rook.col = 5
                rook.has_moved = True
            # Queenside castling
            else:
                rook = self.board[piece.row][0]
                self.board[piece.row][3] = rook
                self.board[piece.row][0] = None
                rook.col = 3
                rook.has_moved = True
        
        # Check if capturing the opponent's king
        target_piece = self.board[new_row][new_col]
        if target_piece and target_piece.piece_type == 'king':
            self.game_over = True
            self.winner = piece.color
        
        # Move the piece
        self.board[piece.row][piece.col] = None
        self.board[new_row][new_col] = piece
        piece.row = new_row
        piece.col = new_col
        piece.has_moved = True
    
    def switch_turn(self):
        self.turn = 'black' if self.turn == 'white' else 'white'
        
        # Check for checkmate or stalemate (simplified)
        if self.is_checkmate():
            self.game_over = True
            self.winner = 'black' if self.turn == 'white' else 'white'
    
    def is_checkmate(self):
        # Simplified checkmate detection
        # In a full implementation, you would check if the king is in check
        # and if there are any legal moves to get out of check
        return False

def main():
    game = ChessGame()
    running = True
    
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Left mouse button
                    game.handle_click(event.pos)
        
        screen.fill(WHITE)
        game.draw_board()
        pygame.display.flip()
        clock.tick(FPS)
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
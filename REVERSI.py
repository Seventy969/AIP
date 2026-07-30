# Reversi/Othello Game
# Creator Full Name: Tan Qi Yuan
# Student ID: 031DDDDD(PSB)/qt24aae(UH)

import pygame
import sys
import random

# Initialize pygame
pygame.init()

# Game configuration constants
WIDTH, HEIGHT = 900, 700  # Screen dimensions
BOARD_SIZE = 8            # 8x8 game board
CELL_SIZE = 65            # Size of each grid cell
BOARD_PADDING = 30        # Padding around game board
ANIMATION_SPEED = 0.15    # Animation speed for piece flipping

# Color definitions RGB/RGBA
BACKGROUND = (45, 50, 60)           # Background
BOARD_COLOR = (0, 100, 0)           # Green board
GRID_COLOR = (20, 80, 20)           # Darker grid lines
BLACK_PIECE = (20, 20, 20)          # Black pieces (player)
WHITE_PIECE = (240, 240, 240)       # White pieces (AI)
SHADOW_COLOR = (20, 20, 20, 150)    # Piece shadows
HIGHLIGHT = (255, 255, 0, 180)      # Piece valid move indicator
TEXT_COLOR = (240, 240, 240)        # UI text
SIDEBAR_COLOR = (60, 60, 60)        # Sidebar background
BUTTON_COLOR = (80, 140, 200)       # Button
BUTTON_HOVER = (110, 170, 230)      # Button hover
MULTIPLAYER_COLOR = (180, 100, 220) # Multiplayer highlight
DIFFICULTY_COLORS = {               # Difficulty levels highlight
    "easy": (70, 180, 80),
    "medium": (255, 180, 40),
    "hard": (220, 70, 70)
}

# Strategic position weights for AI decision-making
POSITION_WEIGHTS = [
    [100, -20, 10,  5,  5, 10, -20, 100],
    [-20, -50, -2, -2, -2, -2, -50, -20],
    [ 10,  -2, -1, -1, -1, -1,  -2,  10],
    [  5,  -2, -1, -1, -1, -1,  -2,   5],
    [  5,  -2, -1, -1, -1, -1,  -2,   5],
    [ 10,  -2, -1, -1, -1, -1,  -2,  10],
    [-20, -50, -2, -2, -2, -2, -50, -20],
    [100, -20, 10,  5,  5, 10, -20, 100]
]

class ReversiGame:
    """Core game logic for Reversi/Othello"""
    def __init__(self):
        # Initialize game state when instance is created
        self.reset_game()
        
    def reset_game(self):
        """Reset game to initial state"""
        # Create empty board
        self.board = [[0 for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
        mid = BOARD_SIZE // 2  # Calculate middle index
        
        # Set starting pieces (Black = -1 / White = 1)
        self.board[mid-1][mid-1] = 1
        self.board[mid][mid] = 1
        self.board[mid-1][mid] = -1
        self.board[mid][mid-1] = -1
        
        # Initialize game state variables
        self.current_player = -1                   # Human (Black) starts first
        self.game_over = False                     # Game is active
        self.winner = None                         # No winner yet
        self.animation_progress = {}               # Dictionary to track piece animations
        self.valid_moves = self.get_valid_moves()  # Find legal moves
        
    def get_valid_moves(self):
        """Get all valid moves for current player"""
        moves = []  # Empty list to store valid move coordinates
        # Check every board position
        for row in range(BOARD_SIZE):             # Loop all rows
            for col in range(BOARD_SIZE):         # Loop all columns
                if self.is_valid_move(row, col):  # Check for legal moves
                    moves.append((row, col))      # Add valid position as (row, col) tuple
        return moves                              # Return list of valid moves
    
    def is_valid_move(self, row, col):
        """Check if move is valid at given position"""
        # Position must be (empty = 0)
        if self.board[row][col] != 0:  # Check any pieces there or not
            return False               # Invalid if ocuppied
            
        # Check all 8 possible directions
        directions = [
            (-1,-1), (-1, 0), (-1, 1),
            ( 0,-1),          ( 0, 1),
            ( 1,-1), ( 1, 0), ( 1, 1)
        ]
        
        opponent = -self.current_player  # Determine opponent's piece value (If current is -1, opponent is 1)
        
        # Loop through each direction for capturable pieces
        for dr, dc in directions:
            r, c = row + dr, col + dc    # Start checking from adjacent cell
            found_opponent = False       # Flag to track opponent pieces
            
            # Traverse in current direction while on board
            while 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE:  # Stay within board bounds
                if self.board[r][c] == opponent:  # Found opponent piece
                    found_opponent = True         
                    r += dr                       # Moves to next position in the same direction
                    c += dc  
                # Valid if we find own piece after opponents
                elif self.board[r][c] == self.current_player and found_opponent:
                    return True  # Valid sandwich found
                else:      # Empty space or same color without opponents in between
                    break  # Stop checking this direction
        return False       # No valid direction found
        
    def make_move(self, row, col):
        """Place piece and flip captured pieces"""
        if not self.is_valid_move(row, col):  # Reject illegal moves
            return False                      
            
        # Start animation for new piece
        self.animation_progress[(row, col)] = 0.0   # Initialize animation state for new piece
        self.board[row][col] = self.current_player  # Place current player's piece on board
        
        # Define all 8 possible directions for capturing
        directions = [
            (-1,-1), (-1, 0), (-1, 1),
            ( 0,-1),          ( 0, 1),
            ( 1,-1), ( 1, 0), ( 1, 1)
        ]
        
        opponent = -self.current_player  # Determine opponent's piece value (If current is -1, opponent is 1)
        pieces_to_flip = []              # List to store coordinates of pieces that need flipping
        
        # Check each direction for capturable pieces
        for dr, dc in directions:
            r, c = row + dr, col + dc # Start from adjacent cell in current direction
            temp_flip = []            # Temporary list for pieces in this direction
            
            # Collect consecutive opponent pieces in direction
            while 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and self.board[r][c] == opponent:  
                temp_flip.append((r, c))  # Add opponent piece to temporary list
                r += dr                   # Move to next position in direction
                c += dc
                
            # Check if sandwich is complete (current player's piece at end)    
            if 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and self.board[r][c] == self.current_player:
                pieces_to_flip.extend(temp_flip)  # Add all temporary pieces to flip list
        
        # Flip captured pieces
        for r, c in pieces_to_flip:
            self.animation_progress[(r, c)] = 0.0   # Start flip animation for this piece
            self.board[r][c] = self.current_player  # Change piece to current player's color
        
        self.current_player = -self.current_player  # Switch to next player
        self.valid_moves = self.get_valid_moves()   # Update valid moves for new player
        
        # Handle no valid moves case
        if not self.valid_moves:
            self.current_player = -self.current_player  # Switch back to original player
            self.valid_moves = self.get_valid_moves()   # Recalculate valid moves
            if not self.valid_moves:                    # If still no valid moves, game over
                self.end_game()
        return True                                     # Move successful
        
    def end_game(self):
        """Determine winner and end game"""
        self.game_over = True  # Set game state to completed
        black_count = 0        # Counter for black pieces
        white_count = 0        # Counter for white pieces
        
        # Count all pieces
        for row in self.board:  
            for cell in row:
                if cell == -1:   # If Black piece
                    black_count += 1
                elif cell == 1:  # If White piece
                    white_count += 1
        
        # Determine winner
        if black_count > white_count:
            self.winner = -1     # Black wins
        elif white_count > black_count:
            self.winner = 1      # White wins
        else:
            self.winner = 0      # Tie
            
    def update_animations(self):
        """Update animation progress for flipping pieces"""
        keys_to_remove = []  # Track completed animations
        # Advance all animations
        for pos, progress in self.animation_progress.items():
            self.animation_progress[pos] = min(1.0, progress + ANIMATION_SPEED)  # Increase progress while capping at 100%
            if self.animation_progress[pos] == 1.0:  # Mark completed animations
                keys_to_remove.append(pos)
        # Remove completed animations
        for key in keys_to_remove:
            del self.animation_progress[key]
    
    def ai_move(self, difficulty):
        """AI selects move based on difficulty"""
        if not self.valid_moves or self.current_player == -1:
            return None
            
        # Easy AI
        if difficulty == "easy":
            # 30% chance to make good move, 70% random
            if random.random() < 0.3:
                # Use position weights
                best_score = -10000   # Initialize low
                best_moves = []       # Store best options
                for move in self.valid_moves:
                    r, c = move
                    score = POSITION_WEIGHTS[r][c]  # Get position value
                    if score > best_score:          # Track best scoring moves
                        best_score = score
                        best_moves = [move]         # New best
                    elif score == best_score:
                        best_moves.append(move)     # Equal best
                return random.choice(best_moves)    # Random best move
            else:
                return random.choice(self.valid_moves)  # Random move
            
        # Medium AI
        elif difficulty == "medium":
            # 70% chance to make good move, 30% random
            if random.random() < 0.7:
                best_score = -10000
                best_moves = []
                for move in self.valid_moves:
                    r, c = move
                    score = POSITION_WEIGHTS[r][c]  # Base value
                    
                    # Strategic bonuses
                    if (r in [0, BOARD_SIZE-1] and c in [0, BOARD_SIZE-1]):  # Corners
                        score += 50
                    elif r in [0, BOARD_SIZE-1] or c in [0, BOARD_SIZE-1]:  # Edges
                        score += 20
                
                    # Track best moves
                    if score > best_score:
                        best_score = score
                        best_moves = [move]
                    elif score == best_score:
                        best_moves.append(move)
                    
                return random.choice(best_moves)
            else:
                return random.choice(self.valid_moves)
                
        # Hard AI
        elif difficulty == "hard":
            # Use minimax with time-limited iterative deepening
            best_move = None
            depth = 1  # Start with shallow search
            
            # Search with increasing depth until time runs out
            while depth <= 6:  # Depth limit
                # Get best move at current depth
                result = self.minimax(self.board, self.current_player, depth, -100000, 100000, True)
                if result[0] is not None:  # If minimax returns a move
                    best_move = result[0]  # Store best move
                depth += 1                 # Increase depth
            
            # Fallback to random if no move found        
            return best_move if best_move else random.choice(self.valid_moves)
        
        return random.choice(self.valid_moves)
    
    def minimax(self, board, player, depth, alpha, beta, maximizing_player):
        """Minimax with alpha-beta pruning"""
        # Base case: max depth reached
        if depth == 0:
            return (None, self.evaluate_board(board, player))  # Evaluate position
        
        # Get valid moves for current player
        valid_moves = self.get_valid_moves_for_board(board, player)
        
        # Handle no valid moves
        if not valid_moves:
            # Check if opponent also has no moves
            opponent_moves = self.get_valid_moves_for_board(board, -player)
            if not opponent_moves:  # Evaluate terminal position (Game Over)
                return (None, self.evaluate_board(board, player))
            else:  # Skip turn
                score = self.minimax(board, -player, depth - 1, alpha, beta, not maximizing_player)[1]
                return (None, score)
        
        best_move = None  # Track best move
        
        # Maximizing player (AI)
        if maximizing_player:
            max_score = -100000  # Initialize low
            for move in valid_moves:
                # Simulate move
                new_board = self.simulate_move(board, move, player)
                # Recursive search - opponent now minimizes, one less depth
                score = self.minimax(new_board, -player, depth - 1, alpha, beta, False)[1]
                
                # Update best move if this branch gave a better score
                if score > max_score:
                    max_score = score
                    best_move = move
                
                # Alpha-beta pruning
                alpha = max(alpha, max_score)  # Update alpha 
                if beta <= alpha:              # Prune branch if maximizer alpha >= minimizer beta
                    break
                    
            return (best_move, max_score)
        # Minimizing player (human)
        else:
            min_score = 100000  # Initialize high
            for move in valid_moves:
                new_board = self.simulate_move(board, move, player)
                score = self.minimax(new_board, -player, depth - 1, alpha, beta, True)[1]
                
                # Update best move
                if score < min_score:
                    min_score = score
                    best_move = move
                
                # Alpha-beta pruning
                beta = min(beta, min_score)  # Update beta
                if beta <= alpha:            # Prune branch
                    break
                    
            return (best_move, min_score)
    
    def get_valid_moves_for_board(self, board, player):
        """Get valid moves for specific board state"""
        moves = []                     # Initialize list
        for row in range(BOARD_SIZE):  # Check all positions
            for col in range(BOARD_SIZE):
                # Validate move for this board state
                if self.is_valid_move_for_board(board, row, col, player):
                    moves.append((row, col))
        return moves
    
    def is_valid_move_for_board(self, board, row, col, player):
        """Check if move is valid for given board state"""
        # Position must be empty
        if board[row][col] != 0:
            return False
        
        # Define all 8 directions    
        directions = [
            (-1, -1), (-1, 0), (-1, 1),
            (0, -1),           (0, 1),
            (1, -1),  (1, 0),   (1, 1)
        ]
        
        opponent = -player  # Calculate opponent value
        
        for dr, dc in directions:
            r, c = row + dr, col + dc  # Start adjacent
            found_opponent = False     # Track opponent pieces
            
            # Follow direction
            while 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE:
                if board[r][c] == opponent:
                    found_opponent = True  # Mark found
                    r += dr                # Move next
                    c += dc
                # Valid if sandwich found
                elif board[r][c] == player and found_opponent:
                    return True
                else:  # Invalid path
                    break
        return False   # No valid direction
    
    def simulate_move(self, board, move, player):
        """Simulate move without affecting real game"""
        # Create deep copy of board state
        new_board = [row[:] for row in board]
        row, col = move  # Unpack move coordinates
        
        # Place piece
        new_board[row][col] = player
        
        # Define all 8 possible directions
        directions = [
            (-1, -1), (-1, 0), (-1, 1),
            (0, -1),           (0, 1),
            (1, -1),  (1, 0),   (1, 1)
        ]
        
        opponent = -player   # Calculate opponent value
        pieces_to_flip = []  # List to store flippable pieces
        
        # Find pieces to flip
        for dr, dc in directions:
            r, c = row + dr, col + dc  # Start adjacent
            temp_flip = []             # Temporary storage
            
            # Collect consecutive opponent pieces
            while 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and new_board[r][c] == opponent:
                temp_flip.append((r, c))  # Add to temp list
                r += dr                   # Move next
                c += dc
                
            # Check if sandwich completed
            if 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and new_board[r][c] == player:
                pieces_to_flip.extend(temp_flip)  # Add to main list
        
        # Flip captured pieces
        for r, c in pieces_to_flip:
            new_board[r][c] = player  # Change to player's color
            
        return new_board  # Return modified board copy
    
    def evaluate_board(self, board, player):
        """Board evaluation for minimax"""
        score = 0             # Initialize score
        opponent = -player    # Calculate opponent
        
        # 1. Piece count difference
        player_count = 0
        opponent_count = 0
        # Count all pieces
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                if board[r][c] == player:
                    player_count += 1
                elif board[r][c] == opponent:
                    opponent_count += 1
                    
        # 2. Positional advantage using the weight matrix
        positional = 0
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                if board[r][c] == player:
                    positional += POSITION_WEIGHTS[r][c]  # Add for player
                elif board[r][c] == opponent:
                    positional -= POSITION_WEIGHTS[r][c]  # Subtract for opponent
        
        # 3. Mobility (move options)
        player_mobility = len(self.get_valid_moves_for_board(board, player))
        opponent_mobility = len(self.get_valid_moves_for_board(board, opponent))
        mobility = player_mobility - opponent_mobility  # Difference
        
        # 4. Corner control
        corners = [(0, 0), (0, 7), (7, 0), (7, 7)]  # All 4 corners
        corner_advantage = 0
        for r, c in corners:
            if board[r][c] == player:
                corner_advantage += 25              # Bonus for player
            elif board[r][c] == opponent:
                corner_advantage -= 25              # Penalty for opponent
                
        # 5. Piece stability
        stability = self.calculate_stability(board, player)
        
        # Weighted combination of factors
        total_score = 0
        total_score += (player_count - opponent_count) * 0.5  # Piece difference
        total_score += positional * 2                         # Positional importance
        total_score += mobility * 10                          # Mobility importance
        total_score += corner_advantage                       # Corner control
        total_score += stability                              # Piece stability
        
        return total_score
    
    def calculate_stability(self, board, player):
        """Calculate piece stability score"""
        opponent = -player
        player_stable = 0     # Player's stable pieces
        opponent_stable = 0   # Opponent's stable pieces
        
        # Corners are always stable (hard to flip)
        corners = [(0, 0), (0, 7), (7, 0), (7, 7)]
        for r, c in corners:
            if board[r][c] == player:
                player_stable += 1
            elif board[r][c] == opponent:
                opponent_stable += 1
        
        # Edge pieces are half stable
        for i in range(1, 7):  # Middle 6 positions on each edge
            # Top edge (row 0)
            if board[0][i] == player:
                player_stable += 0.5
            elif board[0][i] == opponent:
                opponent_stable += 0.5
                
            # Bottom edge (row 7)
            if board[7][i] == player:
                player_stable += 0.5
            elif board[7][i] == opponent:
                opponent_stable += 0.5
                
            # Left edge (column 0)
            if board[i][0] == player:
                player_stable += 0.5
            elif board[i][0] == opponent:
                opponent_stable += 0.5
                
            # Right edge (column 7)
            if board[i][7] == player:
                player_stable += 0.5
            elif board[i][7] == opponent:
                opponent_stable += 0.5
        
        return player_stable - opponent_stable  # Net stability advantage

class Button:
    """Interactive UI button"""
    # Initialize button properties
    def __init__(self, x, y, width, height, text, action=None, radius=8):
        self.rect = pygame.Rect(x, y, width, height)  # Button dimensions
        self.text = text                              # Button label
        self.action = action                          # Click handler
        self.hovered = False                          # Hover state
        self.radius = radius                          # Corner radius for rounded rectangles
        
    def draw(self, surface, font):
        """Render button with hover effect"""
        # Choose color based on hover state
        color = BUTTON_HOVER if self.hovered else BUTTON_COLOR
        pygame.draw.rect(surface, color, self.rect, border_radius=self.radius)             # Draw button background with rounded corners
        pygame.draw.rect(surface, (50, 70, 100), self.rect, 2, border_radius=self.radius)  # Draw button border
        
        # Render button text
        text_surf = font.render(self.text, True, TEXT_COLOR)
        text_rect = text_surf.get_rect(center=self.rect.center)  # Center text
        surface.blit(text_surf, text_rect)                       # Draw text
        
    def check_hover(self, pos):
        """Update hover state based on mouse position"""
        self.hovered = self.rect.collidepoint(pos)  # Check collision
        
    def handle_event(self, event):
        """Handle click events"""
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:  # Left click
            if self.hovered and self.action:   # Clicked while hovered
                self.action()                  # Execute button action
                return True                    # Event handled
        return False                           # Event not handled

class ReversiApp:
    """Main application class"""
    def __init__(self):
        # Initialize display
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("REVERSI/OTHELLO Game (TanQiYuan_031DDDDD)")
        self.clock = pygame.time.Clock()
        
        # Font setup
        self.font = pygame.font.SysFont("Arial", 26)
        self.small_font = pygame.font.SysFont("Arial", 18)
        self.title_font = pygame.font.SysFont("Arial", 40, bold=True)
        
        # Game state
        self.game = ReversiGame()
        self.difficulty = "easy"  # Default difficulty
        self.game_mode = "ai"     # AI vs human
        
        # Create UI buttons
        button_width, button_height = 180, 40
        sidebar_center = 580 + (WIDTH - 580) // 2
        
        # Game mode button
        self.multiplayer_button = Button(
            sidebar_center - button_width//2, 170, 
            button_width, button_height, 
            "Multiplayer", 
            self.toggle_multiplayer
        )
        
        # Difficulty buttons
        self.difficulty_buttons = {
            "easy": Button(
                sidebar_center - button_width//2, 310, 
                button_width, button_height, 
                "Easy", 
                lambda: self.set_difficulty("easy")
            ),
            "medium": Button(
                sidebar_center - button_width//2, 355, 
                button_width, button_height, 
                "Medium", 
                lambda: self.set_difficulty("medium")
            ),
            "hard": Button(
                sidebar_center - button_width//2, 400, 
                button_width, button_height, 
                "Hard", 
                lambda: self.set_difficulty("hard")
            )
        }
        
        # Reset button
        self.reset_button = Button(
            sidebar_center - button_width//2, 220, 
            button_width, button_height, 
            "New Game", 
            self.reset_game
        )
        
    def reset_game(self):
        """Reset game state"""
        self.game.reset_game()
        
    def set_difficulty(self, difficulty):
        """Set AI difficulty level"""
        self.difficulty = difficulty
        self.reset_game()
        
    def toggle_multiplayer(self):
        """Toggle between AI and multiplayer modes"""
        self.game_mode = "multiplayer" if self.game_mode == "ai" else "ai"
        self.reset_game()
        
    def draw_board(self):
        """Render game board and pieces"""
        # Draw board background
        board_rect = pygame.Rect(
            BOARD_PADDING, 
            BOARD_PADDING, 
            CELL_SIZE * BOARD_SIZE, 
            CELL_SIZE * BOARD_SIZE
        )
        pygame.draw.rect(self.screen, BOARD_COLOR, board_rect)
        pygame.draw.rect(self.screen, GRID_COLOR, board_rect, 3)
        
        # Draw grid lines
        for i in range(1, BOARD_SIZE):
            pygame.draw.line(
                self.screen, GRID_COLOR,
                (BOARD_PADDING, BOARD_PADDING + i * CELL_SIZE),
                (BOARD_PADDING + BOARD_SIZE * CELL_SIZE, BOARD_PADDING + i * CELL_SIZE),
                2
            )
            pygame.draw.line(
                self.screen, GRID_COLOR,
                (BOARD_PADDING + i * CELL_SIZE, BOARD_PADDING),
                (BOARD_PADDING + i * CELL_SIZE, BOARD_PADDING + BOARD_SIZE * CELL_SIZE),
                2
            )
        
        # Draw row labels (1-8)
        for i in range(BOARD_SIZE):
            label = self.small_font.render(str(i+1), True, TEXT_COLOR)
            self.screen.blit(label, (BOARD_PADDING - 20, BOARD_PADDING + i * CELL_SIZE + CELL_SIZE//2 - 10))
        
        # Draw column labels (A-H)
        letters = "ABCDEFGH"
        for i in range(BOARD_SIZE):
            label = self.small_font.render(letters[i], True, TEXT_COLOR)
            self.screen.blit(label, (BOARD_PADDING + i * CELL_SIZE + CELL_SIZE//2 - 5, BOARD_PADDING - 25))
        
        # Draw pieces
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                x = BOARD_PADDING + col * CELL_SIZE + CELL_SIZE // 2
                y = BOARD_PADDING + row * CELL_SIZE + CELL_SIZE // 2
                
                piece = self.game.board[row][col]
                anim_progress = self.game.animation_progress.get((row, col), 1.0)
                
                if piece != 0:
                    # Draw piece shadow
                    shadow_offset = 3
                    shadow_radius = int(CELL_SIZE * 0.4 * anim_progress)
                    pygame.draw.circle(
                        self.screen, 
                        SHADOW_COLOR, 
                        (x + shadow_offset, y + shadow_offset), 
                        shadow_radius
                    )
                    
                    # Draw piece
                    radius = int(CELL_SIZE * 0.4 * anim_progress)
                    color = BLACK_PIECE if piece == -1 else WHITE_PIECE
                    pygame.draw.circle(self.screen, color, (x, y), radius)
                    
                    # Draw border
                    border_color = (30, 30, 40) if piece == -1 else (200, 200, 220)
                    pygame.draw.circle(self.screen, border_color, (x, y), radius, 2)
                    
                    # Draw highlight
                    if piece == -1:
                        highlight_pos = (x - radius//3, y - radius//3)
                        highlight_color = (60, 60, 80)
                    else:
                        highlight_pos = (x - radius//4, y - radius//4)
                        highlight_color = (255, 255, 255)
                    
                    pygame.draw.circle(
                        self.screen, 
                        highlight_color, 
                        highlight_pos, 
                        max(3, radius//4)
                    )
        
        # Highlight valid moves
        if (self.game.current_player == -1 or 
            (self.game_mode == "multiplayer" and self.game.current_player == 1)) and not self.game.game_over:
            for row, col in self.game.valid_moves:
                x = BOARD_PADDING + col * CELL_SIZE + CELL_SIZE // 2
                y = BOARD_PADDING + row * CELL_SIZE + CELL_SIZE // 2
                
                radius = int(CELL_SIZE * 0.1)
                pygame.draw.circle(self.screen, HIGHLIGHT, (x, y), radius)
                pygame.draw.circle(self.screen, (200, 200, 0), (x, y), radius, 1)
    
    def draw_sidebar(self):
        """Render game sidebar UI"""
        # Sidebar background
        sidebar_rect = pygame.Rect(580, 0, WIDTH - 580, HEIGHT)
        pygame.draw.rect(self.screen, SIDEBAR_COLOR, sidebar_rect)
        # Vertical divider line
        pygame.draw.line(self.screen, (80, 85, 100), (580, 0), (580, HEIGHT), 3)
        
        # Calculate center positions for sidebar elements
        sidebar_center = 580 + (WIDTH - 580) // 2
        
        # Draw game title
        title = self.title_font.render("REVERSI", True, (220, 220, 100))
        self.screen.blit(title, (sidebar_center - title.get_width()//2, 30))
        
        # Draw current game mode
        mode_text = "Mode: " + ("AI" if self.game_mode == "ai" else "Multiplayer")
        mode_surf = self.font.render(mode_text, True, TEXT_COLOR)
        self.screen.blit(mode_surf, (sidebar_center - mode_surf.get_width()//2, 90))
        
        # Draw current player info 
        if self.game_mode == "ai":
            player_text = "YOUR TURN" if self.game.current_player == -1 else "AI THINKING"
            player_color = (150, 230, 150) if self.game.current_player == -1 else (255, 170, 100)
        else:
            player_text = "BLACK'S TURN" if self.game.current_player == -1 else "WHITE'S TURN"
            player_color = (150, 230, 150) if self.game.current_player == -1 else (255, 255, 200)
            
        player_surf = self.font.render(player_text, True, player_color)
        self.screen.blit(player_surf, (sidebar_center - player_surf.get_width()//2, 130))
        
        # Draw score
        black_count = 0
        white_count = 0
        
        # Count pieces
        for row in self.game.board:
            for cell in row:
                if cell == -1:
                    black_count += 1
                elif cell == 1:
                    white_count += 1
        
        # Draw score circles
        pygame.draw.circle(self.screen, BLACK_PIECE, (sidebar_center - 40, 470), 20)
        pygame.draw.circle(self.screen, WHITE_PIECE, (sidebar_center - 40, 520), 20)
        
        # Draw score text
        score_text = self.font.render(f"Black: {black_count}", True, TEXT_COLOR)
        self.screen.blit(score_text, (sidebar_center - 10, 460))
        score_text = self.font.render(f"White: {white_count}", True, TEXT_COLOR)
        self.screen.blit(score_text, (sidebar_center - 10, 510))
        
        # Draw difficulty section (AI mode only)
        if self.game_mode == "ai":
            diff_text = self.font.render("DIFFICULTY", True, (180, 200, 255))
            self.screen.blit(diff_text, (sidebar_center - diff_text.get_width()//2, 270))
            
            # Highlight current difficulty
            for diff, button in self.difficulty_buttons.items():
                if self.difficulty == diff:
                    highlight_rect = button.rect.inflate(10, 10)
                    pygame.draw.rect(self.screen, DIFFICULTY_COLORS[diff], 
                                    highlight_rect, border_radius=10)
                button.draw(self.screen, self.font)
        
        # Draw game control buttons
        self.reset_button.draw(self.screen, self.font)
        
        # Highlight multiplayer button when active
        if self.game_mode == "multiplayer":
            highlight_rect = self.multiplayer_button.rect.inflate(10, 10)
            pygame.draw.rect(self.screen, MULTIPLAYER_COLOR, 
                            highlight_rect, border_radius=10)
        self.multiplayer_button.draw(self.screen, self.font)
        
        # Draw game over message
        if self.game.game_over:
            msg_rect = pygame.Rect(sidebar_center - 130, 580, 260, 60)
            pygame.draw.rect(self.screen, (70, 40, 50), msg_rect, border_radius=12)
            pygame.draw.rect(self.screen, (150, 80, 80), msg_rect, 3, border_radius=12)
            
            if self.game.winner == -1:
                message = "BLACK WINS!"
                color = (150, 255, 150)
            elif self.game.winner == 1:
                message = "WHITE WINS!"
                color = (255, 150, 150)
            else:
                message = "IT'S A TIE!"
                color = (220, 220, 150)
                
            game_over_surf = self.font.render(message, True, color)
            self.screen.blit(game_over_surf, 
                            (sidebar_center - game_over_surf.get_width()//2, 
                             600))
    
    def handle_events(self):
        """Handle user input events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
            # Handle button clicks
            self.reset_button.handle_event(event)
            self.multiplayer_button.handle_event(event)
            
            # Handle difficulty buttons
            for button in self.difficulty_buttons.values():
                button.handle_event(event)
            
            # Handle board clicks
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if (not self.game.game_over and 
                    (self.game.current_player == -1 or 
                     (self.game_mode == "multiplayer" and self.game.current_player == 1))):
                    x, y = event.pos
                    board_x = x - BOARD_PADDING
                    board_y = y - BOARD_PADDING
                    
                    # Convert to grid position
                    if 0 <= board_x < BOARD_SIZE * CELL_SIZE and 0 <= board_y < BOARD_SIZE * CELL_SIZE:
                        col = board_x // CELL_SIZE
                        row = board_y // CELL_SIZE
                        self.game.make_move(row, col)
        
    def update(self):
        """Update game state"""
        # Advance animations
        self.game.update_animations()
        
        # Update button hover states
        mouse_pos = pygame.mouse.get_pos()
        self.reset_button.check_hover(mouse_pos)
        self.multiplayer_button.check_hover(mouse_pos)
        for button in self.difficulty_buttons.values():
            button.check_hover(mouse_pos)
        
        # AI move
        if (self.game_mode == "ai" and 
            self.game.current_player == 1 and 
            not self.game.game_over):
            # AI makes move immediately
            ai_move = self.game.ai_move(self.difficulty)
            if ai_move:
                row, col = ai_move
                self.game.make_move(row, col)
    
    def run(self):
        """Main game loop"""
        while True:
            self.screen.fill(BACKGROUND)
            
            self.handle_events()
            self.update()
            
            self.draw_board()
            self.draw_sidebar()
            
            pygame.display.flip()  # Update display
            self.clock.tick(60)    # Maintain 60 FPS

if __name__ == "__main__":
    app = ReversiApp()
    app.run()
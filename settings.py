# import the pygame module as pg so that we can use it within our code
import pygame as pg

# settings of the screen
WIDTH = 800
HEIGHT = 1024
TITLE = "Dungeon Escape"
TILESIZE = 32
FPS = 30
FONT_NAME = "VT323-Regular.ttf"

# colors
BGCOLOR = (70, 70, 70)
WHITE   = (255, 255, 255)
BLACK   = (0, 0, 0)
GRAY    = (128, 128, 128)
DARK_GRAY = (169, 169, 169)
SILVER  = (192, 192, 192)
RED     = (255, 0, 0)
MAROON  = (128, 0, 0)
ORANGE  = (255, 165, 0)
YELLOW  = (255, 255, 0)
GOLD    = (255, 215, 0)
OLIVE   = (128, 128, 0)
LIME    = (50, 205, 50)
GREEN   = (0, 255, 0)
DARK_GREEN = (0, 100, 0)
TEAL    = (0, 128, 128)
CYAN    = (0, 255, 255)
SKY_BLUE = (135, 206, 235)
BLUE    = (0, 0, 255)
NAVY    = (0, 0, 128)
PURPLE  = (128, 0, 128)
VIOLET  = (238, 130, 238)
MAGENTA = (255, 0, 255)
PINK    = (255, 192, 203)
BROWN   = (139, 69, 19)
BEIGE   = (245, 245, 220)

# colors used to identify each player
PLAYER1_COLOR = (210, 70, 70)
PLAYER2_COLOR = (50, 155, 80)

# player settings
PLAYER_SPEED = 30
PLAYER_ACC = 2
PLAYER_GRAV = 4
PLAYER_FRIC = -0.25
PLAYER_HIT_RECT = pg.Rect(0,0, TILESIZE-5, TILESIZE-5)
PLAYER_JUMP = 50
PLAYER_MAX_SPEED = 10

# animation settings
PLAYER_ANIMATION_FPS = 4
PLAYER_IDLE_DELAY = 500
COIN_ANIMATION_FPS = 3
PORTAL_ANIMATION_FPS = 4

# chance of a wall being mossy
MOSS_CHANCE = 20

# percentage by which the custom menu background is darkened
MENU_DARKNESS = 35

# scoring settings
BASE_SCORE = 100000
TIME_OFFSET = 20
COIN_MULTIPLIER = 0.05

# milestone animation settings
TIMER_MILESTONE = 30
COIN_MILESTONE = 10
FLASH_INTERVAL = 175
FLASH_COUNT = 3
TIMER_FLASH_COLOR = ORANGE

# level completion transition settings (in milliseconds)
COMPLETION_DELAY = 1500
IRIS_DURATION = 1600
IRIS_HOLD = 700
IRIS_FADE = 500

# completion screen animation settings (in milliseconds)
RESULTS_INTRO_DELAY = 500
RESULTS_ANIMATION_INTERVAL = 800
SKIP_INTERVAL = 500
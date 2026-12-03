# thie file was created by Varnav Ekanth
# code inspired by game dev Chris Bradfield who was inspired by Notch

# import the pygame module as pg so that we can use it within our code
import pygame as pg
# import path from os so we can use it in our code here
from os import path
# import everything from sprites so we can use that in our code here
from sprites import *
# import everything from settings so we can use that in our code here
from settings import *
# import everything from utils so we can use that in our code here
from utils import *

'''
Data types: boolean, JSON, strings, integers, floats, etc

Input (events): keyboard, mouse, right click, voice, 
power button, eye tracking, camera, gyroscoping, electrostatic, 
location, volume, microphone

Process: cursor position, position of the player, score, 
enemy position, velocity, aim in FPS

Output: graphics (things are drawn), sound (jump, power up, walking), 
hapitcs

GOALS: reach end of level in fastest time possible; collect coins along the way; avoid spikes

RULES: collecting coins adds a score multiplier; initial score based on time to complete levell;
        hitting a spike causes player movement to slow down

FEEDBACK: sound effects when jumping, collecting coins, landing on/smashing into walls;
        coins explode into particles when collected; player animates when moving left/right/jump;
        player flashes red when hitting spike

FREEDOM: can move left/right/jump; collect coins;
'''

# create the class Game
class Game:
    def __init__(self):
        # initializes the class with running and playing attributes
        pg.init()
        pg.mixer.init()
        self.screen = pg.display.set_mode((WIDTH, HEIGHT))
        print("game initialized...")
        pg.display.set_caption(TITLE)
        self.running = True
        self.playing = True
        self.clock = pg.time.Clock()
        self.high_score = 0
        self.score = 0
        # keep track of the score flashing animation
        self.score_flash_start = 0
        self.score_flashing = False
        # create a list of the levels in the game
        self.levels = ['level1.txt', 'level2.txt']
        # keep track of which level the player is on
        self.current_level = 0
        # keep track of whether the player has completed the game
        self.game_completed = False

    def load_data(self, map):
        # get the folder that the game is located in
        self.game_dir = path.dirname(__file__)
        self.game_save_file = path.join(self.game_dir, "highscore.txt")
        # create paths to the image and audio folders
        self.img_dir = path.join(self.game_dir, 'images')
        self.snd_dir = path.join(self.game_dir, 'audio')
        # load the sounds for collecting coins and jumping
        self.pickup_snd = pg.mixer.Sound(path.join(self.snd_dir, "coin.wav"))
        self.jump_sound = pg.mixer.Sound(path.join(self.snd_dir, "jump.wav"))
        self.collide_snd = pg.mixer.Sound(path.join(self.snd_dir, "impact.wav"))
        # reduce the volume of the wall impact sound
        self.collide_snd.set_volume(0.4)
        # load the map from the map file
        self.map = Map(path.join(self.game_dir, map))
        # create the high score file if it does not already exist
        try:
            with open(self.game_save_file, 'x', encoding="utf-8") as file:
                file.write("0")
            print("file created successfully!")
        except FileExistsError:
            print("file already exists")
        # read the saved high score from the file
        with open(self.game_save_file, 'r') as file:
            try:
                self.high_score = int(file.read())
            except:
                # print a mesasge if the high score cannot be read
                print("high score not read...")

    def new(self):
        # load the map for the player's current level
        self.load_data(self.levels[self.current_level])
        # create the different sprite groups used in the game
        self.all_sprites = pg.sprite.Group()
        self.all_walls = pg.sprite.Group()
        self.all_coins = pg.sprite.Group()
        self.all_mobs = pg.sprite.Group()
        self.all_particles = pg.sprite.Group()
        self.all_portals = pg.sprite.Group()
        # go through each tile in the map and create the correct sprite
        for row, tiles in enumerate(self.map.data):
            for col, tile, in enumerate(tiles):
                if tile == 'H':
                    HUDTile(self, col, row)
                if tile == '1':
                    Wall(self, col, row)
                if tile == 'M':
                    Mob(self, col, row)
                if tile == 'C':
                    Coin(self, col, row)
                if tile == 'E':
                    Portal(self, col, row)
        # go through the map again and create the player
        for row, tiles in enumerate(self.map.data):
            for col, tile, in enumerate(tiles):
                if tile == 'P':
                    self.player = Player(self, col, row)

    def next_level(self):
        # check if there is another level to load
        if self.current_level < len(self.levels) - 1:
            # move to the next level and load its map
            self.current_level += 1
            self.new()
        else:
            # mark the game as completed if there are no more levels
            self.game_completed = True
    
    def run(self):
        # uses events that happen to influence how it's drawn
        self.playing = True
        while self.playing:
            # calculate the amount of time that passed since the last frame
            self.dt = self.clock.tick(FPS) / 1000
            # check events, update the game, and draw the new frame
            self.events()
            self.update()
            self.draw()

    def events(self):
        # looks through all events, if the event is quit then it stops running
        for event in pg.event.get():
            if event.type == pg.QUIT:
                # save the player's score if it is higher than the previous high score
                if self.score > self.high_score:
                    with open(self.game_save_file, 'w') as f:
                        f.write(str(self.score))
                # stop playing and close the game
                if self.playing:
                    self.playing = False
                self.running = False

    def draw_text(self, text, size, color, x, y):
        # find the arial font and create it at the given site
        font_name = pg.font.match_font('impact')
        font = pg.font.Font(font_name, size)
        # turn the text into a surface that pygame can draw
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        # position the text and draw it onto the screen
        text_rect.midtop = (x,y)
        self.screen.blit(text_surface, text_rect)

    def update(self):
        # stop updating sprites once the game has been completed
        if not self.game_completed:
            # update every sprite in the all sprites group
            self.all_sprites.update()
            # check if the player has collided with a portal
            hits = pg.sprite.spritecollide(
                self.player, self.all_portals, False, collide_hit_rect
            )
            # load the next level if the player touches a portal
            if hits:
                self.next_level()

    def draw(self):
        # draws the background and the sprites
        # this order matters: the first things are on the bottom because they are the 'first' to be drawn
        # the last lines in this method are drawn on top
        self.screen.fill(BGCOLOR)
        self.all_sprites.draw(self.screen)
        # draw the level number and high score
        self.draw_text(f"LEVEL: {self.current_level + 1}", 24, WHITE, WIDTH/6, 32)
        self.draw_text(f"HIGH SCORE: {self.high_score:06d}", 24, WHITE, WIDTH/2, 32)
        # use white as the default score color
        score_color = WHITE
        # flash the score gold twice when a multiple of 1000 is reached
        if self.score_flashing:
            elapsed = pg.time.get_ticks() - self.score_flash_start
            if elapsed < 175:
                score_color = GOLD
            elif elapsed < 350:
                score_color = WHITE
            elif elapsed < 525:
                score_color = GOLD
            else:
                self.score_flashing = False
        # draw the score using the current color
        self.draw_text(f"SCORE: {self.score:06d}", 24, score_color, WIDTH*5/6, 32)
        # display a message when all levels have been completed
        if self.game_completed:
            self.draw_text("Game Completed!", 48, WHITE, WIDTH/2, HEIGHT/ 2)
        pg.display.flip()

# create the game when this file is run directly
if __name__ == "__main__":
    g = Game()

while g.running:
    # keep starting and running the game while the game is running
    g.new()
    g.run()
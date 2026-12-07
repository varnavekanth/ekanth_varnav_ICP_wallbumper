# this file was created by Varnav Ekanth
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
# import randint to randomize the menu animations
from random import randint

'''
Data types: boolean, JSON, strings, integers, floats, etc

Input (events): keyboard, mouse, right click, voice, power button, eye tracking, camera, gyroscoping,
electrostatic, location, volume, microphone

Process: cursor position, position of the player, score, enemy position, velocity, aim in FPS

Output: graphics (things are drawn), sound (jump, power up, walking), haptics

GOALS: reach end of level in fastest time possible; collect coins along the way; avoid spikes

RULES: collecting coins adds a score multiplier; initial score based on time to complete level;
        hitting a spike causes player movement to slow down

FEEDBACK: sound effects when jumping, collecting coins, landing on/smashing into walls;
        coins explode into particles when collected; player animates when moving left/right/jump;
        player flashes red when hitting spike

FREEDOM: can move left/right/jump; collect coins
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
        # keep track of animation time during active gameplay
        self.animation_dt = 0
        self.active_time = 0
        self.high_score = 0
        self.score = 0
        # keep track of how many players are playing
        self.player_count = 1
        # keep track of player 2's score
        self.score2 = 0
        self.level_start_score2 = 0
        # remember which screen opened the player selection popup
        self.mode_origin = "start"
        # keep track of the score flashing animation
        self.score_flash_start = 0
        self.score_flashing = False
        # keep track of whether the high score should also flash
        self.high_score_flashing = False
        # keep track of player 2's score flashing animation
        self.score2_flash_start = 0
        self.score2_flashing = False
        # keep track of the high score's independent flashing animation
        self.high_score_flash_start = 0
        # create a list of the levels in the game
        self.levels = ['level1.txt', 'level2.txt', 'level3.txt']
        # keep track of which level the player is on
        self.current_level = 0
        # keep track of whether the player has completed the game
        self.game_completed = False
        # keep track of which screen is currently being displayed
        self.game_state = "start"
        # remember which screen opened the menu confirmation popup
        self.previous_state = "start"
        # creates rectangles for the menu buttons
        self.play_button = pg.Rect(WIDTH/2 - 150, 440, 300, 80)
        self.levels_button = pg.Rect(WIDTH/2 - 150, 550, 300, 80)
        self.back_button = pg.Rect(WIDTH/2 - 150, 660, 300, 80)
        self.continue_button = pg.Rect(WIDTH/2 - 150, 440, 300, 80)
        # create the menu button for the level completion screen
        self.complete_menu_button = pg.Rect(WIDTH/2 - 150, 550, 300, 80)
        # keep track of which level the player selected
        self.selected_level = 0
        # create the buttons for the level selector
        self.level_buttons = []
        for row in range(5):
            for col in range(4):
                self.level_buttons.append(pg.Rect(90 + col*160, 240 + row*100, 140, 80))
        # create the back button for the level selector
        self.levels_back_button = pg.Rect(WIDTH/2 - 150, 820, 300, 80)
        # create the rectangle for confirmation popups
        self.confirm_panel = pg.Rect(80, 332, 640, 360)
        # create the buttons used in the confirmation popups
        self.yes_button = pg.Rect(180, 580, 200, 70)
        self.no_button = pg.Rect(420, 580, 200, 70)
        self.ok_button = pg.Rect(300, 580, 200, 70)
        # create the buttons for selecting the number of players
        self.one_player_button = pg.Rect(136, 492, 248, 80)
        self.two_player_button = pg.Rect(416, 492, 248, 80)
        # create the pause button on the HUD
        self.pause_button = pg.Rect(16, 24, 48, 48)
        # create the pause menu's background
        self.pause_panel = pg.Rect(100, 220, 600, 640)
        # create the buttons used in the pause menu
        self.resume_button = pg.Rect(200, 340, 400, 80)
        self.restart_level_button = pg.Rect(200, 440, 400, 80)
        self.restart_game_button = pg.Rect(200, 540, 400, 80)
        self.menu_button = pg.Rect(200, 640, 400, 80)
        self.cancel_button = pg.Rect(200, 740, 400, 80)
        # create the sound button on the HUD
        self.sound_button = pg.Rect(WIDTH - 64, 24, 48, 48)
        # keep track of whether sound is enabled
        self.sound_on = True
        # create paths to the game and images folders
        self.game_dir = path.dirname(__file__)
        self.img_dir = path.join(self.game_dir, 'images')
        # load the four sprite sheets used in the game
        self.player_sheet = Spritesheet(path.join(self.img_dir, "player_sprite_sheet.png"))
        self.animation_sheet = Spritesheet(path.join(self.img_dir, "animation_sprite_sheet.png"))
        self.button_sheet = Spritesheet(path.join(self.img_dir, "HUD_buttons_sprite_sheet.png"))
        self.wall_sheet = Spritesheet(path.join(self.img_dir, "walls_sprite_sheet.png"))
        # use the HUD texture as the temporary menu background
        self.menu_tile = self.wall_sheet.get_image(0, 0, TILESIZE, TILESIZE)
        # load the images used for the pause and sound buttons
        self.pause_image = self.button_sheet.get_image(0, 0, TILESIZE, TILESIZE)
        self.resume_image = self.button_sheet.get_image(32, 0, TILESIZE, TILESIZE)
        self.sound_on_image = self.button_sheet.get_image(64, 0, TILESIZE, TILESIZE)
        self.sound_off_image = self.button_sheet.get_image(96, 0, TILESIZE, TILESIZE)
        # scale the images to match the size of the HUD buttons
        self.pause_image = pg.transform.scale(self.pause_image, (48, 48))
        self.resume_image = pg.transform.scale(self.resume_image, (48, 48))
        self.sound_on_image = pg.transform.scale(self.sound_on_image, (48, 48))
        self.sound_off_image = pg.transform.scale(self.sound_off_image, (48, 48))
        # keep track of the menu's independent animation time
        self.menu_animation_time = 0
        # generate the menu background when the game launches
        self.load_menu_background()
        # load the saved high score before gameplay begins
        self.game_save_file = path.join(self.game_dir, "highscore.txt")
        try:
            with open(self.game_save_file, 'r') as file:
                self.high_score = int(file.read())
        except (FileNotFoundError, ValueError):
            self.high_score = 0
        # keep track of the score at the beginning of each level
        self.level_start_score = 0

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
        # apply the player's current sound settings
        self.apply_sound_settings()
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
                # print a message if the high score cannot be read
                print("high score not read...")

    def apply_sound_settings(self):
        # use the original sound volumes if sound is enabled
        if self.sound_on:
            self.pickup_snd.set_volume(1.0)
            self.jump_sound.set_volume(0.7)
            self.collide_snd.set_volume(0.2)
            pg.mixer.music.set_volume(1.0)
        # mute all sounds if sound is disabled
        else:
            pg.mixer.stop()
            self.pickup_snd.set_volume(0)
            self.jump_sound.set_volume(0)
            self.collide_snd.set_volume(0)
            pg.mixer.music.set_volume(0)

    def toggle_sound(self):
        # switch the sound setting to its opposite value
        self.sound_on = not self.sound_on
        # apply the new sound setting
        self.apply_sound_settings()

    def level_exists(self, level):
        # check if the level is in the list of levels
        if 0 <= level < len(self.levels):
            # check if the level's map file actually exists
            return path.isfile(path.join(self.game_dir, self.levels[level]))
        return False

    def open_player_selection(self, level):
        # remember which level the player wants to start at
        self.selected_level = level
        # remember which screen opened the popup
        self.mode_origin = self.game_state
        # display the player selection popup
        self.game_state = "select_players"

    def reset_score_flashes(self):
        # reset player 1's score animation
        self.score_flashing = False
        self.score_flash_start = 0
        # reset player 2's score animation
        self.score2_flashing = False
        self.score2_flash_start = 0
        # reset the high score animation
        self.high_score_flashing = False
        self.high_score_flash_start = 0

    def start_game(self, level=0, player_count=1):
        # reset both players' scores
        self.score = 0
        self.score2 = 0
        # set the number of players and starting level
        self.player_count = player_count
        self.current_level = level
        self.game_completed = False
        # reset all score flashing animations
        self.reset_score_flashes()
        # load the selected level and begin gameplay
        self.new()
        self.game_state = "playing"

    def restart_level(self):
        # save any new high score before resetting the scores
        self.save_high_score()
        # remove the points both players earned during the current level
        self.score = self.level_start_score
        self.score2 = self.level_start_score2
        # reset the score flashing animations
        self.reset_score_flashes()
        # stop any sound effects currently playing
        pg.mixer.stop()
        # reload the current level
        self.new()
        self.game_state = "playing"

    def restart_game(self):
        # save the current score if it is a new high score
        self.save_high_score()
        # stop any sound effects currently playing
        pg.mixer.stop()
        # reset the entire game and start at level 1
        self.start_game(0, self.player_count)

    def open_menu_confirmation(self):
        # remember the screen the player was previously on
        self.previous_state = self.game_state
        # display the return to menu confirmation popup
        self.game_state = "confirm_menu"

    def return_to_menu(self):
        # save any new high score before resetting the game
        self.save_high_score()
        # stop any sound effects currently playing
        pg.mixer.stop()
        # reset both players' progress
        self.score = 0
        self.score2 = 0
        self.level_start_score = 0
        self.level_start_score2 = 0
        # reset the game's status
        self.current_level = 0
        self.player_count = 1
        self.game_completed = False
        # reset the score flashing animations
        self.reset_score_flashes()
        # return to the game's start screen
        self.game_state = "start"
    
    def new(self):
        # load the map for the player's current level
        self.load_data(self.levels[self.current_level])
        # save both player scores before starting the level
        self.level_start_score = self.score
        self.level_start_score2 = self.score2
        # create the different sprite groups used in the game
        self.all_sprites = pg.sprite.Group()
        self.all_walls = pg.sprite.Group()
        self.all_coins = pg.sprite.Group()
        self.all_particles = pg.sprite.Group()
        self.all_portals = pg.sprite.Group()
        # go through each tile in the map and create the correct sprite
        for row, tiles in enumerate(self.map.data):
            for col, tile, in enumerate(tiles):
                if tile == 'H':
                    HUDTile(self, col, row)
                if tile == '1':
                    Wall(self, col, row)
                if tile == 'C':
                    Coin(self, col, row)
                if tile == 'E':
                    Portal(self, col, row, True)
        # reset player 2 before loading the level
        self.player2 = None
        # go through the map again and create the players
        for row, tiles in enumerate(self.map.data):
            for col, tile, in enumerate(tiles):
                if tile == 'P':
                    # create a decorative portal at the player's spawn point
                    Portal(self, col, row, False)
                    # create player 1
                    self.player = Player(self, col, row, 1)
                    # create player 2 if two player mode is selected
                    if self.player_count == 2:
                        self.player2 = Player(self, col, row, 2)
        # prevent loading time from affecting the animations
        self.animation_dt = 0
        self.clock.tick()

    def next_level(self):
        # check if there is another level to load
        if self.current_level < len(self.levels) - 1:
            self.current_level += 1
            self.reset_score_flashes()
            # load the next level and resume gameplay
            self.new()
            self.game_state = "playing"
        else:
            # mark the game as completed
            self.game_completed = True
            self.save_high_score()
            self.game_state = "game_over"
    
    def run(self):
        # uses events that happen to influence how it's drawn
        self.playing = True
        while self.playing:
            # calculate the amount of time that passed since the last frame
            self.dt = self.clock.tick(FPS) / 1000
            # only advance gameplay animation time while playing
            if self.game_state == "playing":
                self.animation_dt = self.dt * 1000
            else:
                self.animation_dt = 0
            # check for keyboard and mouse events
            self.events()
            # stop updating the game if the player closed the window
            if not self.playing:
                break
            # check whether a non-gameplay menu is being displayed
            if self.game_state in (
                "start", "levels", "select_players",
                "confirm_level", "missing_level",
                "level_complete", "game_over"
            ):
                self.menu_animation_time += self.dt * 1000
            # continue menu animations behind a completion screen popup
            elif self.game_state == "confirm_menu":
                if self.previous_state == "level_complete" or self.previous_state == "game_over":
                    self.menu_animation_time += self.dt * 1000
            # update the game and draw the new frame
            self.update()
            self.draw()

    def close_popup(self):
        # return to the screen that opened the player selection popup
        if self.game_state == "select_players": self.game_state = self.mode_origin
        # return to the level selector
        elif self.game_state == "confirm_level" or self.game_state == "missing_level": self.game_state = "levels"
        # resume gameplay
        elif self.game_state == "paused": self.game_state = "playing"
        # return to the screen that opened the menu confirmation
        elif self.game_state == "confirm_menu": self.game_state = self.previous_state
    
    def events(self):
        # look through all events that occur in the game
        for event in pg.event.get():
            # save the high score and close the game
            if event.type == pg.QUIT:
                self.save_high_score()
                self.playing = False
                self.running = False
                return
            # check for the restart keyboard shortcuts
            if event.type == pg.KEYDOWN:
                # use escape to pause the game or close a popup
                if event.key == pg.K_ESCAPE:
                    if self.game_state == "playing":
                        self.game_state = "paused"
                    elif self.game_state == "levels":
                        self.game_state = "start"
                    else:
                        self.close_popup()
                    continue
                # only allow restarting during gameplay or while paused
                if self.game_state == "playing" or self.game_state == "paused":
                    # restart the current level when R or Enter is pressed
                    if event.key == pg.K_r or event.key == pg.K_RETURN:
                        self.restart_level()
                    # restart the entire game when G or slash is pressed
                    elif event.key == pg.K_g or event.key == pg.K_SLASH:
                        self.restart_game()
            # check if the left mouse button was clicked
            if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                # check which buttons were clicked on the start screen
                if self.game_state == "start":
                    if self.play_button.collidepoint(event.pos):
                        self.open_player_selection(0)
                    elif self.levels_button.collidepoint(event.pos):
                        self.game_state = "levels"
                # check how many players the user selected
                elif self.game_state == "select_players":
                    if self.one_player_button.collidepoint(event.pos):
                        self.start_game(self.selected_level, 1)
                    elif self.two_player_button.collidepoint(event.pos):
                        self.start_game(self.selected_level, 2)
                # return from the levels screen
                elif self.game_state == "levels":
                    if self.levels_back_button.collidepoint(event.pos):
                        self.game_state = "start"
                    else:
                        for i, button in enumerate(self.level_buttons):
                            if button.collidepoint(event.pos):
                                # remember which level was selected
                                self.selected_level = i
                                # display the appropriate popup
                                if self.level_exists(i):
                                    self.game_state = "confirm_level"
                                else:
                                    self.game_state = "missing_level"
                                break
                # check the buttons on the level confirmation popup
                elif self.game_state == "confirm_level":
                    if self.yes_button.collidepoint(event.pos):
                        self.open_player_selection(self.selected_level)
                    elif self.no_button.collidepoint(event.pos):
                        self.game_state = "levels"
                # allow the player to close the unavailable level popup
                elif self.game_state == "missing_level":
                    if self.ok_button.collidepoint(event.pos):
                        self.game_state = "levels"
                # check the HUD buttons during gameplay
                elif self.game_state == "playing":
                    if self.pause_button.collidepoint(event.pos):
                        self.game_state = "paused"
                    elif self.sound_button.collidepoint(event.pos):
                        self.toggle_sound()
                # check which pause menu button was clicked
                elif self.game_state == "paused":
                    # resume gameplay if the resume or cancel button was clicked
                    if self.resume_button.collidepoint(event.pos) or self.cancel_button.collidepoint(event.pos):
                        self.game_state = "playing"
                    elif self.restart_level_button.collidepoint(event.pos):
                        self.restart_level()
                    elif self.restart_game_button.collidepoint(event.pos):
                        self.restart_game()
                    elif self.menu_button.collidepoint(event.pos):
                        self.open_menu_confirmation()
                # check the return-to-menu confirmation buttons
                elif self.game_state == "confirm_menu":
                    if self.yes_button.collidepoint(event.pos):
                        self.return_to_menu()
                    elif self.no_button.collidepoint(event.pos):
                        self.game_state = self.previous_state
                # check the buttons on the level completion screen
                elif self.game_state == "level_complete":
                    if self.continue_button.collidepoint(event.pos):
                        self.next_level()
                    elif self.complete_menu_button.collidepoint(event.pos):
                        self.open_menu_confirmation()
                # return to the start screen after completing the game
                elif self.game_state == "game_over":
                    if self.back_button.collidepoint(event.pos):
                        self.open_menu_confirmation()

    def draw_text(self, text, size, color, x, y):
        # find the impact font and create it at the given size
        font_name = pg.font.match_font('impact')
        font = pg.font.Font(font_name, size)
        # turn the text into a surface that pygame can draw
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        # position the text and draw it onto the screen
        text_rect.midtop = (x,y)
        self.screen.blit(text_surface, text_rect)

    def load_menu_background(self):
        # create a surface for the stationary parts of the menu background
        self.menu_background = pg.Surface((WIDTH, HEIGHT)).convert()
        self.menu_background.fill(BGCOLOR)
        # create a list to store the animated parts of the background
        self.menu_animations = []
        self.menu_walls = []
        # create a transparent surface to darken the custom background
        self.menu_shade = pg.Surface((WIDTH, HEIGHT), pg.SRCALPHA)
        self.menu_shade.fill((0, 0, 0, 0))
        # create a path to the menu background map
        menu_file = path.join(self.game_dir, "menu_background.txt")
        # use the dark HUD texture if the custom background does not exist
        if not path.isfile(menu_file):
            for y in range(0, HEIGHT, TILESIZE):
                for x in range(0, WIDTH, TILESIZE):
                    self.menu_walls.append((self.menu_tile, (x, y)))
            return
        # load the custom background map
        menu_map = Map(menu_file)
        # load the four coin animation frames
        coin_frames = [
            self.animation_sheet.get_image(i * TILESIZE, 0, TILESIZE, TILESIZE)
            for i in range(4)
        ]
        # load the four portal animation frames
        portal_frames = [
            self.animation_sheet.get_image(i * TILESIZE, 0, TILESIZE, TILESIZE)
            for i in range(4, 8)
        ]
        # go through every tile in the menu background map
        for row, tiles in enumerate(menu_map.data):
            for col, tile in enumerate(tiles):
                # calculate the tile's position on the screen
                position = (col * TILESIZE, row * TILESIZE)
                # draw a default, mossy, or path wall
                if tile == '1':
                    image, hit_image = get_wall_images(self, menu_map.data, col, row)
                    self.menu_walls.append((image, position))
                # add a dark wall to the menu background
                elif tile == 'H':
                    self.menu_walls.append((self.menu_tile, position))
                # add an independently animated coin
                elif tile == 'C':
                    duration = 1000 / COIN_ANIMATION_FPS
                    offset = randint(0, int(duration * 4) - 1)
                    self.menu_animations.append((coin_frames, position, duration, offset))
                # add an independently animated portal
                elif tile == 'E' or tile == 'P':
                    duration = 1000 / PORTAL_ANIMATION_FPS
                    offset = randint(0, int(duration * 4) - 1)
                    self.menu_animations.append((portal_frames, position, duration, offset))
        # darken the custom background so the menu is easier to read
        self.menu_shade.fill((0, 0, 0, int(255 * MENU_DARKNESS / 100)))
    
    def draw_menu_background(self):
        # draw the stationary parts of the menu background
        self.screen.blit(self.menu_background, (0, 0))
        # draw the individual wall textures
        for image, position in self.menu_walls:
            self.screen.blit(image, position)
        # draw the animated parts of the menu background
        for frames, position, duration, offset in self.menu_animations:
            # calculate the current frame of the animation
            frame = int((self.menu_animation_time + offset) / duration)
            frame = frame % len(frames)
            # display the correct animation frame
            self.screen.blit(frames[frame], position)
        # darken the background before drawing the menu
        self.screen.blit(self.menu_shade, (0, 0))

    def draw_button(self, button, text, text_size=36, text_color=WHITE, hover=True):
        # check where the mouse is located
        mouse_pos = pg.mouse.get_pos()
        # change the button's color when the mouse is hovering over it
        if hover and button.collidepoint(mouse_pos):
            color = GRAY
        else:
            color = BGCOLOR
        # draw the button and its outline
        pg.draw.rect(self.screen, color, button)
        pg.draw.rect(self.screen, WHITE, button, 2)
        # create the button's text
        font_name = pg.font.match_font('impact')
        font = pg.font.Font(font_name, text_size)
        text_surface = font.render(text, True, text_color)
        text_rect = text_surface.get_rect()
        # center the text inside the button
        text_rect.center = button.center
        self.screen.blit(text_surface, text_rect)

    def draw_pause_button(self):
        # check if the game is currently paused
        if self.game_state == "paused" or self.game_state == "confirm_menu":
            color = MAROON
            image = self.resume_image
        else:
            image = self.pause_image
            # only allow hover effects during gameplay
            if self.game_state == "playing" and self.pause_button.collidepoint(pg.mouse.get_pos()):
                color = GRAY
            else:
                color = BGCOLOR
        # draw the button's background
        pg.draw.rect(self.screen, color, self.pause_button)
        # draw the correct pause or resume image
        self.screen.blit(image, self.pause_button.topleft)
        # draw the button's outline
        pg.draw.rect(self.screen, WHITE, self.pause_button, 2)

    def draw_sound_button(self):
        # choose the image and background based on the sound setting
        if not self.sound_on:
            image = self.sound_off_image
            color = MAROON
        else:
            image = self.sound_on_image
            # only allow hover effects during gameplay
            if self.game_state == "playing" and self.sound_button.collidepoint(pg.mouse.get_pos()):
                color = GRAY
            else:
                color = BGCOLOR
        # draw the button's background
        pg.draw.rect(self.screen, color, self.sound_button)
        # draw the correct sound icon
        self.screen.blit(image, self.sound_button.topleft)
        # draw the button's outline
        pg.draw.rect(self.screen, WHITE, self.sound_button, 2)

    def draw_popup(self, panel):
        # create a transparent surface to darken the screen
        shade = pg.Surface((WIDTH, HEIGHT), pg.SRCALPHA)
        shade.fill((0, 0, 0, 175))
        self.screen.blit(shade, (0,0))
        # draw the popup and its outline
        pg.draw.rect(self.screen, (35, 35, 35), panel)
        pg.draw.rect(self.screen, WHITE, panel, 3)

    def draw_start_screen(self):
        # draw the background
        self.draw_menu_background()
        # display the game's title
        self.draw_text(TITLE.upper(), 72, WHITE, WIDTH/2, 180)
        # only allow hover effects when no popup is open
        hover = self.game_state == "start"
        # draw the menu buttons
        self.draw_button(self.play_button, "PLAY", hover=hover)
        self.draw_button(self.levels_button, "LEVELS", hover=hover)
        # display the saved high score
        self.draw_text(f"HIGH SCORE: {self.high_score:06d}", 28, WHITE, WIDTH/2, 870)

    def draw_player_selection(self):
        # draw the appropriate screen behind the popup
        if self.mode_origin == "start":
            self.draw_start_screen()
        else:
            self.draw_levels_screen()
        # draw the popup
        self.draw_popup(self.confirm_panel)
        # display the player selection message
        self.draw_text("SELECT MODE", 48, WHITE, WIDTH/2, 385)
        # draw the player selection buttons
        self.draw_button(self.one_player_button, "1 PLAYER")
        self.draw_button(self.two_player_button, "2 PLAYER")

    def draw_levels_screen(self):
        # draw the background and title
        self.draw_menu_background()
        self.draw_text("LEVELS", 64, WHITE, WIDTH/2, 100)
        # only allow hover effects when no popup is open
        hover = self.game_state == "levels"
        # draw each of the 20 level buttons
        for i, button in enumerate(self.level_buttons):
            # use white text for levels that exist
            if self.level_exists(i):
                text_color = WHITE
            else:
                text_color = SILVER
            self.draw_button(button, str(i + 1), 36, text_color, hover)
        # allow the player to return to the start screen
        self.draw_button(self.levels_back_button, "BACK", hover=hover)

    def draw_level_confirmation(self):
        # draw the level selector behind the popup
        self.draw_levels_screen()
        self.draw_popup(self.confirm_panel)
        # display the selected level and confirmation message
        self.draw_text(f"LEVEL {self.selected_level + 1}", 48, WHITE, WIDTH/2, 365)
        self.draw_text("Do you want to start at this level?", 30, WHITE, WIDTH/2, 465)
        # draw the confirmation buttons
        self.draw_button(self.yes_button, "YES")
        self.draw_button(self.no_button, "NO")

    def draw_missing_level(self):
        # draw the level selector behind the popup
        self.draw_levels_screen()
        self.draw_popup(self.confirm_panel)
        # tell the player that the selected level does not exist
        self.draw_text("This level does not exist yet.", 32, WHITE, WIDTH/2, 410)
        self.draw_text("Please select another level.", 30, WHITE, WIDTH/2, 460)
        # allow the player to close the popup
        self.draw_button(self.ok_button, "OK")

    def draw_pause_screen(self):
        # display the current level behind the popup
        self.draw_game()
        self.draw_popup(self.pause_panel)
        # display the pause menu's title
        self.draw_text("GAME PAUSED", 56, WHITE, WIDTH/2, 255)
        # draw the pause menu's buttons
        self.draw_button(self.resume_button, "RESUME GAME")
        self.draw_button(self.restart_level_button, "RESTART LEVEL")
        self.draw_button(self.restart_game_button, "RESTART GAME")
        self.draw_button(self.menu_button, "MAIN MENU")
        self.draw_button(self.cancel_button, "CANCEL")

    def draw_menu_confirmation(self):
        # draw the screen that was open before the confirmation popup
        if self.previous_state == "paused":
            self.draw_game()
        elif self.previous_state == "level_complete":
            self.draw_level_complete_screen()
        elif self.previous_state == "game_over":
            self.draw_game_over_screen()
        # draw the confirmation popup
        self.draw_popup(self.confirm_panel)
        # warn the player that returning to the menu resets progress
        self.draw_text("Returning to the menu will reset", 32, WHITE, WIDTH/2, 390)
        self.draw_text("all progress from this run", 32, WHITE, WIDTH/2, 435)
        self.draw_text("Do you wish to continue?", 30, WHITE, WIDTH/2, 490)
        # draw the confirmation buttons
        self.draw_button(self.yes_button, "YES")
        self.draw_button(self.no_button, "NO")

    def draw_level_complete_screen(self):
        # draw the menu background
        self.draw_menu_background()
        # display which level was completed
        self.draw_text(f"LEVEL {self.current_level + 1} COMPLETE!", 48, WHITE, WIDTH/2, 160)
        # calculate the score earned by player 1 during the level
        level_score = self.score - self.level_start_score
        # display the regular single player completion screen
        if self.player_count == 1:
            self.draw_text(f"LEVEL SCORE: +{level_score:06d}", 36, GOLD, WIDTH/2, 280)
            self.draw_text(f"TOTAL SCORE: {self.score:06d}", 30, WHITE, WIDTH/2, 350)
            # position the buttons for single player mode
            self.continue_button.y = 440
            self.complete_menu_button.y = 550
        # display both players' scores in two player mode
        else:
            # calculate the score earned by player 2 during the level
            level_score2 = self.score2 - self.level_start_score2
            # display player 2's scores on the left
            self.draw_text("PLAYER 2", 40, PLAYER2_COLOR, WIDTH/4, 255)
            self.draw_text("LEVEL SCORE", 26, WHITE, WIDTH/4, 335)
            self.draw_text(f"+{level_score2:06d}", 40, GOLD, WIDTH/4, 375)
            self.draw_text("TOTAL SCORE", 26, WHITE, WIDTH/4, 445)
            self.draw_text(f"{self.score2:06d}", 40, PLAYER2_COLOR, WIDTH/4, 480)
            # display player 1's scores on the right
            self.draw_text("PLAYER 1", 40, PLAYER1_COLOR, WIDTH*3/4, 255)
            self.draw_text("LEVEL SCORE", 26, WHITE, WIDTH*3/4, 335)
            self.draw_text(f"+{level_score:06d}",40, GOLD, WIDTH*3/4, 375)
            self.draw_text("TOTAL SCORE", 26, WHITE, WIDTH*3/4, 445)
            self.draw_text(f"{self.score:06d}", 40, PLAYER1_COLOR, WIDTH*3/4, 480)
            # move the buttons lower to make room for both scores
            self.continue_button.y = 604
            self.complete_menu_button.y = 714
        # only allow hover effects when no popup is open
        hover = self.game_state == "level_complete"
        # draw the continue and menu buttons
        self.draw_button(self.continue_button, "CONTINUE", hover=hover)
        self.draw_button(self.complete_menu_button, "MAIN MENU", hover=hover)

    def draw_game_over_screen(self):
        # draw the menu background
        self.draw_menu_background()
        # display the game completion message
        self.draw_text("GAME COMPLETE!", 64, WHITE, WIDTH/2, 160)
        # display the regular single player completion screen
        if self.player_count == 1:
            self.draw_text(f"FINAL SCORE: {self.score:06d}", 36, GOLD, WIDTH/2, 280)
            self.draw_text(f"HIGH SCORE: {self.get_high_score():06d}", 30, WHITE, WIDTH/2, 350)
            # position the return to home button
            self.back_button.y = 660
        # display the multiplayer completion screen
        else:
            # display player 2's final score on the left
            self.draw_text("PLAYER 2", 40, PLAYER2_COLOR, WIDTH/4, 275)
            self.draw_text(f"{self.score2:06d}", 48, PLAYER2_COLOR, WIDTH/4, 335)
            # display player 1's final score on the right
            self.draw_text("PLAYER 1", 40, PLAYER1_COLOR, WIDTH*3/4, 275)
            self.draw_text(f"{self.score:06d}", 48, PLAYER1_COLOR, WIDTH*3/4, 335)
            # determine which player won the game
            if self.score > self.score2:
                winner_text = "PLAYER 1 WINS!"
            elif self.score2 > self.score:
                winner_text = "PLAYER 2 WINS!"
            else:
                winner_text = "IT'S A TIE!"
            # display the winner
            self.draw_text(winner_text, 56, GOLD, WIDTH/2, 440)
            # display the high score
            self.draw_text(f"HIGH SCORE: {self.get_high_score():06d}", 30, WHITE, WIDTH/2, 550)
            # position the return to home button
            self.back_button.y = 660
        # allow the players to return to the main menu
        self.draw_button(self.back_button, "RETURN TO HOME", 30, hover=self.game_state == "game_over")

    def get_high_score(self):
        # find the highest individual score in the current game
        if self.player_count == 2:
            return max(self.high_score, self.score, self.score2)
        else:
            return max(self.high_score, self.score)
    
    def save_high_score(self):
        # find the highest individual score
        new_high_score = self.get_high_score()
        # save the score if it is higher than the previous high score
        if new_high_score > self.high_score:
            self.high_score = new_high_score
            with open(self.game_save_file, 'w') as file:
                file.write(str(self.high_score))

    def check_score_flashes(self, old_score, old_score2, old_high_score):
        # get the current time
        now = self.active_time
        # check if player 1 reached a multiple of 1000
        if self.score // 1000 > old_score // 1000:
            self.score_flash_start = now
            self.score_flashing = True
        # check if player 2 reached a multiple of 1000
        if self.player_count == 2:
            if self.score2 // 1000 > old_score2 // 1000:
                self.score2_flash_start = now
                self.score2_flashing = True
        # check if the displayed high score reached a multiple of 1000
        if self.get_high_score() // 1000 > old_high_score // 1000:
            self.high_score_flash_start = now
            self.high_score_flashing = True
    
    def update(self):
        # only update sprites while the player is playing
        if self.game_state == "playing":
            # advance the active gameplay clock
            self.active_time += self.animation_dt
            # save the scores before updating the sprites
            old_score = self.score
            old_score2 = self.score2
            old_high_score = self.get_high_score()
            # update all sprites, including both players
            self.all_sprites.update()
            # check if any of the scores reached a multiple of 1000
            self.check_score_flashes(old_score, old_score2, old_high_score)
            # check whether all active players have finished the level
            level_finished = self.player.finished
            if self.player_count == 2:
                level_finished = self.player.finished and self.player2.finished
            # complete the level once all players have reached the portal
            if level_finished:
                # save any new high score
                self.save_high_score()
                # check if the players have completed the final level
                if self.current_level == len(self.levels) - 1:
                    self.game_completed = True
                    self.game_state = "game_over"
                else:
                    self.game_state = "level_complete"

    def get_flash_color(self, flashing, flash_start, normal_color):
        # use the normal color if the score isn't flashing
        if not flashing:
            return normal_color
        # determine how long the score has been flashing
        elapsed = self.active_time - flash_start
        # flash gold twice before returning to the normal color
        if elapsed < 175:
            return GOLD
        elif elapsed < 350:
            return normal_color
        elif elapsed < 525:
            return GOLD
        else:
            return normal_color

    def update_score_flashes(self):
        # get the current time
        now = self.active_time
        # stop player 1's flashing animation
        if now - self.score_flash_start >= 525:
            self.score_flashing = False
        # stop player 2's flashing animation
        if now - self.score2_flash_start >= 525:
            self.score2_flashing = False
        # stop the high score's flashing animation
        if now - self.high_score_flash_start >= 525:
            self.high_score_flashing = False
    
    def draw_hud(self):
        # check if any of the score animations have finished
        self.update_score_flashes()
        # draw the pause and sound buttons
        self.draw_pause_button()
        self.draw_sound_button()
        # determine the flashing color of the high score
        high_score_color = self.get_flash_color(self.high_score_flashing, self.high_score_flash_start, WHITE)
        # draw the regular HUD in single player mode
        if self.player_count == 1:
            # determine the flashing color of the score
            score_color = self.get_flash_color(self.score_flashing, self.score_flash_start, WHITE)
            # display the level, high score, and current score
            self.draw_text(f"LEVEL: {self.current_level + 1}", 24, WHITE, 165, 32)
            self.draw_text(f"HIGH SCORE: {self.get_high_score():06d}", 24, high_score_color, WIDTH/2, 32)
            self.draw_text(f"SCORE: {self.score:06d}", 24, score_color, 635, 32)
        # draw the multiplayer HUD in two player mode
        else:
            # determine the flashing color of player 1's score
            score_color = self.get_flash_color(self.score_flashing, self.score_flash_start, PLAYER1_COLOR)
            # determine the flashing color of player 2's score
            score2_color = self.get_flash_color(self.score2_flashing, self.score2_flash_start, PLAYER2_COLOR)
            # display player 2's score on the left
            # indicate whether player 2 has finished the level
            if self.player2.finished:
                self.draw_text("P2 FINISHED!", 21, GOLD, 175, 15)
            else:
                self.draw_text("PLAYER 2 SCORE:", 21, PLAYER2_COLOR, 175, 15)
            self.draw_text(f"{self.score2:06d}", 28, score2_color, 175, 42)
            # display the level number and high score in the middle
            self.draw_text(f"LEVEL: {self.current_level + 1}", 24, WHITE, WIDTH/2, 12)
            self.draw_text(f"HIGH SCORE: {self.get_high_score():06d}", 22, high_score_color, WIDTH/2, 49)
            # display player 1's score on the right
            # indicate whether player 1 has finished the level
            if self.player.finished:
                self.draw_text("P1 FINISHED!", 21, GOLD, 625, 15)
            else:
                self.draw_text("PLAYER 1 SCORE:", 21, PLAYER1_COLOR, 625, 15)
            self.draw_text(f"{self.score:06d}", 28, score_color, 625, 42)

    def draw_game(self):
        # draw the background and all sprites
        self.screen.fill(BGCOLOR)
        self.all_sprites.draw(self.screen)
        # draw the HUD on top of the sprites
        self.draw_hud()

    def draw(self):
        # draw the correct screen based on the current game state
        if self.game_state == "start":
            self.draw_start_screen()
        elif self.game_state == "select_players":
            self.draw_player_selection()
        elif self.game_state == "levels":
            self.draw_levels_screen()
        elif self.game_state == "confirm_level":
            self.draw_level_confirmation()
        elif self.game_state == "missing_level":
            self.draw_missing_level()
        elif self.game_state == "playing":
            self.draw_game()
        elif self.game_state == "paused":
            self.draw_pause_screen()
        elif self.game_state == "confirm_menu":
            self.draw_menu_confirmation()
        elif self.game_state == "level_complete":
            self.draw_level_complete_screen()
        elif self.game_state == "game_over":
            self.draw_game_over_screen()
        # update the display
        pg.display.flip()

# create and run the game when this file is run directly
if __name__ == "__main__":
    g = Game()
    g.run()
    pg.quit()
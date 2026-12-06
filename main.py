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

RULES: collecting coins adds a score multiplier; initial score based on time to complete level;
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
        # keep track of whether the high score should also flash
        self.high_score_flashing = False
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
                self.level_buttons.append(
                    pg.Rect(90 + col*160, 240 + row*100, 140, 80)
                )
        # create the back button for the level selector
        self.levels_back_button = pg.Rect(WIDTH/2 - 150, 820, 300, 80)
        # create the rectangle for confirmation popups
        self.confirm_panel = pg.Rect(80, 332, 640, 360)
        # create the buttons used in the confirmation popups
        self.yes_button = pg.Rect(180, 580, 200, 70)
        self.no_button = pg.Rect(420, 580, 200, 70)
        self.ok_button = pg.Rect(300, 580, 200, 70)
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
        # load the sprite sheet for the menu background
        self.game_dir = path.dirname(__file__)
        self.img_dir = path.join(self.game_dir, 'images')
        self.spritesheet = Spritesheet(path.join(self.img_dir, "sprite_sheet.png"))
        # use the HUD texture as the temporary menu background
        self.menu_tile = self.spritesheet.get_image(320, 0, TILESIZE, TILESIZE)
        # load the images used for the pause and sound buttons
        self.pause_image = self.spritesheet.get_image(352, 0, TILESIZE, TILESIZE)
        self.resume_image = self.spritesheet.get_image(384, 0, TILESIZE, TILESIZE)
        self.sound_on_image = self.spritesheet.get_image(416, 0, TILESIZE, TILESIZE)
        self.sound_off_image = self.spritesheet.get_image(448, 0, TILESIZE, TILESIZE)
        # scale the images to match the size of the HUD buttons
        self.pause_image = pg.transform.scale(self.pause_image, (48, 48))
        self.resume_image = pg.transform.scale(self.resume_image, (48, 48))
        self.sound_on_image = pg.transform.scale(self.sound_on_image, (48, 48))
        self.sound_off_image = pg.transform.scale(self.sound_off_image, (48, 48))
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

    def start_game(self, level=0):
        # reset the player's score and level number
        self.score = 0
        self.current_level = level
        self.game_completed = False
        # reset the score flashing animation
        self.score_flashing = False
        self.high_score_flashing = False
        self.score_flash_start = 0
        # load the selected level and begin gameplay
        self.new()
        self.game_state = "playing"

    def restart_level(self):
        # save the current score if it is a new high score
        self.save_high_score()
        # remove the score gained during the current level
        self.score = self.level_start_score
        # reset the score flashing animation
        self.score_flashing = False
        self.high_score_flashing = False
        self.score_flash_start = 0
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
        self.start_game()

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
        # reset the player's progress
        self.score = 0
        self.level_start_score = 0
        self.current_level = 0
        self.game_completed = False
        # reset the score flashing animation
        self.score_flashing = False
        self.high_score_flashing = False
        self.score_flash_start = 0
        # return to the game's start screen
        self.game_state = "start"
    
    def new(self):
        # load the map for the player's current level
        self.load_data(self.levels[self.current_level])
        # save the player's score before starting the level
        self.level_start_score = self.score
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
                    Portal(self, col, row, True)
        # go through the map again and create the player
        for row, tiles in enumerate(self.map.data):
            for col, tile, in enumerate(tiles):
                if tile == 'P':
                    # create a decorative portal at the player's spawn point
                    Portal(self, col, row, False)
                    # create the player in front of the spawn portal
                    self.player = Player(self, col, row)

    def next_level(self):
        # check if there is another level to load
        if self.current_level < len(self.levels) - 1:
            self.current_level += 1
            self.score_flashing = False
            self.high_score_flashing = False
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
            # check events, update the game, and draw the new frame
            self.events()
            # stop updating the game if the player closed the window
            if not self.playing:
                break
            self.update()
            self.draw()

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
                        self.start_game()
                    elif self.levels_button.collidepoint(event.pos):
                        self.game_state = "levels"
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
                        self.start_game(self.selected_level)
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

    def draw_menu_background(self):
        # fill the background in case the texture has transparent pixels
        self.screen.fill(BGCOLOR)
        # repeat the same menu texture across the entire screen
        for y in range (0, HEIGHT, TILESIZE):
            for x in range(0, WIDTH, TILESIZE):
                self.screen.blit(self.menu_tile, (x, y))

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
        # draw the menu buttons
        self.draw_button(self.play_button, "PLAY")
        self.draw_button(self.levels_button, "LEVELS")
        # display the saved high score
        self.draw_text(f"HIGH SCORE: {self.high_score:06d}", 28, WHITE, WIDTH/2, 870)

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
        # calculate the score gained during the current level
        level_score = self.score - self.level_start_score
        # display the level score and the total score
        self.draw_text(f"LEVEL SCORE: +{level_score:06d}", 36, GOLD, WIDTH/2, 280)
        self.draw_text(f"TOTAL SCORE: {self.score:06d}", 30, WHITE, WIDTH/2, 350)
        # only allow hover effects when the confirmation popup is closed
        hover = self.game_state == "level_complete"
        # draw the continue and menu buttons
        self.draw_button(self.continue_button, "CONTINUE", hover=hover)
        self.draw_button(self.complete_menu_button, "MAIN MENU", hover=hover)

    def draw_game_over_screen(self):
        # draw the menu background
        self.draw_menu_background()
        # display the game completion message
        self.draw_text("GAME COMPLETE!", 64, WHITE, WIDTH/2, 160)
        # display the player's final score and high score
        self.draw_text(f"FINAL SCORE: {self.score:06d}", 36, GOLD, WIDTH/2, 280)
        self.draw_text(f"HIGH SCORE: {self.high_score:06d}", 30, WHITE, WIDTH/2, 350)
        # allow the player to return to the main menu
        self.draw_button(self.back_button, "RETURN TO HOME", 30, hover=self.game_state == "game_over")

    def save_high_score(self):
        # save the score if it is higher than the previous high score
        if self.score > self.high_score:
            self.high_score = self.score
            with open(self.game_save_file, 'w') as file:
                file.write(str(self.high_score))

    def update(self):
        # only update sprites while the player is playing
        if self.game_state == "playing":
            # save the scores before updating the sprites
            old_score = self.score
            old_high_score = max(self.high_score, self.score)
            self.all_sprites.update()
            # check if the current score reached a multiple of 1000
            if self.score // 1000 > old_score // 1000:
                # check if the displayed high score also reached a multiple of 1000
                new_high_score = max(self.high_score, self.score)
                self.high_score_flashing = new_high_score // 1000 > old_high_score // 1000
            # check if the player has collided with a portal
            hits = pg.sprite.spritecollide(self.player, self.all_portals, False, collide_hit_rect)
            if hits:
                # save any new high score when a level is completed
                self.save_high_score()
                # check if the player has completed the final level
                if self.current_level == len(self.levels) - 1:
                    self.game_completed = True
                    self.game_state = "game_over"
                else:
                    #display the level completion screen
                    self.game_state = "level_complete"

    def draw_game(self):
        # draws the background and the sprites
        # this order matters: the first things are on the bottom because they are the 'first' to be drawn
        # the last lines in this method are drawn on top
        self.screen.fill(BGCOLOR)
        self.all_sprites.draw(self.screen)
        # draw the pause button on the HUD
        self.draw_pause_button()
        self.draw_sound_button()
        # draw the level number
        self.draw_text(f"LEVEL: {self.current_level + 1}", 24, WHITE, 165, 32)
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
                self.high_score_flashing = False
        # use white as the default high score color
        high_score_color = WHITE
        # flash the high score if it also reached a multiple of 1000
        if self.high_score_flashing:
            high_score_color = score_color
        # draw the high score
        self.draw_text(f"HIGH SCORE: {max(self.high_score, self.score):06d}", 24, high_score_color, WIDTH/2, 32)
        # draw the score using the current color
        self.draw_text(f"SCORE: {self.score:06d}", 24, score_color, 635, 32)

    def draw(self):
        # draw the correct screen based on the current game state
        if self.game_state == "start":
            self.draw_start_screen()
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
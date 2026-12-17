#This code was created by Aidan Powell
#Code is inspired by game dev Chris Bradfield who was inspired by notch

#Sources: CS2GO, Chatgpt
''''''
#GOALS: Reach checkpoints

#RULES: gravity, acceleration, dying

#FEEDBACK: player resets to nearest checkpoint after dying, keys make it go up down right left, 

#FREEDOM: hop onto other platforms, make it to the end

#sprite (self.game.) --> main: events

''''''

import pygame as pg       #changes the name pygame to pg
from os import path       #import the pygame into the code
from settings import *    #have the other blocks of code be imported here so we can use them
from sprite import*       #imports code from sprite and utils into main
from utils import * 
import sys

class Game: #defining the class game
    def __init__(self): #runs first and are the processors of the class game 
          pg.init() 
          pg.mixer.init()
          self.screen = pg.display.set_mode((WIDTH , HEIGHT))
          print("game initialize...")
          pg.display.set_caption(TITLE)
          self.running = True
          self.playing = True
          self.clock = pg.time.Clock()
          self.score = 0
          self.highscore = 0
          self.deaths = 0
          self.pp = 0
          self.level = 0
          self.levels = ["level1.txt", "level2.txt", "level3.txt", "level4.txt","level5.txt"]
          self.level_text = [
            "Level 1: Use arrow keys or WASD to move",
            "Level 2: Avoid the Lava & Mobs",
            "Level 3: LEAP OF FAITH",
            "Level 4: Raining Mobs",
            "Level 5: Reach the last checkpoint"
            ]
          self.won = False

    def load_data(self): #makes images, sounds, text, file handling available
        self.game_dir = path.dirname(__file__)
        self.game_save_file = path.join(self.game_dir, "highscore.txt")
        self.img_dir = path.join(self.game_dir, 'images')
#soud 
        self.snd_dir = path.join(self.game_dir, 'audio')
        self.pickup_snd = pg.mixer.Sound(path.join(self.snd_dir, "pickup.wav"))
        self.jump_sound = pg.mixer.Sound(path.join(self.snd_dir, 'Jump33.wav'))


        self.map = Map(path.join(self.game_dir, self.levels[self.level]))
        
        try: 
            with open(self.game_save_file, "x", encoding="utf-8") as file:
                file.write("Hello, World!")
            print("File created successfully.")

        except FileExistsError:
            print("File already exists")
        
        with open(self.game_save_file, 'r') as file:
            try:
                self.highscore = int(file.read())
                print('high score set')
            except:
                self.highscore = 0
                print("high score not read")

    def new(self): # instantiating sprite groups (adding and positioning the sprites)
        self.load_data() #also sets up tilemap and sound track
        print(self.map.data)
        self.all_sprites = pg.sprite.Group()
        self.all_player = pg.sprite.Group()
        self.all_walls = pg.sprite.Group()
        self.all_mobs = pg.sprite.Group()
        self.all_coins = pg.sprite.Group()
        self.all_particles = pg.sprite.Group()
        self.all_lava = pg.sprite.Group()
        self.all_checkpoints = pg.sprite.Group()
        self.all_space = pg.sprite.Group()
    

        for row, tiles in enumerate(self.map.data):
            for col, tile, in enumerate(tiles):
                if tile == '1':
                    Wall(self, col, row)
                if tile == 'M':
                    Mob(self, col, row)
                if tile == 'C':
                    Coin(self,col,row)
                if tile == 'L':
                    Lava(self,col,row)
                if tile == 'F':
                    Checkpoint(self,col,row)
                if tile == 'S':
                    Space(self,col, row)
        for row, tiles in enumerate(self.map.data):
            for col, tile, in enumerate(tiles):
                if tile == 'P':
                    self.player = player(self,col, row)

    def next_level(self): #Method used to move from one map to the next
        self.level += 1
        if self.level >= len(self.levels):
            self.level = 0
            self.won = True
            self.playing = False          
        self.new()  

    def run(self): #CORE of the game loop 
        self.playing= True
        while self.playing:
            self.dt = self.clock.tick(FPS)/ 1000
            self.events()
            self.update()
            self.draw() 
    
    def events(self): #handles all the user input
        for event in pg.event.get():
            if event.type == pg.QUIT:
                #file handling through writing, reading, appending, etc.  
                if self.score > self.highscore:
                    with open(path.join(self.game_dir, self.game_save_file), 'w') as f:
                        f.write(str(self.score))
                self.deaths += 1
                if self.playing:
                    self.playing =False
                self.running = False   
            if event.type == pg.KEYDOWN:
                if event.key==pg.K_r:
                    g.playing = False
                    self.deaths +=1
            if self.pp%2 != 0:
                g.playing = False
                self.pp+= 1
                    
    def draw_text(self, text, size, color, x,y): #handles text to the game 
        font_name = pg.font.match_font('Sans')
        font = pg.font.Font(font_name, size)
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        text_rect.midtop = (x,y)
        self.screen.blit(text_surface, text_rect)

    def update(self): #updates the game from user input
        self.all_sprites.update()
        if pg.sprite.spritecollide(self.player, self.all_checkpoints, True):
            self.next_level()
       
    def draw(self): #writes in text in the game
        #The order matters: The bottom layers of the game are the ones that need to be drawn first
        #Last(text) should be on top of everything
        self.screen.fill(GRAY)
        self.all_sprites.draw(self.screen)
        self.draw_text(f"Deaths: {self.deaths}", 34, WHITE, WIDTH/2, HEIGHT/12)
        self.draw_text(self.level_text[self.level], 28, WHITE, WIDTH / 2, HEIGHT / 8)
        pg.display.flip()

    def show_start_screen(self): #start screen for the game
        self.screen.fill(BLACK)
        self.draw_text("Parkour Master", 48, WHITE, WIDTH/2, HEIGHT/2)
        self.draw_text("Press a key to start", 75, WHITE, WIDTH / 2, HEIGHT * 3 / 4)
        pg.display.flip()
        self.wait_for_key()

    def show_go_screen(self): #Death screen whenever the player dies
        self.screen.fill(BLACK)
        self.draw_text("GAME OVER", 100, RED, WIDTH / 2, HEIGHT / 2)
        self.draw_text("Press a key to start", 75, WHITE, WIDTH / 2, HEIGHT * 3 / 4)
        pg.display.flip()
        self.wait_for_key()

    def show_win_screen(self): #win screen when beating the game
        self.screen.fill(BLACK)
        self.draw_text("YOU WIN!", 100, WHITE, WIDTH / 2, HEIGHT / 2)
        self.draw_text(f"Deaths: {self.deaths}", 48, WHITE, WIDTH / 2, HEIGHT * 3 / 4)
        pg.display.flip()
        self.wait_for_key()

    def wait_for_key(self): #this block of code determines when to change from start/death screen to the actual gameplay
        pg.event.wait()
        waiting = True
        while waiting:
            self.clock.tick(FPS)
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    waiting = False
                    self.quit()
                if event.type == pg.KEYUP:
                    waiting = False

    def quit(self): #When closing the game
        pg.quit()
        

if __name__=="__main__":
    g= Game() #instantiated the Game Class (Called for the game class)

g.show_start_screen()

while True: #calls the g.show_start_screen, new(), run(), g.won, g.show_go_screen
    g.new() 
    g.run()   
    if g.won:
        g.show_win_screen()
        g.won = False
    else:
        g.show_go_screen()
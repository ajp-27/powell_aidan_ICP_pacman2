import pygame as pg
from pygame.sprite import Sprite
from settings import *
from utils import *

from random import randint

from os import path 

vec = pg.math.Vector2

def collide_hit_rect(one, two): #def what will happen if the player comes into contact with an object
    return one.hit_rect.colliderect(two.rect)

def collide_with_walls(sprite, group, dir): #defines what happens when player comes into contact with the walls
    #check for x collision
    if dir =='x':
        #checks if we collided with hit rects
        hits = pg.sprite.spritecollide(sprite,group, False, collide_hit_rect)
        if hits: 
            #this line checks to see if we're to the the left of the wall
            if hits[0].rect.centerx > sprite.hit_rect.centerx:
                #reposition the sprite/player to the left side of the wall
                sprite.pos.x = hits[0].rect.left - sprite.hit_rect.width/2
            if hits [0].rect.centerx < sprite.hit_rect.centerx:
                sprite.pos.x = hits[0].rect.right + sprite.hit_rect.width / 2
            sprite.vel.x = 0
            sprite.hit_rect.centerx = sprite.pos.x
            return True
        return False
    
    if dir == 'y':
        hits = pg.sprite.spritecollide(sprite, group, False, collide_hit_rect)
        if hits:
            #this line checks to see if we're to the top of the wall
            if sprite.vel.y > 0:
            #reposition the sprite/player to the top side of the wall
                sprite.pos.y = hits[0].rect.top - sprite.hit_rect.height / 2
            elif sprite.vel.y < 0:    # rising: bump head on the lowest tile touched
                sprite.pos.y = hits[0].rect.bottom + sprite.hit_rect.height / 2
            sprite.vel.y = 0
            sprite.hit_rect.centery = sprite.pos.y
            return True
        return False 
           
class player (Sprite): #creating the class player
    def __init__(self, game, x,y): #creating properties/attributes for the class
        self.groups = game.all_sprites, game.all_player
        Sprite.__init__(self, self.groups)
        self.game = game
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "sprite_sheet.png"))
        self.load_images()
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image = self.spritesheet.get_image(0,0,TILESIZE,TILESIZE) 
        self.image.set_colorkey(BLACK)
        #self.image.fill(WHITE)
        self.rect = self.image.get_rect()
        self.hit_rect = PLAYER_HIT_RECT
        self.vel = vec(0,0)
        self.pos = vec(x*TILESIZE,y*TILESIZE)
        self.acc = vec(0,0)
        self.last_update = 0 
        self.current_frame = 0
        self.dir = "none"
        self.coins = 0
        self.cofric = -0.1
        self.jumping = False
        self.key_held = False
        print("player initialized")
        print(self.pos)

    def get_keys(self):
        #reset d to zero
        # listen for events specific to keys
        #change velocity based on which key is pressed
       
        #self.vel = vec(0,0)
        self.dir ="none"
        keys = pg.key.get_pressed()
        if keys[pg.K_LEFT] or keys[pg.K_a]:
            #self.vel.x = -PLAYER_SPEED
            self.acc.x = -PLAYER_ACC
        if keys[pg.K_RIGHT] or keys[pg.K_d]:
            #self.vel.x = PLAYER_SPEED
            self.acc.x = PLAYER_ACC
        # if keys[pg.K_DOWN] or keys[pg.K_s]:
        #     #self.vel.y = PLAYER_SPEED
        #     self.acc.y = PLAYER_ACC
        if keys[pg.K_UP] or keys[pg.K_w] or keys[pg.K_SPACE]:
            if not self.key_held:
                self.jump()
            self.key_held = True
        else: 
            self.key_held = False

    def animate(self): #animates the sprite player
            # use the time element to get now
            now = pg.time.get_ticks()
            if self.dir == "none":
                if now - self.last_update > 350:
                    self.last_update = now
                    self.current_frame = (self.current_frame + 1) % len(self.idle_frames)
                    bottom = self.rect.bottom
                    self.image = self.idle_frames[self.current_frame]
                    self.image.set_colorkey(BLACK)
                    self.rect = self.image.get_rect()
                    self.rect.bottom = bottom
            elif self.dir == "right":
                pass

    def load_images(self): #moves from one image of player to another image of the player continuously
            self.idle_frames = [self.spritesheet.get_image(0,0,TILESIZE, TILESIZE),
                                self.spritesheet.get_image(TILESIZE,0,TILESIZE, TILESIZE)
                                ]
            self.run_frames =  [self.spritesheet.get_image(0,0,TILESIZE, TILESIZE),
                                self.spritesheet.get_image(TILESIZE,0,TILESIZE, TILESIZE)
            ]
      
    def jump(self):
        # works only when player is on a surface
        self.rect.y += 2
        hits = pg.sprite.spritecollide(self, self.game.all_walls, False)
        self.rect.y -= 2
        if hits and not self.jumping:
            self.game.jump_sound.play()
            self.jumping = True
            self.vel.y = -PLAYER_JUMP
            
            
    
    def is_jumping(self): #stops jumping when already moving vertically
        if self.vel.y == 0:
            hits = pg.sprite.spritecollide(self, self.game.all_walls, False)
            if hits:
                self.jumping = False
                
                

    
    def update(self): #makes changes to the player when running the code
        self.animate()
        self.is_jumping()
        self.acc= vec(0,PLAYER_GRAV)
        self.get_keys()
        self.acc.x += self.vel.x * PLAYER_FRICTION
        self.acc.y += self.vel.y * PLAYER_FRICTION
        self.vel += self.acc

        if abs(self.vel.x) < 0.1:
            self.vel.x = 0
        if abs(self.vel.y) < 0.1:
            self.vel.y = 0
        # self.rect.center = self.pos
        self.pos += self.vel + 0.5 * self.acc
        # self.pos += self.vel * self.game.dt + 0.5 * self.acc
        # self.pos += self.vel * self.game.dt
        hits = pg.sprite.spritecollide(self, self.game.all_coins, True)
        if hits: #coins
            for i in range(25):
                p = Particle(self.game, hits[0].pos.x, hits[0].pos.y)
            self.coins += 1
            self.game.pickup_snd.play()
            self.game.score += 1

        if pg.sprite.spritecollide(self, self.game.all_checkpoints, True): #checkpoint
            self.game.next_level()   

        self.hit_rect.centerx = self.pos.x
        collide_with_walls(self,self.game.all_walls, 'x')
        self.hit_rect.centery = self.pos.y
        if collide_with_walls(self, self.game.all_walls, 'y'):
            self.jumping = False
        
        collide_with_walls(self,self.game.all_space, 'x')
        if collide_with_walls(self, self.game.all_space, 'y'):
            self.jumping = False
        self.rect.center = self.hit_rect.center
        if self.jumping:
            self.peak = min(getattr(self, "peak", 0), self.pos.y)   # track the highest point
            print("vel", self.vel, "pos.y", round(self.pos.y))


class Wall (Sprite): #defines class wall
    def __init__(self,game,x,y): #attributes to the wall
        self.groups = game.all_sprites, game.all_walls
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image.fill(BROWN)
        self.rect = self.image.get_rect()
        self.vx,self.vy = 0,0
        self.x = x*TILESIZE
        self.y = y*TILESIZE
        self.rect.x = self.x 
        self.rect.y = self.y

class Space (Sprite): #defines class wall
    def __init__(self,game,x,y): #attributes to the wall
        self.groups = game.all_sprites, game.all_space
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image.fill(CYAN)
        self.rect = self.image.get_rect()
        self.vx,self.vy = 0,0
        self.x = x*TILESIZE
        self.y = y*TILESIZE
        self.rect.x = self.x 
        self.rect.y = self.y
        

class Lava (Sprite): #defines class wall
    def __init__(self,game,x,y): #attributes to the wall
        self.groups = game.all_sprites, game.all_lava
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image.fill(ORANGE)
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "Lava.png"))
        self.load_images()
        self.image = self.spritesheet.get_image(0,0,TILESIZE,TILESIZE) 
        self.image.set_colorkey(BLACK)
        self.rect = self.image.get_rect()
        self.vx,self.vy = 0,0
        self.x = x*TILESIZE
        self.y = y*TILESIZE
        self.rect.x = self.x 
        self.rect.y = self.y
        self.dir = "none"

    def animate(self): #animates the sprite player
                # use the time element to get now
        now = pg.time.get_ticks()
        if self.dir == "none":
            if now - self.last_update > 350:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.idle_frames)
                bottom = self.rect.bottom
                self.image = self.idle_frames[self.current_frame]
                self.image.set_colorkey(BLACK)
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom
            elif self.dir == "right":
                    pass

    def load_images(self): #moves from one image of player to another image of the player continuously
        self.idle_frames = [self.spritesheet.get_image(0,0,TILESIZE, TILESIZE),
                            self.spritesheet.get_image(TILESIZE,0,TILESIZE, TILESIZE)
                                ]
        self.run_frames = [self.spritesheet.get_image(0,0,TILESIZE, TILESIZE),
                            self.spritesheet.get_image(TILESIZE,0,TILESIZE, TILESIZE)
                    ]

    def update(self):
        hits = pg.sprite.spritecollide(self, self.game.all_player, True)
        if hits:
            for i in range(25):
                p = Particle(self.game, hits[0].pos.x, hits[0].pos.y)
            self.game.pp += 1
            self.game.deaths +=1

class Checkpoint (Sprite): #defines class wall
    def __init__(self,game,x,y): #attributes to the wall
        self.groups = game.all_sprites, game.all_checkpoints
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image.fill(CYAN)
        self.rect = self.image.get_rect()
        self.vx,self.vy = 0,0
        self.x = x*TILESIZE
        self.y = y*TILESIZE
        self.rect.x = self.x 
        self.rect.y = self.y


class Particle (Sprite): #defines the class particles
    def __init__(self,game,x,y): #adds attributes to the particle
        self.groups = game.all_sprites, game.all_particles
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE/8, TILESIZE/8))
        self.image.fill(WHITE)
        self.rect = self.image.get_rect()
        self.vel=vec(randint(-180,180), randint(-180,180))
        self.pos = vec(x,y)
        self.speed = 5 #randint(1,3)
        self.countdown = Timer()
        self.countdown.event_time = floor(pg.time.get_ticks()/1000)
        print(self.pos.x)
        print(self.pos.y)
        print(str(len(self.game.all_particles)))

    def update(self): #makes changes to the wall when running the code

        self.pos += self.vel * self.speed * self.game.dt
        if self.countdown.get_delta() > 2:
            self.kill()
            print("im dead")

        self.rect.x = self.pos.x
        self.rect.y = self.pos.y

class Coin(Sprite): #defines coin collectable
    def __init__(self, game, x, y):#adds attributes to the coin
        self.groups = game.all_sprites, game.all_coins
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE, TILESIZE))
        pg.draw.circle(self.image, GOLD, (TILESIZE/2, TILESIZE/2), TILESIZE/2)
        # pg.draw.ellipse(self.image, GOLD, (TILESIZE/2, TILESIZE/2), TILESIZE/2)
        self.image.set_colorkey(BLACK)
        # self.image.fill(GOLD)
        self.rect = self.image.get_rect()
        self.vel = vec(0,0) 
        self.pos = vec(x,y) * TILESIZE
        self.rect.center = self.pos
        
class Mob (Sprite): #defines mob sprite
    def __init__(self,game,x,y): #adds attributes to the mob
        self.groups = game.all_sprites, game.all_mobs
        Sprite.__init__(self, self.groups)
        self.game = game
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "sprite_sheet.png"))
        self.load_images()
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image = self.spritesheet.get_image(0,0,TILESIZE,TILESIZE) 
        self.image.set_colorkey(BLACK)
        self.rect = self.image.get_rect()
        self.speed = 2
        self.vel = vec(0,0)
        self.pos = vec(x*TILESIZE, y*TILESIZE)
        self.acc = vec(0,0)
        self.x = x*TILESIZE
        self.y = y*TILESIZE
        self.rect.x = self.x
        self.rect.y = self.y
        self.last_update = 0 
        self.current_frame = 0
        self.hit_rect = MOB_HIT_RECT.copy()
        self.cofric = -0.1
        self.dir = "none"
        self.hit_wall = False

    def load_images(self):
        self.idle_frames = [self.spritesheet.get_image(64,0,TILESIZE, TILESIZE),
                            self.spritesheet.get_image(96,0,TILESIZE, TILESIZE)
                                ]
        self.run_frames = [self.spritesheet.get_image(0,0,TILESIZE, TILESIZE), 
                           self.spritesheet.get_image(TILESIZE,0,TILESIZE, TILESIZE)
                                ]    

    def animate(self): #animating mob
             # use the time element to get now
            now = pg.time.get_ticks()
            if self.dir == "none":
                if now - self.last_update > 350:
                    self.last_update = now
                    self.current_frame = (self.current_frame + 1) % len(self.idle_frames)
                    bottom = self.rect.bottom
                    self.image = self.idle_frames[self.current_frame]
                    self.image.set_colorkey(BLACK)
                    self.rect = self.image.get_rect()
                    self.rect.bottom = bottom
            elif self.dir == "right":
                pass

    #uses autpcomplete by creating a chase method using pos vectors and obj as a parameter
    

    def behavior(self): #sets up the path mobs have to follow
        self.vel.x = self.speed 
        if self.speed == 2:
            self.dir = "right"
        else:
            self.dir = "left"



    def update(self): #makes changes to the mob when running the code
        self.animate()
        self.acc = vec(0,PLAYER_GRAV)
        self.behavior()
        
        self.acc.x += self.vel.x * PLAYER_FRICTION
        self.acc.y += self.vel.y * PLAYER_FRICTION
        self.vel += self.acc
        # self.rect.center = self.pos
        self.pos += self.vel + 0.5 * self.acc

        hits = pg.sprite.spritecollide(self, self.game.all_player, True)
        if hits:
            for i in range(25):
                p = Particle(self.game, hits[0].pos.x, hits[0].pos.y)
            self.game.pp += 1
            self.game.deaths +=1


        self.hit_rect.centerx = self.pos.x
        if collide_with_walls(self,self.game.all_walls, 'x'):
            self.speed *=-1
        self.hit_rect.centery = self.pos.y
        collide_with_walls(self, self.game.all_walls, 'y')
        

        self.rect.center = self.hit_rect.center



class Big (Sprite): #defines mob sprite
    def __init__(self,game,x,y): #adds attributes to the mob
        self.groups = game.all_sprites, game.all_big
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((500, 500))
        self.image.fill(RED)
        self.rect = self.image.get_rect()
        self.speed = 2
        self.vel = vec(0,0)
        self.acc = vec(0,0)
        self.x = x*500
        self.y = y*500
        self.rect.x = self.x
        self.rect.y = self.y
        self.last_update = 0 
        self.current_frame = 0
        self.hit_rect = self.rect.copy()  
        self.cofric = -0.1
        self.dir = "none"
        self.hit_wall = False
        self.pos = vec(x * TILESIZE + 250, y * TILESIZE - 250 + TILESIZE)

    # def load_images(self):
    #     self.idle_frames = [self.spritesheet.get_image(64,0,TILESIZE, TILESIZE),
    #                         self.spritesheet.get_image(96,0,TILESIZE, TILESIZE)
    #                             ]
    #     self.run_frames = [self.spritesheet.get_image(0,0,TILESIZE, TILESIZE), 
    #                        self.spritesheet.get_image(TILESIZE,0,TILESIZE, TILESIZE)
    #                             ]    

    # def animate(self): #animating mob
    #          # use the time element to get now
    #         now = pg.time.get_ticks()
    #         if self.dir == "none":
    #             if now - self.last_update > 350:
    #                 self.last_update = now
    #                 self.current_frame = (self.current_frame + 1) % len(self.idle_frames)
    #                 bottom = self.rect.bottom
    #                 self.image = self.idle_frames[self.current_frame]
    #                 self.image.set_colorkey(BLACK)
    #                 self.rect = self.image.get_rect()
    #                 self.rect.bottom = bottom
    #         elif self.dir == "right":
    #             pass

    #uses autpcomplete by creating a chase method using pos vectors and obj as a parameter
    
    def behavior(self): #sets up the path mobs have to follow
        self.vel.x = self.speed 
        if self.speed == 2:
            self.dir = "left"
        else:
            self.dir = "Right"



    def update(self): #makes changes to the mob when running the code
        # self.animate()
        self.acc = vec(0,PLAYER_GRAV)
        self.behavior()
        
        self.acc.x += self.vel.x * PLAYER_FRICTION
        self.acc.y += self.vel.y * PLAYER_FRICTION
        self.vel += self.acc
        # self.rect.center = self.pos
        self.pos += self.vel + 0.5 * self.acc

        hits = pg.sprite.spritecollide(self, self.game.all_player, True)
        if hits:
            for i in range(25):
                p = Particle(self.game, hits[0].pos.x, hits[0].pos.y)
            self.game.pp += 1
            self.game.deaths +=1


        self.hit_rect.centerx = self.pos.x
        if collide_with_walls(self,self.game.all_walls, 'x'):
            self.speed *=-1
        self.hit_rect.centery = self.pos.y
        collide_with_walls(self, self.game.all_walls, 'y')
        

        self.rect.center = self.hit_rect.center

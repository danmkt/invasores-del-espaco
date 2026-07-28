import pygame
import os
import time
import random
import math

# Power-up images
SHIELD_POWERUP = pygame.image.load(os.path.join("assets", "shield_gold.png"))
SUPERSHOT_POWERUP = pygame.image.load(os.path.join("assets", "bolt_gold.png"))
RAPIDFIRE_POWERUP = pygame.image.load(os.path.join("assets", "flash_gold.png"))
SUPERSHOT_DURATION = 5 * 60 # 5 seconds

pygame.font.init()
pygame.mixer.init()

# Game window
WIDTH, HEIGHT = 750, 750
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Space Invaders")

# Load images
# Ships
RED_SPACE_SHIP = pygame.image.load(os.path.join("assets","pixel_ship_red_small.png"))
GREEN_SPACE_SHIP = pygame.image.load(os.path.join("assets","pixel_ship_green_small.png"))
BLUE_SPACE_SHIP = pygame.image.load(os.path.join("assets","pixel_ship_blue_small.png"))

# Player ship
YELLOW_SPACE_SHIP = pygame.image.load(os.path.join("assets","pixel_ship_yellow.png"))

# Lasers
RED_LASER = pygame.image.load(os.path.join("assets","pixel_laser_red.png"))
GREEN_LASER = pygame.image.load(os.path.join("assets","pixel_laser_green.png"))
BLUE_LASER = pygame.image.load(os.path.join("assets","pixel_laser_blue.png"))
YELLOW_LASER = pygame.image.load(os.path.join("assets","pixel_laser_yellow.png"))

# Background
BG = pygame.transform.scale(pygame.image.load(os.path.join("assets","background-black.png")), (WIDTH, HEIGHT))

# Sound effects
laser_sound = pygame.mixer.Sound(os.path.join("assets", "sounds", "laser.wav"))
explosion_sound = pygame.mixer.Sound(os.path.join("assets", "sounds", "explosion.wav"))
powerup_sound = pygame.mixer.Sound(os.path.join("assets", "sounds", "powerup.wav"))
pygame.mixer.music.load(os.path.join("assets", "sounds", "background.mp3"))

class Laser:
    def __init__(self,x,y,img):
        self.x = x
        self.y = y
        self.img = img
        self.mask = pygame.mask.from_surface(self.img)

    def draw(self, window):
        window.blit(self.img, (self.x,self.y))

    def move(self, vel):
        self.y += vel

    def off_screen(self, height):
        return not(self.y < height and self.y >= 0)

    def collision(self, obj):
        return collide(obj, self)

class Ship:
    COOLDOWN = 30

    def __init__(self, x, y, health=100):
        self.x = x
        self.y = y
        self.health = health
        self.ship_img = None
        self.laser_img = None
        self.lasers = []
        self.cool_down_counter = 0

    def draw(self, window):
        window.blit(self.ship_img, (self.x, self.y))
        for laser in self.lasers:
            laser.draw(window)

    def move_lasers(self, vel, obj):
        self.cooldown()
        for laser in self.lasers:
            laser.move(vel)
            if laser.off_screen(HEIGHT):
                self.lasers.remove(laser)
            elif laser.collision(obj):
                obj.health -= 10
                self.lasers.remove(laser)

    def get_width(self):
        return self.ship_img.get_width()

    def get_height(self):
        return self.ship_img.get_height()

    def cooldown(self):
        if self.cool_down_counter >= self.COOLDOWN:
            self.cool_down_counter = 0
        elif self.cool_down_counter > 0:
            self.cool_down_counter += 1

    def shoot(self):
        if self.cool_down_counter == 0:
            if self.super_shot:
                laser = Laser(self.x-10,self.y,self.laser_img)
                self.lasers.append(laser)
                laser = Laser(self.x+10,self.y,self.laser_img)
                self.lasers.append(laser)
            else:
                laser = Laser(self.x,self.y,self.laser_img)
                self.lasers.append(laser)
            self.cool_down_counter = 1
            laser_sound.play()

class Player(Ship):
    def __init__(self,x,y,health=100):
        super().__init__(x,y,health)
        self.ship_img = YELLOW_SPACE_SHIP
        self.laser_img = YELLOW_LASER
        self.mask = pygame.mask.from_surface(self.ship_img)
        self.max_health = health
        self.shield = False
        self.super_shot = False
        self.super_shot_timer = 0
        self.rapid_fire = False
        self.rapid_fire_timer = 0
        self.original_cooldown = self.COOLDOWN # Store original cooldown

    def move_lasers(self, vel, objs):
        self.cooldown()
        score_gained = 0
        for laser in self.lasers:
            laser.move(vel)
            if laser.off_screen(HEIGHT):
                self.lasers.remove(laser)
            else:
                for obj in objs:
                    if laser.collision(obj):
                        objs.remove(obj)
                        explosion_sound.play()
                        score_gained += 10
                        if laser in self.lasers:
                            self.lasers.remove(laser)
        return score_gained

    def healthbar(self,window):
        pygame.draw.rect(window, (255,0,0), (self.x,self.y+self.ship_img.get_height() + 10, self.ship_img.get_width(), 10))
        pygame.draw.rect(window, (0,255,0), (self.x,self.y+self.ship_img.get_height() + 10, self.ship_img.get_width() * (self.health/self.max_health), 10))

    def draw(self, window):
        super().draw(window)
        self.healthbar(window)
        if self.shield:
            pygame.draw.circle(window, (0,0,255), (self.x + self.get_width()//2, self.y + self.get_height()//2), self.get_width()//2 + 5, 2)
        
        if self.super_shot:
            window.blit(SUPERSHOT_POWERUP, (self.x + self.get_width() - SUPERSHOT_POWERUP.get_width(), self.y - SUPERSHOT_POWERUP.get_height() - 5))
        
        if self.rapid_fire:
            window.blit(RAPIDFIRE_POWERUP, (self.x, self.y - RAPIDFIRE_POWERUP.get_height() - 5))

class Enemy(Ship):
    COLOR_MAP = {
        "red": (RED_SPACE_SHIP, RED_LASER),
        "green": (GREEN_SPACE_SHIP, GREEN_LASER),
        "blue": (BLUE_SPACE_SHIP, BLUE_LASER)
    }

    def __init__(self,x,y,color,level=0,health=100):
        super().__init__(x,y,health + (level * 5))
        self.ship_img, self.laser_img = self.COLOR_MAP[color]
        self.mask = pygame.mask.from_surface(self.ship_img)

    def move(self,vel):
        self.y += vel

    def shoot(self):
        if self.cool_down_counter == 0:
            laser = Laser(self.x + self.get_width()//2 - self.laser_img.get_width()//2, self.y, self.laser_img)
            self.lasers.append(laser)
            self.cool_down_counter = 1

class EnemyStalker(Enemy):
    def __init__(self, x, y, color, health=100):
        super().__init__(x, y, color, health)
        self.stalker_vel = 2

    def move(self, vel, player):
        if self.y < player.y:
            self.y += vel
        if self.x < player.x:
            self.x += self.stalker_vel
        elif self.x > player.x:
            self.x -= self.stalker_vel

class EnemyCircular(Enemy):
    def __init__(self, x, y, color, health=100):
        super().__init__(x, y, color, health)
        self.angle = 0
        self.radius = 50
        self.center_x = self.x
        self.center_y = self.y

    def move(self, vel):
        self.angle += 0.05
        self.x = self.center_x + self.radius * math.cos(self.angle)
        self.y = self.center_y + self.radius * math.sin(self.angle)
        self.center_y += vel

class PowerUp:
    def __init__(self, x, y, img):
        self.x = x
        self.y = y
        self.img = img
        self.mask = pygame.mask.from_surface(self.img)

    def draw(self, window):
        window.blit(self.img, (self.x, self.y))

    def move(self, vel):
        self.y += vel

    def collision(self, obj):
        return collide(obj, self)

class ShieldPowerUp(PowerUp):
    def __init__(self, x, y):
        super().__init__(x, y, SHIELD_POWERUP)

    def activate(self, player):
        player.shield = True

class SuperShotPowerUp(PowerUp):
    def __init__(self, x, y):
        super().__init__(x, y, SUPERSHOT_POWERUP)

    def activate(self, player):
        player.super_shot = True
        player.super_shot_timer = SUPERSHOT_DURATION

class RapidFirePowerUp(PowerUp):
    def __init__(self, x, y):
        super().__init__(x, y, RAPIDFIRE_POWERUP)

    def activate(self, player):
        player.rapid_fire = True
        player.rapid_fire_timer = 5 * 60 # 5 seconds
        player.COOLDOWN = 10 # Reduced cooldown for rapid fire

def collide(obj1, obj2):
    offset_x = obj2.x - obj1.x
    offset_y = obj2.y - obj1.y
    return obj1.mask.overlap(obj2.mask, (offset_x,offset_y)) != None

def main():
    run = True
    FPS = 60
    level = 0
    lives = 5
    score = 0
    lost = False
    lost_count = 0
    main_font = pygame.font.SysFont("comicsans", 50)
    lost_font = pygame.font.SysFont("comicsans", 60)

    enemies = []
    powerups = []
    wave_length = 0
    enemy_vel = 1 + (level * 0.2)
    laser_vel = 4 + (level * 0.1)
    player_vel = 5

    player = Player(300, 630)

    clock = pygame.time.Clock()

    def redraw_window():
        WIN.blit(BG, (0,0))

        # draw text
        level_label = main_font.render(f"Level: {level}", 1, (255,255,255))
        lives_label = main_font.render(f"Lives: {lives}", 1, (255,255,255))
        score_label = main_font.render(f"Score: {score}", 1, (255,255,255))

        WIN.blit(lives_label, (10,10))
        WIN.blit(score_label, (10, 50))
        WIN.blit(level_label, (WIDTH - level_label.get_width() - 10,10))

        for enemy in enemies:
            enemy.draw(WIN)

        for powerup in powerups:
            powerup.draw(WIN)
        
        player.draw(WIN)

        if lost:
            lost_label = lost_font.render("Game over", 1, (255,255,255))
            WIN.blit(lost_label, (WIDTH/2 - lost_label.get_width()/2, 350))

        pygame.display.update()

    while run:
        clock.tick(FPS)
        redraw_window()

        if lives <= 0 or player.health <= 0:
            lost = True
            lost_count += 1
        
        if lost:
            lost_label = lost_font.render("Game Over! Press R to Restart", 1, (255,255,255))
            WIN.blit(lost_label, (WIDTH/2 - lost_label.get_width()/2, 350))
            pygame.display.update()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    run = False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        main()
            continue

        if len(enemies) == 0:
            level += 1
            wave_length += 5
            for i in range(wave_length):
                if level < 3:
                    enemy = Enemy(random.randrange(50, WIDTH-100), random.randrange(-1500, -100), random.choice(["red", "blue", "green"]), level=level)
                elif level < 5:
                    enemy = random.choice([
                        Enemy(random.randrange(50, WIDTH-100), random.randrange(-1500, -100), random.choice(["red", "blue", "green"]), level=level),
                        EnemyStalker(random.randrange(50, WIDTH-100), random.randrange(-1500, -100), "green", level=level)
                    ])
                else:
                    enemy = random.choice([
                        Enemy(random.randrange(50, WIDTH-100), random.randrange(-1500, -100), random.choice(["red", "blue", "green"])),
                        EnemyStalker(random.randrange(50, WIDTH-100), random.randrange(-1500, -100), "green", level=level),
                        EnemyCircular(random.randrange(50, WIDTH-100), random.randrange(-1500, -100), "blue", level=level)
                    ])
                enemies.append(enemy)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
        
        keys = pygame.key.get_pressed()
        if keys[pygame.K_a] and player.x - player_vel > 0: # move left
            player.x -= player_vel
        if keys[pygame.K_d] and player.x + player_vel + player.get_width() < WIDTH: # move right
            player.x += player_vel
        if keys[pygame.K_w] and player.y - player_vel > 0: # up
            player.y -= player_vel
        if keys[pygame.K_s] and player.y + player_vel + player.get_height() + 20 < HEIGHT: # down
            player.y += player_vel
        if keys[pygame.K_SPACE]:
            player.shoot()

        if random.randrange(0, 10*60) == 1:
            powerup = random.choice([
                ShieldPowerUp(random.randrange(50, WIDTH-100), random.randrange(-1500, -100)),
                SuperShotPowerUp(random.randrange(50, WIDTH-100), random.randrange(-1500, -100)),
                RapidFirePowerUp(random.randrange(50, WIDTH-100), random.randrange(-1500, -100))
            ])
            powerups.append(powerup)

        for powerup in powerups[:]:
            powerup.move(1)
            if powerup.collision(player):
                powerup.activate(player)
                powerups.remove(powerup)
                powerup_sound.play()

        if player.super_shot:
            player.super_shot_timer -= 1
            if player.super_shot_timer <= 0:
                player.super_shot = False

        if player.rapid_fire:
            player.rapid_fire_timer -= 1
            if player.rapid_fire_timer <= 0:
                player.rapid_fire = False
                player.COOLDOWN = player.original_cooldown # Reset cooldown

        for enemy in enemies[:]:
            if isinstance(enemy, EnemyStalker):
                enemy.move(enemy_vel, player)
            else:
                enemy.move(enemy_vel)
            enemy.move_lasers(laser_vel, player)

            if random.randrange(0, max(60, 120 - level * 5)) == 1:
                enemy.shoot()

            if collide(enemy, player):
                if player.shield:
                    player.shield = False
                else:
                    player.health -= 10
                enemies.remove(enemy)
            elif enemy.y + enemy.get_height() > HEIGHT:
                lives -= 1
                enemies.remove(enemy)

        score += player.move_lasers(-laser_vel, enemies)

def main_menu():
    title_font = pygame.font.SysFont("comicsans", 70)
    run = True
    pygame.mixer.music.play(-1)
    while run:
        WIN.blit(BG, (0,0))
        title_label = title_font.render("Press the mouse to begin...", 1, (255,255,255))
        WIN.blit(title_label, (WIDTH/2 - title_label.get_width()/2, 350))
        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                main()

    pygame.quit()

main_menu()
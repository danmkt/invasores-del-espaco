import pygame
# Variáveis globais
score = 0
import os
import time
import random
import math

# Power-up images (cores invertidas)
SHIELD_POWERUP = pygame.image.load(os.path.join("assets", "pixel_ship_green_small.png"))
SUPERSHOT_POWERUP = pygame.image.load(os.path.join("assets", "pixel_ship_blue_small.png"))
HEALTH_POWERUP = pygame.image.load(os.path.join("assets", "pixel_ship_red_small.png"))

pygame.font.init()
pygame.mixer.init()

# Game window
WIDTH, HEIGHT = 750, 750
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Space Invaders")

# Load images
# Ships
RED_SPACE_SHIP_ORIGINAL = pygame.image.load(os.path.join("assets","pixel_ship_red_small.png"))
GREEN_SPACE_SHIP_ORIGINAL = pygame.image.load(os.path.join("assets","pixel_ship_green_small.png"))
BLUE_SPACE_SHIP_ORIGINAL = pygame.image.load(os.path.join("assets","pixel_ship_blue_small.png"))

# Reduzir tamanho das naves inimigas em 50%
RED_SPACE_SHIP = pygame.transform.scale(RED_SPACE_SHIP_ORIGINAL, (RED_SPACE_SHIP_ORIGINAL.get_width() // 2, RED_SPACE_SHIP_ORIGINAL.get_height() // 2))
GREEN_SPACE_SHIP = pygame.transform.scale(GREEN_SPACE_SHIP_ORIGINAL, (GREEN_SPACE_SHIP_ORIGINAL.get_width() // 2, GREEN_SPACE_SHIP_ORIGINAL.get_height() // 2))
BLUE_SPACE_SHIP = pygame.transform.scale(BLUE_SPACE_SHIP_ORIGINAL, (BLUE_SPACE_SHIP_ORIGINAL.get_width() // 2, BLUE_SPACE_SHIP_ORIGINAL.get_height() // 2))

# Player ship
YELLOW_SPACE_SHIP_ORIGINAL = pygame.image.load(os.path.join("assets","pixel_ship_yellow.png"))
YELLOW_SPACE_SHIP = pygame.transform.scale(YELLOW_SPACE_SHIP_ORIGINAL, (150, 113))

# Lasers
RED_LASER_ORIGINAL = pygame.image.load(os.path.join("assets","pixel_laser_red.png"))
RED_LASER = pygame.transform.flip(
    pygame.transform.scale(RED_LASER_ORIGINAL, (RED_LASER_ORIGINAL.get_width() // 6, RED_LASER_ORIGINAL.get_height() // 6)),
    False, True)
GREEN_LASER_ORIGINAL = pygame.image.load(os.path.join("assets","pixel_laser_green.png"))
GREEN_LASER = pygame.transform.flip(
    pygame.transform.scale(GREEN_LASER_ORIGINAL, (GREEN_LASER_ORIGINAL.get_width() // 6, GREEN_LASER_ORIGINAL.get_height() // 6)),
    False, True)
BLUE_LASER_ORIGINAL = pygame.image.load(os.path.join("assets","pixel_laser_blue.png"))
BLUE_LASER = pygame.transform.flip(
    pygame.transform.scale(BLUE_LASER_ORIGINAL, (BLUE_LASER_ORIGINAL.get_width() // 4, BLUE_LASER_ORIGINAL.get_height() // 4)),
    False, True)
YELLOW_LASER_ORIGINAL = pygame.image.load(os.path.join("assets","pixel_laser_yellow.png"))
# Reduzir em mais 10% o tamanho do laser amarelo (após já estar em 1/3 do original e -15%)
yellow_laser_width = int((YELLOW_LASER_ORIGINAL.get_width() // 3) * 0.85 * 0.9)
yellow_laser_height = int((YELLOW_LASER_ORIGINAL.get_height() // 3) * 0.85 * 0.9)
YELLOW_LASER = pygame.transform.scale(YELLOW_LASER_ORIGINAL, (yellow_laser_width, yellow_laser_height))

# Background
BG = pygame.transform.scale(pygame.image.load(os.path.join("assets","background-black.png")), (WIDTH, HEIGHT))

# Sound effects (desativados para teste)
laser_sound = pygame.mixer.Sound(os.path.join("assets", "sounds", "laser.wav"))
explosion_sound = pygame.mixer.Sound(os.path.join("assets", "sounds", "explosion.wav"))
pygame.mixer.music.load(os.path.join("assets", "sounds", "background.ogg"))

class Laser:
    def __init__(self,x,y,img):
        self.x = x
        self.y = y
        self.img = img
        self.mask = pygame.mask.from_surface(self.img)

    def draw(self, window):
        # Efeito especial: cor só no objeto (não no fundo transparente)
        color_overlay = None
        if self.img == YELLOW_LASER:
            color_overlay = (255, 255, 0)  # Amarelo
        elif self.img == BLUE_LASER:
            color_overlay = (0, 180, 255)  # Azul
        elif self.img == RED_LASER:
            color_overlay = (255, 40, 40)  # Vermelho
        elif self.img == GREEN_LASER:
            color_overlay = (0, 255, 100)  # Verde
        if color_overlay:
            laser_img = self.img.copy()
            color_mask = pygame.Surface(laser_img.get_size(), pygame.SRCALPHA)
            color_mask.fill(color_overlay + (0,))  # Mantém alpha original
            # Multiplica a cor apenas nos pixels não transparentes
            laser_img.blit(color_mask, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
            window.blit(laser_img, (self.x, self.y))
        else:
            window.blit(self.img, (self.x, self.y))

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

    def move_lasers(self, vel, objs):
        global score
        self.cooldown()
        for laser in self.lasers:
            laser.move(vel)
            if laser.off_screen(HEIGHT):
                self.lasers.remove(laser)
            else:
                for obj in objs:
                    if laser.collision(obj):
                        objs.remove(obj)
                        explosion_sound.play()
                        score += 10
                        if laser in self.lasers:
                            self.lasers.remove(laser)

    def healthbar(self,window):
        pygame.draw.rect(window, (255,0,0), (self.x,self.y+self.ship_img.get_height() + 10, self.ship_img.get_width(), 10))
        pygame.draw.rect(window, (0,255,0), (self.x,self.y+self.ship_img.get_height() + 10, self.ship_img.get_width() * (self.health/self.max_health), 10))

    def draw(self, window):
        super().draw(window)
        self.healthbar(window)
        if self.shield:
            # Efeito especial: escudo circular com cor pulsante (azul para ciano)
            t = pygame.time.get_ticks() / 400.0
            pulse = (math.sin(t) + 1) / 2  # varia de 0 a 1
            color = (
                0,
                int(200 + 55 * pulse),  # G: 200-255
                int(255 * pulse)        # B: 0-255
            )
            pygame.draw.circle(
                window,
                color,
                (self.x + self.get_width()//2, self.y + self.get_height()//2),
                self.get_width()//2 + 5,
                4
            )

class Enemy(Ship):
    COLOR_MAP = {
        "red": (RED_SPACE_SHIP, RED_LASER),
        "green": (GREEN_SPACE_SHIP, GREEN_LASER),
        "blue": (BLUE_SPACE_SHIP, BLUE_LASER)
    }

    def __init__(self,x,y,color,health=100):
        super().__init__(x,y,health)
        self.ship_img, self.laser_img = self.COLOR_MAP[color]
        self.mask = pygame.mask.from_surface(self.ship_img)

    def move(self,vel):
        self.y += vel

    def shoot(self):
        if self.cool_down_counter == 0:
            laser = Laser(self.x-20,self.y,self.laser_img)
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
        # Efeito especial: brilho pulsante para escudo e tiro duplo
        is_special = self.img == SHIELD_POWERUP or self.img == SUPERSHOT_POWERUP
        if is_special:
            t = pygame.time.get_ticks() / 400.0
            pulse = (math.sin(t) + 1) / 2  # 0 a 1
            alpha = int(128 + 127 * pulse)  # 128-255
            # Criar uma cópia da imagem com alpha
            img_copy = self.img.convert_alpha()
            img_copy.fill((255,255,255,alpha), special_flags=pygame.BLEND_RGBA_MULT)
            window.blit(img_copy, (self.x, self.y))
        else:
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
        player.super_shot_timer = 5 * 60 # 5 seconds

class HealthPowerUp(PowerUp):
    def __init__(self, x, y):
        super().__init__(x, y, HEALTH_POWERUP)

    def activate(self, player):
        player.health = min(player.max_health, player.health + 20) # Restore 20 health, not exceeding max_health

def collide(obj1, obj2):
    offset_x = obj2.x - obj1.x
    offset_y = obj2.y - obj1.y
    return obj1.mask.overlap(obj2.mask, (offset_x,offset_y)) != None

def main():
    global score
    run = True
    FPS = 60
    level = 0
    lives = 5
    lost = False
    lost_count = 0
    main_font = pygame.font.SysFont("comicsans", 50)
    lost_font = pygame.font.SysFont("comicsans", 60)

    enemies = []
    powerups = []
    wave_length = 0
    enemy_vel = 1
    laser_vel = 4
    player_vel = 5

    # Centralizar e posicionar a nave no topo
    player_x = WIDTH // 2 - YELLOW_SPACE_SHIP.get_width() // 2
    player_y = HEIGHT - YELLOW_SPACE_SHIP.get_height() - 30
    player = Player(player_x, player_y)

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
            if lost_count > FPS * 3:
                run = False
            else:
                continue

        if len(enemies) == 0:
            level += 1
            wave_length += 5
            for i in range(wave_length):
                if level < 3:
                    enemy = Enemy(random.randrange(50, WIDTH-100), random.randrange(-1500, -100), random.choice(["red", "blue", "green"]))
                elif level < 5:
                    enemy = random.choice([
                        Enemy(random.randrange(50, WIDTH-100), random.randrange(-1500, -100), random.choice(["red", "blue", "green"])),
                        EnemyStalker(random.randrange(50, WIDTH-100), random.randrange(-1500, -100), "green")
                    ])
                else:
                    enemy = random.choice([
                        Enemy(random.randrange(50, WIDTH-100), random.randrange(-1500, -100), random.choice(["red", "blue", "green"])),
                        EnemyStalker(random.randrange(50, WIDTH-100), random.randrange(-1500, -100), "green"),
                        EnemyCircular(random.randrange(50, WIDTH-100), random.randrange(-1500, -100), "blue")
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
                HealthPowerUp(random.randrange(50, WIDTH-100), random.randrange(-1500, -100))
            ])
            powerups.append(powerup)

        for powerup in powerups[:]:
            powerup.move(1)
            if powerup.collision(player):
                powerup.activate(player)
                powerups.remove(powerup)

        if player.super_shot:
            player.super_shot_timer -= 1
            if player.super_shot_timer <= 0:
                player.super_shot = False

        for enemy in enemies[:]:
            if isinstance(enemy, EnemyStalker):
                enemy.move(enemy_vel, player)
            else:
                enemy.move(enemy_vel)
            enemy.move_lasers(laser_vel, player)

            if random.randrange(0, 2*60) == 1:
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

        player.move_lasers(-laser_vel, enemies)

def main_menu():
    title_font = pygame.font.SysFont("comicsans", 70)
    run = True
    pygame.mixer.music.play(-1)

    while run:
        WIN.blit(BG, (0,0))
        # Efeito especial: sombra no texto
        title_text = "Press the mouse to begin..."
        shadow = title_font.render(title_text, 1, (0,0,0))
        WIN.blit(shadow, (WIDTH/2 - shadow.get_width()/2 + 3, 353))
        title_label = title_font.render(title_text, 1, (255,255,0))
        WIN.blit(title_label, (WIDTH/2 - title_label.get_width()/2, 350))
        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                main()

    pygame.quit()

main_menu()
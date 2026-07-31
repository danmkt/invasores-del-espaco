import logging
import pygame
import random
from classes import (
    Assets, Player, Enemy, EnemyStalker, EnemyCircular, 
    ShieldPowerUp, SuperShotPowerUp, HealthPowerUp, collide
)
from config import WIDTH, HEIGHT

logger = logging.getLogger(__name__)

class GameState:
    """
    Classe base para um estado de jogo.
    """
    def __init__(self):
        self.done = False
        self.next_state = None
        self.persist = {}

    def startup(self, persistent_data):
        """Chamado uma vez quando o estado inicia."""
        self.persist = persistent_data

    def handle_event(self, event):
        """Lida com um único evento."""
        if event.type == pygame.QUIT:
            self.done = True
            self.next_state = None

    def update(self):
        """Atualiza a lógica do estado."""
        pass

    def draw(self, screen):
        """Desenha o estado na tela."""
        pass

class MenuState(GameState):
    def __init__(self):
        super().__init__()
        self.title_font = pygame.font.SysFont("comicsans", 70)
        self.assets = Assets()
        if self.assets.music_loaded:
            try:
                pygame.mixer.music.play(-1)
            except pygame.error as exc:
                logger.warning("Não foi possível tocar a música de fundo: %s", exc)

    def handle_event(self, event):
        super().handle_event(event)
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.done = True
            self.next_state = "PLAY"

    def draw(self, screen):
        screen.blit(self.assets.bg, (0,0))
        title_text = "Press the mouse to begin..."
        shadow = self.title_font.render(title_text, 1, (0,0,0))
        screen.blit(shadow, (WIDTH/2 - shadow.get_width()/2 + 3, 353))
        title_label = self.title_font.render(title_text, 1, (255,255,0))
        screen.blit(title_label, (WIDTH/2 - title_label.get_width()/2, 350))

class PlayState(GameState):
    def __init__(self):
        super().__init__()
        self.player = None

    def startup(self, persistent_data):
        super().startup(persistent_data)
        self.score = 0
        self.level = 0
        self.lives = 5
        self.lost = False
        
        self.assets = Assets()
        self.main_font = pygame.font.SysFont("comicsans", 50)

        self.enemies = []
        self.powerups = []
        self.wave_length = 0
        self.enemy_vel = 1
        self.laser_vel = 4
        self.player_vel = 5

        player_x = WIDTH // 2 - self.assets.yellow_space_ship.get_width() // 2
        player_y = HEIGHT - self.assets.yellow_space_ship.get_height() - 30
        self.player = Player(player_x, player_y, self.assets)

        # Game configs
        self.LEVEL_CONFIG = {
            1: {'types': [Enemy], 'colors': ['red', 'blue', 'green']},
            2: {'types': [Enemy], 'colors': ['red', 'blue', 'green']},
            3: {'types': [Enemy, EnemyStalker], 'colors': ['red', 'blue', 'green']},
            4: {'types': [Enemy, EnemyStalker], 'colors': ['green']},
            5: {'types': [Enemy, EnemyStalker, EnemyCircular], 'colors': ['blue']},
        }
        self.POWERUP_CONFIG = [ShieldPowerUp, SuperShotPowerUp, HealthPowerUp]

    def handle_event(self, event):
        super().handle_event(event)
        if self.player is None:
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            self.player.shoot()

    def update(self):
        if self.player is None:
            raise RuntimeError("PlayState.update() chamado antes de PlayState.startup().")

        if self.lives <= 0 or self.player.health <= 0:
            self.lost = True
        
        if self.lost:
            self.persist['score'] = self.score
            self.done = True
            self.next_state = "GAME_OVER"
            return

        # --- Enemy Spawning ---
        if len(self.enemies) == 0:
            self.level += 1
            self.wave_length += 5
            
            current_level_config = self.LEVEL_CONFIG.get(self.level, self.LEVEL_CONFIG[max(self.LEVEL_CONFIG.keys())])
            enemy_types = current_level_config['types']
            enemy_colors = current_level_config['colors']

            for _ in range(self.wave_length):
                enemy_x = random.randrange(50, WIDTH - 100)
                enemy_y = random.randrange(-1500, -100)
                color = random.choice(enemy_colors)
                enemy_class = random.choice(enemy_types)
                
                if enemy_class == EnemyStalker: color = 'green'
                elif enemy_class == EnemyCircular: color = 'blue'

                enemy = enemy_class(enemy_x, enemy_y, color, self.assets)
                self.enemies.append(enemy)

        # --- Player Movement ---
        keys = pygame.key.get_pressed()
        if keys[pygame.K_a] and self.player.x - self.player_vel > 0:
            self.player.x -= self.player_vel
        if keys[pygame.K_d] and self.player.x + self.player_vel + self.player.get_width() < WIDTH:
            self.player.x += self.player_vel
        if keys[pygame.K_w] and self.player.y - self.player_vel > 0:
            self.player.y -= self.player_vel
        if keys[pygame.K_s] and self.player.y + self.player_vel + self.player.get_height() + 20 < HEIGHT:
            self.player.y += self.player_vel

        # --- Powerup Spawning & Movement ---
        if random.randrange(0, 10 * 60) == 1:
            powerup_x = random.randrange(50, WIDTH - 100)
            powerup_y = random.randrange(-1500, -100)
            powerup_class = random.choice(self.POWERUP_CONFIG)
            powerup = powerup_class(powerup_x, powerup_y, self.assets)
            self.powerups.append(powerup)

        for powerup in self.powerups[:]:
            powerup.move(1)
            if powerup.collision(self.player):
                powerup.activate(self.player)
                self.powerups.remove(powerup)

        if self.player.super_shot:
            self.player.super_shot_timer -= 1
            if self.player.super_shot_timer <= 0:
                self.player.super_shot = False

        # --- Enemy Movement & Lasers ---
        for enemy in self.enemies[:]:
            if isinstance(enemy, EnemyStalker):
                enemy.move(self.enemy_vel, self.player)
            else:
                enemy.move(self.enemy_vel)
            
            enemy.move_lasers(self.laser_vel, self.player)

            if random.randrange(0, 2 * 60) == 1:
                enemy.shoot()

            if collide(enemy, self.player):
                if self.player.shield:
                    self.player.shield = False
                else:
                    self.player.health -= 10
                self.enemies.remove(enemy)
            elif enemy.y + enemy.get_height() > HEIGHT:
                self.lives -= 1
                self.enemies.remove(enemy)

        # --- Player Lasers ---
        score_increase = self.player.move_lasers(-self.laser_vel, self.enemies)
        self.score += score_increase

    def draw(self, screen):
        if self.player is None:
            return

        screen.blit(self.assets.bg, (0,0))

        level_label = self.main_font.render(f"Level: {self.level}", 1, (255,255,255))
        lives_label = self.main_font.render(f"Lives: {self.lives}", 1, (255,255,255))
        score_label = self.main_font.render(f"Score: {self.score}", 1, (255,255,255))

        screen.blit(lives_label, (10,10))
        screen.blit(score_label, (10, 50))
        screen.blit(level_label, (WIDTH - level_label.get_width() - 10,10))

        for enemy in self.enemies:
            enemy.draw(screen)
        for powerup in self.powerups:
            powerup.draw(screen)
        
        self.player.draw(screen)
        pygame.display.update()

class GameOverState(GameState):
    def __init__(self):
        super().__init__()
        self.game_over_font = pygame.font.SysFont("comicsans", 80)
        self.score_font = pygame.font.SysFont("comicsans", 50)
        self.final_score = 0
        self.timer = 0

    def startup(self, persistent_data):
        super().startup(persistent_data)
        self.final_score = self.persist.get('score', 0)
        self.timer = 3 * 60 # 3 seconds at 60 FPS

    def update(self):
        self.timer -= 1
        if self.timer <= 0:
            self.done = True
            self.next_state = "MENU"

    def draw(self, screen):
        screen.fill((0, 0, 0)) # Black background
        game_over_label = self.game_over_font.render("Game Over", 1, (255,255,255))
        score_label = self.score_font.render(f"Final Score: {self.final_score}", 1, (255,255,255))
        
        screen.blit(game_over_label, (WIDTH/2 - game_over_label.get_width()/2, 300))
        screen.blit(score_label, (WIDTH/2 - score_label.get_width()/2, 400))

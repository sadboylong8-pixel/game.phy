import math
import os
import random
from array import array
import pygame
import keyplay
import level
from button import Button
import soundback
class GameAssetError(Exception):
    """Raised when a required game asset cannot be loaded."""
class InvalidGameStateError(Exception):
    """Raised when the game enters an unknown screen/state."""
class GameObject:
    def __init__(self, x, y, width, height, speed=0):
        self.rect = pygame.Rect(x, y, width, height)
        self.speed = speed

    def update(self):
        pass

    def is_off_screen(self, screen_width=None, screen_height=None):
        return False

    def draw(self, surface, *args, **kwargs):
        raise NotImplementedError("Draw must be implemented by subclasses")


class MovableGameObject(GameObject):
    def move_vertical(self, delta):
        self.rect.y += delta

    def move_horizontal(self, delta):
        self.rect.x += delta


class Bullet(MovableGameObject):
    def __init__(self, x, y, width, height, speed):
        super().__init__(x, y, width, height, speed)

    def update(self):
        self.move_vertical(-self.speed)

    def is_off_screen(self, screen_width=None, screen_height=None):
        return self.rect.y < -self.rect.height

    def draw(self, surface, image):
        surface.blit(image, self.rect)


class EnemyBullet(MovableGameObject):
    def __init__(self, x, y, speed=5):
        super().__init__(x, y, 10, 18, speed)

    def update(self):
        self.move_vertical(self.speed)

    def is_off_screen(self, screen_height):
        return self.rect.y > screen_height

    def draw(self, surface):
        pygame.draw.circle(surface, Game.RED, self.rect.center, 6)
        pygame.draw.circle(surface, Game.GOLD, self.rect.center, 3)


class Enemy(MovableGameObject):
    def __init__(self, x, y, size, speed, image):
        super().__init__(x, y, size, size, speed)
        self.image = image

    def update(self):
        self.move_vertical(self.speed)

    def is_off_screen(self, screen_height):
        return self.rect.y > screen_height

    def draw(self, surface):
        surface.blit(self.image, self.rect)


class Powerup(MovableGameObject):
    def __init__(self, type_name, rect):
        super().__init__(rect.x, rect.y, rect.width, rect.height, speed=3)
        self.type = type_name

    def update(self):
        self.move_vertical(self.speed)

    def is_off_screen(self, screen_height):
        return self.rect.y > screen_height

    def draw(self, surface, heart_image=None, shield_image=None):
        if self.type == "heart" and heart_image is not None:
            surface.blit(heart_image, self.rect)
            return

        if self.type == "shield" and shield_image is not None:
            surface.blit(shield_image, self.rect)
            return

        if self.type == "heart":
            center = self.rect.center
            pygame.draw.circle(surface, (255, 120, 140), (center[0] - 7, center[1] - 5), 9)
            pygame.draw.circle(surface, (255, 120, 140), (center[0] + 7, center[1] - 5), 9)
            pygame.draw.polygon(
                surface,
                Game.RED,
                [
                    (center[0] - 18, center[1] - 2),
                    (center[0] + 18, center[1] - 2),
                    (center[0], center[1] + 19),
                ],
            )
        elif self.type == "shield":
            pygame.draw.ellipse(surface, Game.PURPLE, self.rect)
            pygame.draw.ellipse(surface, Game.CYAN, self.rect, 3)
            Game.draw_text(surface, "S", pygame.font.SysFont("arial", 22, bold=True), Game.WHITE, self.rect.center)
        else:
            pygame.draw.ellipse(surface, Game.PURPLE, self.rect)
            pygame.draw.ellipse(surface, Game.CYAN, self.rect, 3)
            Game.draw_text(surface, "S", pygame.font.SysFont("arial", 22, bold=True), Game.WHITE, self.rect.center)


class Player(MovableGameObject):
    WIDTH = 100
    HEIGHT = 140
    HIT_WIDTH = 68
    HIT_HEIGHT = 102
    HIT_OFFSET_X = 16
    HIT_OFFSET_Y = 25

    def __init__(self, x, y, speed):
        super().__init__(x, y, self.WIDTH, self.HEIGHT, speed)

    def move(self, keys, boundary_width, boundary_height):
        if keys[keyplay.Controls.LEFT] and self.rect.x > 0:
            self.move_horizontal(-self.speed)
        if keys[keyplay.Controls.RIGHT] and self.rect.x < boundary_width - self.WIDTH:
            self.move_horizontal(self.speed)
        if keys[keyplay.Controls.UP] and self.rect.y > 70:
            self.move_vertical(-self.speed)
        if keys[keyplay.Controls.DOWN] and self.rect.y < boundary_height - 95:
            self.move_vertical(self.speed)

    def get_hit_rect(self):
        return pygame.Rect(
            self.rect.x + self.HIT_OFFSET_X,
            self.rect.y + self.HIT_OFFSET_Y,
            self.HIT_WIDTH,
            self.HIT_HEIGHT,
        )

    def draw(self, surface, image):
        surface.blit(image, self.rect)


class Star:
    def __init__(self, x, y, radius, speed):
        self.x = x
        self.y = y
        self.radius = radius
        self.speed = speed

    def update(self, screen_width, screen_height):
        self.y += self.speed
        if self.y > screen_height:
            self.x = random.randint(0, screen_width)
            self.y = random.randint(-80, -5)

    def draw(self, surface):
        color = (180 + self.radius * 18, 220 + self.radius * 7, 255)
        pygame.draw.circle(surface, color, (int(self.x), int(self.y)), self.radius)


class Game:
    WIDTH = 500
    HEIGHT = 700
    FPS = 60

    WHITE = (255, 255, 255)
    SKY = (68, 178, 255)
    NAVY = (7, 18, 45)
    RED = (240, 60, 72)
    GOLD = (255, 209, 102)
    GREEN = (52, 199, 89)
    PANEL = (12, 28, 66)
    CYAN = (80, 220, 255)
    PURPLE = (155, 110, 255)

    MAX_LIVES = 5
    POWERUP_UNLOCK_LEVEL = 4
    POWERUP_SIZE = 42
    BULLET_SIZE = (80, 60)
    SHIELD_TIME = FPS * 6
    BACKGROUND_SOUND_FILE = "assets/sound/Tension In The Air - Sound Effect (HD) - free sound effects.mp3"

    def __init__(self):
        pygame.init()
        self.validate_game_config()

        self.screen = pygame.display.set_mode((self.WIDTH, self.HEIGHT))
        pygame.display.set_caption("Airplane attack")
        self.clock = pygame.time.Clock()

        self.font = pygame.font.SysFont("arial", 24)
        self.small_font = pygame.font.SysFont("arial", 18)
        self.title_font = pygame.font.SysFont("arial", 54, bold=True)
        self.button_font = pygame.font.SysFont("arial", 28, bold=True)

        self.player_img = self.load_img("assets/main.png", (100, 140))
        self.enemy_img_1 = self.load_img("assets/en1.png", (70, 70))
        self.enemy_img_2 = self.load_img("assets/en2.png", (75, 75))
        self.enemy_imgs = [self.enemy_img_1, self.enemy_img_2]
        self.bullet_img = self.load_img("assets/bullet.png", self.BULLET_SIZE)
        self.heart_img = self.load_img("assets/heart.png", (42, 42))
        self.powerup_heart_img = self.load_img("assets/heart.png", (self.POWERUP_SIZE, self.POWERUP_SIZE))
        self.powerup_shield_img = self.load_img("assets/shield.png", (self.POWERUP_SIZE, self.POWERUP_SIZE))
        self.background_img = self.load_img("assets/back.png", (self.WIDTH, self.HEIGHT))

        self.button_sound = self.create_button_sound()
        if not soundback.play_background_music(self.BACKGROUND_SOUND_FILE, volume=0.32):
            background_sound = soundback.create_background_sound()
            soundback.play_background_music(background_sound)

        self.start_button = Button(140, 330, 220, 58, "START GAME", self.button_font, self.GREEN, self.WHITE, (82, 220, 120))
        self.exit_button = Button(140, 410, 220, 58, "EXIT GAME", self.button_font, self.RED, self.WHITE, (255, 95, 110))
        self.play_again_button = Button(140, 400, 220, 58, "PLAY AGAIN", self.button_font, self.GREEN, self.WHITE, (82, 220, 120))
        self.game_exit_button = Button(140, 475, 220, 58, "EXIT GAME", self.button_font, self.RED, self.WHITE, (255, 95, 110))

        self.stars = [Star(random.randint(0, self.WIDTH), random.randint(0, self.HEIGHT), random.randint(1, 3), random.uniform(0.4, 1.5)) for _ in range(55)]
        self.reset_game()
        self.game_state = "menu"
        self.running = True

    @staticmethod
    def validate_game_config():
        assert Game.WIDTH > 0 and Game.HEIGHT > 0, "Window size must be positive."
        assert Game.FPS > 0, "FPS must be positive."
        if level.MAX_LEVEL < 1:
            raise ValueError("MAX_LEVEL must be at least 1.")

    @staticmethod
    def load_img(path, size):
        if not os.path.exists(path):
            raise GameAssetError(f"Missing asset: {path}")

        try:
            img = pygame.image.load(path).convert_alpha()
            return pygame.transform.scale(img, size)
        except pygame.error as exc:
            raise GameAssetError(f"Cannot load asset: {path}") from exc

    @staticmethod
    def create_button_sound():
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=44100, size=-16, channels=1)

            frequency, _, channels = pygame.mixer.get_init()
            duration = 0.08
            samples = array("h")

            for i in range(int(frequency * duration)):
                t = i / frequency
                fade = 1 - (i / (frequency * duration))
                tone = math.sin(2 * math.pi * 880 * t) + 0.35 * math.sin(2 * math.pi * 1320 * t)
                value = int(9000 * fade * tone)
                for _ in range(channels):
                    samples.append(value)

            return pygame.mixer.Sound(buffer=samples.tobytes())
        except pygame.error:
            return None

    def play_button_sound(self):
        if self.button_sound is not None:
            try:
                self.button_sound.play()
            except pygame.error:
                pass

    @staticmethod
    def draw_text(surface, text, font, color, center):
        text_surface = font.render(text, True, color)
        surface.blit(
            text_surface,
            (
                center[0] - text_surface.get_width() // 2,
                center[1] - text_surface.get_height() // 2,
            ),
        )

    def draw_panel(self, rect):
        shadow = rect.move(0, 8)
        pygame.draw.rect(self.screen, (3, 8, 25), shadow, border_radius=8)
        pygame.draw.rect(self.screen, self.PANEL, rect, border_radius=8)
        pygame.draw.rect(self.screen, (140, 210, 255), rect, 2, border_radius=8)

    def update_stars(self):
        for star in self.stars:
            star.update(self.WIDTH, self.HEIGHT)

    def draw_stars(self):
        for star in self.stars:
            star.draw(self.screen)

    def draw_hud(self):
        hud_rect = pygame.Rect(10, 8, self.WIDTH - 20, 50)
        pygame.draw.rect(self.screen, (3, 12, 35), hud_rect, border_radius=8)
        pygame.draw.rect(self.screen, (65, 155, 230), hud_rect, 2, border_radius=8)

        self.screen.blit(self.font.render(f"Score: {self.score}", True, self.WHITE), (22, 15))
        self.screen.blit(self.font.render(f"Level: {self.current_level}", True, self.GOLD), (175, 15))

        heart_w = self.heart_img.get_width()
        base_x = self.WIDTH - 130
        for i in range(self.lives):
            self.screen.blit(self.heart_img, (base_x + i * (heart_w + 6), 11))

        if self.shield_timer > 0:
            seconds = max(1, self.shield_timer // self.FPS)
            self.screen.blit(self.font.render(f"Shield: {seconds}s", True, self.CYAN), (285, 20))

    def reset_game(self):
        settings = level.get_level_settings(1)
        self.player = Player(self.WIDTH // 2 - Player.WIDTH // 2, self.HEIGHT - 165, 5)
        self.bullets = []
        self.enemy_bullets = []
        self.enemies = []
        self.powerups = []
        self.spawn_timer = 0
        self.powerup_timer = 0
        self.enemy_shot_timer = 0
        self.score = 0
        self.lives = 3
        self.shield_timer = 0
        self.current_level = 1
        self.enemy_speed = settings["enemy_speed"]
        self.spawn_interval = settings["spawn_interval"]
        self.win = False
        self.level_message_timer = 0
        self.bullet_speed = 9

    def spawn_player_bullet(self):
        bullet_x = self.player.rect.centerx - self.BULLET_SIZE[0] // 2
        bullet_y = self.player.rect.y + 5
        self.bullets.append(Bullet(bullet_x, bullet_y, self.BULLET_SIZE[0], self.BULLET_SIZE[1], self.bullet_speed))

    def spawn_enemy(self):
        enemy_image = random.choice(self.enemy_imgs)
        self.enemies.append(Enemy(random.randint(8, self.WIDTH - 70), -65, 62, self.enemy_speed, enemy_image))

    def spawn_powerup(self):
        powerup_type = random.choice(["heart", "shield"])
        x = random.randint(16, self.WIDTH - self.POWERUP_SIZE - 16)
        rect = pygame.Rect(x, -self.POWERUP_SIZE, self.POWERUP_SIZE, self.POWERUP_SIZE)
        self.powerups.append(Powerup(powerup_type, rect))

    def spawn_enemy_bullet(self, shooter):
        bullet_x = shooter.rect.centerx - 5
        bullet_y = shooter.rect.bottom - 5
        self.enemy_bullets.append(EnemyBullet(bullet_x, bullet_y, speed=5))

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return

            if event.type == pygame.KEYDOWN:
                if event.key == keyplay.Controls.PAUSE:
                    if self.game_state == "playing":
                        self.game_state = "menu"
                    else:
                        self.running = False

                if event.key == keyplay.Controls.SHOOT and self.game_state == "playing":
                    self.spawn_player_bullet()

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mouse_pos = pygame.mouse.get_pos()
                if self.game_state == "menu":
                    if self.start_button.is_hovered(mouse_pos):
                        self.play_button_sound()
                        self.reset_game()
                        self.game_state = "playing"
                    elif self.exit_button.is_hovered(mouse_pos):
                        self.play_button_sound()
                        pygame.time.delay(120)
                        self.running = False
                elif self.game_state == "game_over":
                    if self.play_again_button.is_hovered(mouse_pos):
                        self.play_button_sound()
                        self.reset_game()
                        self.game_state = "playing"
                    elif self.game_exit_button.is_hovered(mouse_pos):
                        self.play_button_sound()
                        pygame.time.delay(120)
                        self.running = False

    def update(self):
        if self.game_state != "playing":
            return

        keys = pygame.key.get_pressed()
        self.player.move(keys, self.WIDTH, self.HEIGHT)

        self.spawn_timer += 1
        enemies_left = max(0, level.score_to_next(self.current_level) - self.score)
        if self.spawn_timer > self.spawn_interval and len(self.enemies) < enemies_left:
            self.spawn_enemy()
            self.spawn_timer = 0

        if self.current_level >= self.POWERUP_UNLOCK_LEVEL:
            self.powerup_timer += 1
            if self.powerup_timer > 260:
                self.spawn_powerup()
                self.powerup_timer = 0

        self.enemy_shot_timer += 1
        enemy_fire_interval = max(35, 100 - self.current_level * 6)
        if self.enemy_shot_timer > enemy_fire_interval and self.enemies:
            self.spawn_enemy_bullet(random.choice(self.enemies))
            self.enemy_shot_timer = 0

        if self.shield_timer > 0:
            self.shield_timer -= 1

        player_hit_rect = self.player.get_hit_rect()

        for bullet in self.bullets[:]:
            bullet.update()
            if bullet.is_off_screen():
                self.bullets.remove(bullet)

        for enemy_bullet in self.enemy_bullets[:]:
            enemy_bullet.update()
            if enemy_bullet.is_off_screen(self.HEIGHT):
                self.enemy_bullets.remove(enemy_bullet)
                continue

            if enemy_bullet.rect.colliderect(player_hit_rect):
                self.enemy_bullets.remove(enemy_bullet)
                if self.shield_timer <= 0:
                    self.lives -= 1
                    if self.lives <= 0:
                        self.game_state = "game_over"

        for powerup in self.powerups[:]:
            powerup.update()
            if powerup.is_off_screen(self.HEIGHT):
                self.powerups.remove(powerup)
                continue

            if powerup.rect.colliderect(player_hit_rect):
                if powerup.type == "heart":
                    self.lives = min(self.MAX_LIVES, self.lives + 1)
                elif powerup.type == "shield":
                    self.shield_timer = self.SHIELD_TIME
                self.powerups.remove(powerup)

        for enemy in self.enemies[:]:
            enemy.update()
            if enemy.is_off_screen(self.HEIGHT):
                self.enemies.remove(enemy)
                continue

            if enemy.rect.colliderect(player_hit_rect):
                self.enemies.remove(enemy)
                if self.shield_timer <= 0:
                    self.lives -= 1
                    if self.lives <= 0:
                        self.game_state = "game_over"

        for bullet in self.bullets[:]:
            for enemy in self.enemies[:]:
                if bullet.rect.colliderect(enemy.rect):
                    if bullet in self.bullets:
                        self.bullets.remove(bullet)
                    if enemy in self.enemies:
                        self.enemies.remove(enemy)
                    self.score += 1
                    if self.current_level < level.MAX_LEVEL and self.score >= level.score_to_next(self.current_level):
                        self.current_level += 1
                        settings = level.get_level_settings(self.current_level)
                        self.enemy_speed = settings["enemy_speed"]
                        self.spawn_interval = settings["spawn_interval"]
                        self.level_message_timer = 90
                        self.enemies.clear()
                        self.enemy_bullets.clear()
                    elif self.current_level == level.MAX_LEVEL and self.score >= level.score_to_next(self.current_level):
                        self.win = True
                        self.game_state = "game_over"
                    break

    def draw_menu(self):
        self.draw_text(self.screen, "Airplane attack", self.title_font, self.WHITE, (self.WIDTH // 2, 165))
        self.draw_text(self.screen, "Move with arrows. Press SPACE to shoot.", self.small_font, (220, 235, 255), (self.WIDTH // 2, 230))
        self.draw_text(self.screen, "Reach level 10 and clear the sky.", self.small_font, self.GOLD, (self.WIDTH // 2, 258))
        self.draw_panel(pygame.Rect(95, 300, 310, 205))
        self.start_button.draw(self.screen)
        self.exit_button.draw(self.screen)
 
    def draw_playing(self):
        self.player.draw(self.screen, self.player_img)

        if self.shield_timer > 0:
            shield_rect = self.player.rect.inflate(24, 24)
            pygame.draw.ellipse(self.screen, self.CYAN, shield_rect, 3)

        for bullet in self.bullets:
            bullet.draw(self.screen, self.bullet_img)

        for enemy_bullet in self.enemy_bullets:
            enemy_bullet.draw(self.screen)

        for powerup in self.powerups:
            powerup.draw(self.screen, self.powerup_heart_img, self.powerup_shield_img)

        for enemy in self.enemies:
            enemy.draw(self.screen)

        self.draw_hud()

        if self.level_message_timer > 0:
            self.draw_text(self.screen, f"LEVEL {self.current_level}", self.title_font, self.GOLD, (self.WIDTH // 2, self.HEIGHT // 2))
            self.level_message_timer -= 1

    def draw_game_over(self):
        self.bullets.clear()
        self.enemy_bullets.clear()
        self.enemies.clear()
        self.powerups.clear()

        self.draw_panel(pygame.Rect(65, 215, 370, 315))
        if self.win:
            self.draw_text(self.screen, "YOU WIN!", self.title_font, self.GOLD, (self.WIDTH // 2, 290))
        else:
            self.draw_text(self.screen, "GAME OVER", self.title_font, self.WHITE, (self.WIDTH // 2, 290))
        self.draw_text(self.screen, f"Final Score: {self.score}", self.font, (220, 235, 255), (self.WIDTH // 2, 350))
        self.play_again_button.draw(self.screen)
        self.game_exit_button.draw(self.screen)

    def run(self):
        while self.running:
            self.clock.tick(self.FPS)
            self.screen.blit(self.background_img, (0, 0))
            self.update_stars()
            self.draw_stars()
            self.handle_events()
            self.update()

            if self.game_state == "menu":
                self.draw_menu()
            elif self.game_state == "playing":
                self.draw_playing()
            elif self.game_state == "game_over":
                self.draw_game_over()
            else:
                raise InvalidGameStateError(f"Unknown game state: {self.game_state}")

            pygame.display.update()
if __name__ == "__main__":
    try:
        Game().run()
    except (AssertionError, ValueError, GameAssetError, InvalidGameStateError) as exc:
        print(f"Game error: {exc}")
    finally:
        pygame.quit()

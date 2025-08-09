    import pgzrun, random, math
    from pygame import Rect

    WIDTH, HEIGHT = 800, 500
    GRAVITY, JUMP_STRENGTH, MAX_CHARGE_TIME = 0.5, -10, 2.0
    FOOTSTEP_SOUND_COOLDOWN = 10
    game_started, current_music, music_enabled = False, None, True

    def play_music(song, vol=0.5):
        global current_music
        if not music_enabled:
            music.stop()
            current_music = None
            return
        if current_music != song:
            music.stop()
            music.play(song)
            music.set_volume(vol)
            current_music = song

    def play_sound(sound_name, is_list=False):
        if music_enabled:
            if is_list:
                sounds_list = [f"{sound_name}{str(i).zfill(1)}" for i in range(1, 7)]
                sound_to_play = random.choice(sounds_list)
                getattr(sounds, sound_to_play).play()
            else:
                getattr(sounds, sound_name).play()

    class Player:
        def __init__(self):
            self.x, self.y, self.w, self.h, self.speed, self.vy, self.on_ground, self.facing_left = 100, HEIGHT - 60, 32, 48, 5, 0, False, False
            self.state, self.anim_frame, self.anim_timer, self.img = "idle", 1, 0, Actor("idle1")
            self.hp = self.max_hp = self.mana = self.max_mana = 100
            self.invulnerable, self.invuln_timer = False, 0.0
            self.footstep_timer = 0.0

        def draw(self):
            img_size = 120 if self.state == "attack" else 60
            self.img.pos = (self.x + img_size // 2, self.y + img_size // 2)
            if not self.invulnerable or int(self.invuln_timer * 10) % 2 == 0:
                self.img.draw()
            if self.state != "attack":
                staff = Actor("staff_crystal")
                staff.pos = (self.img.pos[0] + (-20 if self.facing_left else 20), self.img.pos[1])
                staff.flip_x = self.facing_left
                if not self.invulnerable or int(self.invuln_timer * 10) % 2 == 0:
                    staff.draw()

        def animate(self, aiming, charge, mouse=None):
            self.anim_timer += 1
            if self.anim_timer > 6:
                self.anim_timer = 0
                self.anim_frame = self.anim_frame % 6 + 1

            if aiming and mouse:
                self.facing_left = mouse[0] < self.x + self.w // 2
                self.state = "attack"
                f = min(int(1 + (charge / MAX_CHARGE_TIME) * 5), 6)
                self.img.image = f"attackcrystal{f}{'flip' if self.facing_left else ''}"
            elif abs(self.vy) < 0.1 and (keyboard.a or keyboard.d):
                self.state = "run"
                self.img.image = f"run{self.anim_frame}{'flip' if self.facing_left else ''}"
                self.footstep_timer += 1
                if self.footstep_timer >= FOOTSTEP_SOUND_COOLDOWN:
                    play_sound(f"footstep0{random.randint(0, 9)}")
                    self.footstep_timer = 0
            else:
                self.state = "idle"
                self.img.image = f"idle1{'flip' if self.facing_left else ''}"
                self.footstep_timer = 0

        def move(self, keys, aiming):
            if aiming:
                return
            if keys.a:
                self.x -= self.speed
                self.facing_left = True
            elif keys.d:
                self.x += self.speed
                self.facing_left = False
            if keys.space and self.on_ground:
                self.vy = JUMP_STRENGTH
                self.on_ground = False
                play_sound("jump")
            img_size = 120 if self.state == "attack" else 60
            self.x, self.y = max(0, min(self.x, WIDTH - img_size)), max(0, min(self.y, HEIGHT - img_size))

        def physics(self, plats):
            self.vy += GRAVITY
            self.y += self.vy
            img_size = 120 if self.state == "attack" else 60
            if self.y + img_size >= HEIGHT:
                self.y, self.vy, self.on_ground = HEIGHT - img_size, 0, True
            else:
                self.on_ground = False
                for p in plats:
                    if self.x + img_size > p.x and self.x < p.x + p.w and self.y + img_size <= p.y + 10 and self.y + img_size >= p.y and self.vy >= 0:
                        self.y, self.vy, self.on_ground = p.y - img_size, p.vy, True

        def take_damage(self, amount):
            if not self.invulnerable:
                self.hp -= amount
                self.invulnerable, self.invuln_timer = True, 1.0
                play_sound("damage")

        def regen_mana(self, dt):
            self.mana = min(self.max_mana, self.mana + 10 * dt)

    class MagicBall:
        def __init__(self):
            self.x = self.y = self.vx = self.vy = 0
            self.gravity, self.radius, self.active, self.damage = 0.4, 12, False, 1

        def draw(self):
            if self.active:
                screen.draw.filled_circle((self.x, self.y), self.radius, "cyan")

        def update(self):
            if self.active:
                self.x += self.vx
                self.y += self.vy
                self.vy += self.gravity
                if self.x < 0 or self.x > WIDTH or self.y > HEIGHT:
                    self.active = False

    class Enemy:
        def __init__(self, lvl):
            self.x, self.y, self.w, self.h = random.randint(WIDTH // 2, WIDTH - 60), random.randint(100, HEIGHT - 80), 40, 60
            self.hp = 1 + lvl
            self.vx, self.vy = random.choice([-1, 1]) * random.uniform(1, 2), random.choice([-1, 1]) * random.uniform(0.5, 1.5)
            self.fly_frames = [f'monster_fly_{str(i).zfill(3)}' for i in range(7)]
            self.current_frame = self.frame_timer = 0
            self.facing_right, self.attack_range, self.attack_cooldown = False, 50, 0.0

        def draw(self):
            img = Actor(self.fly_frames[self.current_frame % len(self.fly_frames)])
            img.flip_x, img.pos = not self.facing_right, (self.x + self.w // 2, self.y + self.h // 2)
            img.draw()
            bar = Rect(self.x, self.y - 12, self.w, 6)
            hp_ratio = max(self.hp / (1 + game.level), 0)
            screen.draw.filled_rect(bar, "red")
            screen.draw.filled_rect(Rect(bar.x, bar.y, bar.w * hp_ratio, bar.h), "lime")
            screen.draw.rect(bar, "black")

        def update(self, player, dt):
            if self.frame_timer > 4:
                self.frame_timer = 0
                self.current_frame += 1
            self.frame_timer += 1
            self.x += self.vx
            self.y += self.vy
            if self.x <= 0 or self.x + self.w >= WIDTH:
                self.vx *= -1
                self.facing_right = not self.facing_right
            if self.y <= 0 or self.y + self.h >= HEIGHT - 40:
                self.vy *= -1
            px, py, ex, ey = player.x + player.w // 2, player.y + player.h // 2, self.x + self.w // 2, self.y + self.h // 2
            if math.hypot(px - ex, py - ey) < self.attack_range and self.attack_cooldown <= 0:
                player.take_damage(10)
                self.attack_cooldown = 1.5
            self.attack_cooldown = max(0, self.attack_cooldown - dt)

    class Platform:
        def __init__(self, x, y, w, h, vx, vy):
            self.x, self.y, self.w, self.h, self.vx, self.vy = x, y, w, h, vx, vy

        def draw(self):
            screen.draw.filled_rect(Rect(self.x, self.y, self.w, self.h), "darkgray")

        def update(self):
            self.x += self.vx
            self.y += self.vy
            if self.x <= 0 or self.x + self.w >= WIDTH:
                self.vx *= -1
            if self.y <= 0 or self.y + self.h >= HEIGHT - 40:
                self.vy *= -1

    class Button:
        def __init__(self, text, center, font_size, color="white", ocolor="black"):
            self.text, self.center, self.font_size, self.color, self.ocolor = text, center, font_size, color, ocolor
            self.rect = None
            self.rect_inflated = None

        def draw(self):
            screen.draw.text(self.text, center=self.center, fontsize=self.font_size, color=self.color, owidth=2, ocolor=self.ocolor)
            if self.rect is None:
                temp_actor = Actor('idle1')
                temp_actor.text = self.text
                temp_actor.fontsize = self.font_size
                temp_actor.pos = self.center
                self.rect = Rect(temp_actor.left, temp_actor.top, temp_actor.width, temp_actor.height)
                self.rect_inflated = self.rect.inflate(20, 20)

        def is_clicked(self, pos):
            if self.rect_inflated:
                return self.rect_inflated.collidepoint(pos)
            return False

    class Game:
        def __init__(self):
            self.player, self.magic = Player(), MagicBall()
            self.level, self.score, self.aiming, self.charge_start_time = 1, 0, False, 0
            self.mouse_start_pos = self.mouse_end_pos = None
            self.current_game_time, self.game_over = 0.0, False
            self.enemies = [Enemy(self.level)]
            self.platforms = [Platform(200, 400, 120, 20, 2, 0), Platform(500, 300, 120, 20, -2, 0)]
            self.menu_buttons = {
                "start": Button("Start Game", (WIDTH // 2, HEIGHT // 2 - 50), 40, "yellow"),
                "music": Button("Music: ON", (WIDTH // 2, HEIGHT // 2 + 20), 30, "cyan"),
                "quit": Button("Quit", (WIDTH // 2, HEIGHT // 2 + 90), 30, "red")
            }
            self.battle_buttons = {
                "music": Button("Music: ON", (WIDTH - 120, 30), 24, "white"),
                "quit": Button("Quit", (WIDTH - 60, 480), 24, "red")
            }

        def draw(self):
            screen.clear()
            screen.blit("sky", (0, 0))
            screen.draw.text("HP", (20, 10), fontsize=24, color="white")
            screen.draw.filled_rect(Rect(20, 40, 200, 20), "red")
            screen.draw.filled_rect(Rect(20, 40, 200 * (self.player.hp / self.player.max_hp), 20), "lime")
            screen.draw.rect(Rect(20, 40, 200, 20), "black")
            screen.draw.text("Mana", (20, 70), fontsize=24, color="white")
            screen.draw.filled_rect(Rect(20, 100, 200, 20), "blue")
            screen.draw.filled_rect(Rect(20, 100, 200 * (self.player.mana / self.player.max_mana), 20), "cyan")
            screen.draw.rect(Rect(20, 100, 200, 20), "black")
            self.player.draw()
            [e.draw() for e in self.enemies]
            [p.draw() for p in self.platforms]
            self.magic.draw()
            if self.aiming and self.mouse_start_pos and self.mouse_end_pos:
                self.draw_trajectory()
                c = min(self.current_game_time - self.charge_start_time, MAX_CHARGE_TIME)
                screen.draw.text(f"Damage: {1 + int(c * 5)}", (WIDTH // 2 - 50, HEIGHT - 40), fontsize=32, color="orange", owidth=1.5, ocolor="black")

            screen.draw.text(f"Score: {self.score}", (WIDTH // 2 - 120, 10), fontsize=40, color="yellow", owidth=2, ocolor="black")
            screen.draw.text(f"Level: {self.level}", (WIDTH // 2 + 60, 10), fontsize=40, color="cyan", owidth=2, ocolor="black")
            screen.draw.text("A/D: move | Space: jump | Mouse: aim/attack", (10, HEIGHT - 30), fontsize=24, color="white", owidth=1, ocolor="black")
            if self.game_over:
                screen.draw.text("Game Over!", center=(WIDTH // 2, HEIGHT // 2), fontsize=80, color="red")

            self.battle_buttons["music"].text = f"Music: {'ON' if music_enabled else 'OFF'}"
            self.battle_buttons["music"].draw()
            self.battle_buttons["quit"].draw()

        def draw_trajectory(self):
            dx, dy = self.mouse_end_pos[0] - self.mouse_start_pos[0], self.mouse_end_pos[1] - self.mouse_start_pos[1]
            vx, vy = dx / 10, dy / 10
            x, y = self.player.x + self.player.w // 2, self.player.y
            for _ in range(30):
                x += vx
                y += vy
                vy += self.magic.gravity
                screen.draw.filled_circle((x, y), 6, "cyan")

        def update(self, dt):
            if self.game_over:
                return
            self.current_game_time += dt
            self.player.move(keyboard, self.aiming)
            self.player.physics(self.platforms)
            self.magic.update()
            [e.update(self.player, dt) for e in self.enemies]
            [p.update() for p in self.platforms]
            self.check_collisions()
            c = min(self.current_game_time - self.charge_start_time, MAX_CHARGE_TIME)
            self.player.animate(self.aiming, c, self.mouse_end_pos)
            self.player.regen_mana(dt)
            if self.player.invulnerable:
                self.player.invuln_timer -= dt
                self.player.invulnerable = self.player.invuln_timer > 0

        def check_collisions(self):
            if self.magic.active:
                for e in self.enemies[:]:
                    if Rect(e.x, e.y, e.w, e.h).collidepoint((self.magic.x, self.magic.y)):
                        e.hp -= self.magic.damage
                        self.magic.active = False
                        play_sound("damage")
                        if e.hp <= 0:
                            self.enemies.remove(e)
                            self.score += 1
                            play_sound("damage")
                for p in self.platforms:
                    if Rect(p.x, p.y, p.w, p.h).collidepoint((self.magic.x, self.magic.y)):
                        self.magic.active = False
            if self.player.hp <= 0:
                self.game_over = True
            if not self.enemies:
                self.level_up()

        def level_up(self):
            self.level += 1
            self.enemies = [Enemy(self.level) for _ in range(self.level)]

        def on_mouse_down(self, pos, button):
            if not self.game_over and button == mouse.LEFT and not self.magic.active:
                self.aiming = True
                self.charge_start_time = self.current_game_time
                self.mouse_start_pos = self.mouse_end_pos = pos

        def on_mouse_up(self, pos, button):
            if not self.game_over and button == mouse.LEFT and self.aiming:
                self.aiming = False
                self.mouse_end_pos = pos
                self.cast_magic()

        def on_mouse_move(self, pos):
            if not self.game_over and self.aiming:
                self.mouse_end_pos = pos

        def cast_magic(self):
            if self.player.mana >= 30:
                self.player.mana -= 30
                dx, dy = self.mouse_end_pos[0] - self.mouse_start_pos[0], self.mouse_end_pos[1] - self.mouse_start_pos[1]
                c = min(self.current_game_time - self.charge_start_time, MAX_CHARGE_TIME)
                p = 10 + c * 20
                self.magic.x, self.magic.y = self.player.x + self.player.w // 2, self.player.y
                self.magic.vx, self.magic.vy = dx / 10 * (p / 20), dy / 10 * (p / 20)
                self.magic.active, self.magic.damage = True, 1 + int(c * 5)
                play_sound("attack", is_list=True)

    game = Game()

    def draw():
        if not game_started:
            play_music("intro", 0.5)
            screen.clear()
            screen.fill((30, 30, 30))
            screen.draw.text("Mage Hero 1v99", center=(WIDTH // 2, HEIGHT // 3), fontsize=60, color="white", owidth=1.5, ocolor="black")
            game.menu_buttons["start"].draw()
            game.menu_buttons["music"].text = f"Music: {'ON' if music_enabled else 'OFF'}"
            game.menu_buttons["music"].draw()
            game.menu_buttons["quit"].draw()
        else:
            play_music("battle_music", 0.4)
            game.draw()

    def update(dt):
        global game_started
        if game_started:
            game.update(dt)
            if game.game_over:
                pass
        game_started = False if game.game_over else game_started

    def on_mouse_down(pos, button):
        global game_started, music_enabled, current_music
        if not game_started:
            if game.menu_buttons["start"].is_clicked(pos):
                game_started = True
                game.__init__()
            elif game.menu_buttons["music"].is_clicked(pos):
                music_enabled = not music_enabled
                if music_enabled:
                    play_music("intro")
                else:
                    music.stop()
                    current_music = None
            elif game.menu_buttons["quit"].is_clicked(pos):
                quit()
        else:
            if game.battle_buttons["music"].is_clicked(pos):
                music_enabled = not music_enabled
                if music_enabled:
                    play_music("battle_music")
                else:
                    music.stop()
                    current_music = None
            elif game.battle_buttons["quit"].is_clicked(pos):
                quit()
            game.on_mouse_down(pos, button)

    def on_mouse_up(pos, button):
        if game_started:
            game.on_mouse_up(pos, button)

    def on_mouse_move(pos):
        if game_started:
            game.on_mouse_move(pos)

    pgzrun.go()
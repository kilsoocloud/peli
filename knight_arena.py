"""
KNIGHT ARENA - a small action-combat game made with pygame.

Pick a race (Elf, Human or Orc), then fight off waves of enemies as a
knight armed with a sword and a shield.

Controls
    WASD / Arrow keys   move
    Mouse               aim
    Left click / Space  sword swing
    Right click / Shift hold up your shield (blocks hits from the front)
    Esc                 back to race select

Run:  pip install pygame   then   python knight_arena.py
"""
import math
import random
import sys

import pygame
from pygame.math import Vector2 as V

W, H = 960, 640
FPS = 60
ARENA = pygame.Rect(24, 24, W - 48, H - 48)

# --------------------------------------------------------------------------
# Race definitions
# --------------------------------------------------------------------------
RACES = {
    "elf": {
        "name": "ELF",
        "blurb": "Swift and graceful.\nFast on her feet,\nbut fragile.",
        "speed": 275, "hp": 80, "dmg": 15, "swing_cd": 0.30, "reach": 62, "r": 16,
        "skin": (242, 220, 196), "armor": (70, 150, 110), "shield": (46, 110, 80),
        "bars": (0.95, 0.50, 0.45, 0.90),
    },
    "human": {
        "name": "HUMAN",
        "blurb": "Well balanced.\nReliable in every\nsituation.",
        "speed": 225, "hp": 105, "dmg": 21, "swing_cd": 0.42, "reach": 60, "r": 18,
        "skin": (232, 190, 160), "armor": (90, 120, 190), "shield": (50, 75, 150),
        "bars": (0.70, 0.70, 0.65, 0.65),
    },
    "orc": {
        "name": "ORC",
        "blurb": "Brutal strength.\nSlow, but hits hard\nand shrugs off pain.",
        "speed": 185, "hp": 150, "dmg": 30, "swing_cd": 0.58, "reach": 66, "r": 21,
        "skin": (118, 156, 84), "armor": (150, 70, 60), "shield": (110, 45, 40),
        "bars": (0.50, 1.00, 1.00, 0.40),
    },
}
RACE_ORDER = ["elf", "human", "orc"]
BAR_LABELS = ["SPEED", "HEALTH", "DAMAGE", "ATK SPEED"]

SWING_DUR = 0.20
BLOCK_ARC = 1.2  # radians either side of facing that the shield covers


def adiff(a, b):
    """Absolute angular difference."""
    return abs((a - b + math.pi) % (2 * math.pi) - math.pi)


# --------------------------------------------------------------------------
# Drawing
# --------------------------------------------------------------------------
def draw_knight(surf, pos, ang, race, blocking=False, swing=None, flash=0.0, reach=None):
    d = RACES[race]
    r = d["r"]
    s = r / 18.0
    reach = reach or d["reach"]
    fwd = V(math.cos(ang), math.sin(ang))
    right = V(-fwd.y, fwd.x)
    pos = V(pos)

    outline = (30, 32, 42)
    armor = (255, 255, 255) if flash > 0 else d["armor"]
    dark_armor = tuple(int(c * 0.7) for c in armor)

    # shadow
    pygame.draw.ellipse(surf, (22, 24, 30), (pos.x - r, pos.y + r * 0.45, r * 2, r * 1.1))

    # body + pauldrons
    pygame.draw.circle(surf, armor, pos, r)
    pygame.draw.circle(surf, outline, pos, r, 2)
    for sgn in (-1, 1):
        pygame.draw.circle(surf, dark_armor, pos + right * sgn * 14 * s, 7 * s)
        pygame.draw.circle(surf, outline, pos + right * sgn * 14 * s, 7 * s, 2)

    # sword
    hand = pos + right * 15 * s + fwd * 6 * s
    blade = reach - 14
    if swing is not None:
        sa = ang - 1.2 + 2.4 * swing
        length = blade
        # swoosh trail
        steps = 8
        pts = []
        for i in range(steps + 1):
            t = swing * i / steps
            a = ang - 1.2 + 2.4 * t
            pts.append(pos + V(math.cos(a), math.sin(a)) * (reach - 4))
        if len(pts) > 1:
            pygame.draw.lines(surf, (235, 240, 255), False, pts, 3)
    else:
        sa = ang + 0.9
        length = blade * 0.8
    sdir = V(math.cos(sa), math.sin(sa))
    tip = hand + sdir * length
    pygame.draw.line(surf, outline, hand, tip, 7)
    pygame.draw.line(surf, (215, 222, 235), hand, tip, 4)
    perp = V(-sdir.y, sdir.x)
    g = hand + sdir * 5
    pygame.draw.line(surf, (200, 160, 60), g - perp * 7, g + perp * 7, 4)

    # shield
    if blocking:
        c = pos + fwd * 25 * s
        hw = 21 * s
    else:
        c = pos - right * 17 * s + fwd * 5 * s
        hw = 13 * s
    pts = [
        c + right * hw - fwd * 3 * s,
        c + right * hw * 0.85 + fwd * 8 * s,
        c + fwd * 14 * s,
        c - right * hw * 0.85 + fwd * 8 * s,
        c - right * hw - fwd * 3 * s,
    ]
    shield_col = (255, 255, 255) if flash > 0 else d["shield"]
    pygame.draw.polygon(surf, shield_col, pts)
    pygame.draw.polygon(surf, (210, 215, 225), pts, 3)
    pygame.draw.circle(surf, (225, 190, 70), c + fwd * 4 * s, 4.5 * s)

    # head
    head = pos + fwd * 1 * s
    pygame.draw.circle(surf, (165, 172, 186), head, 11 * s)
    pygame.draw.circle(surf, outline, head, 11 * s, 2)
    face = head + fwd * 5 * s
    pygame.draw.circle(surf, d["skin"], face, 6 * s)
    pygame.draw.line(surf, outline, face - right * 5 * s, face + right * 5 * s, 2)  # visor slit
    # eyes
    for sgn in (-1, 1):
        pygame.draw.circle(surf, (20, 20, 25), face + fwd * 1.5 * s + right * sgn * 2.5 * s, 1.3 * s + 0.4)

    if race == "elf":
        for sgn in (-1, 1):
            e = [head + right * sgn * 9 * s - fwd * 1 * s,
                 head + right * sgn * 20 * s - fwd * 7 * s,
                 head + right * sgn * 9 * s + fwd * 5 * s]
            pygame.draw.polygon(surf, d["skin"], e)
            pygame.draw.polygon(surf, outline, e, 1)
    if race == "orc":
        for sgn in (-1, 1):
            a = face + fwd * 5 * s + right * sgn * 3 * s
            b = a + fwd * 5 * s + right * sgn * 0.5 * s
            pygame.draw.line(surf, (245, 245, 230), a, b, 3)
    # helmet crest
    crest = head - fwd * 8 * s
    pygame.draw.circle(surf, d["armor"], crest, 3.5 * s)


class Spark:
    def __init__(self, pos, color, n=1):
        ang = random.uniform(0, math.tau)
        sp = random.uniform(80, 260)
        self.pos = V(pos)
        self.vel = V(math.cos(ang), math.sin(ang)) * sp
        self.life = random.uniform(0.2, 0.45)
        self.color = color

    def update(self, dt):
        self.pos += self.vel * dt
        self.vel *= max(0.0, 1 - 5 * dt)
        self.life -= dt

    def draw(self, surf):
        pygame.draw.circle(surf, self.color, self.pos, max(1, int(self.life * 8)))


class Projectile:
    def __init__(self, pos, vel, dmg):
        self.pos = V(pos)
        self.vel = V(vel)
        self.dmg = dmg
        self.life = 3.0

    def update(self, dt, game):
        self.pos += self.vel * dt
        self.life -= dt
        p = game.player
        if (self.pos - p.pos).length() < p.r + 4:
            p.take_damage(self.dmg, self.pos - self.vel * 0.05)
            self.life = 0
        elif not ARENA.inflate(40, 40).collidepoint(self.pos):
            self.life = 0

    def draw(self, surf):
        d = self.vel.normalize()
        pygame.draw.line(surf, (60, 40, 30), self.pos - d * 12, self.pos + d * 6, 3)
        pygame.draw.polygon(surf, (220, 220, 230), [self.pos + d * 11, self.pos + d * 5 + V(-d.y, d.x) * 3,
                                                    self.pos + d * 5 - V(-d.y, d.x) * 3])


# --------------------------------------------------------------------------
# Enemies
# --------------------------------------------------------------------------
class Enemy:
    def __init__(self, kind, pos, wave):
        self.kind = kind
        self.pos = V(pos)
        self.knock = V()
        self.flash = 0.0
        self.windup = -1.0
        self.atk_cd = random.uniform(0.4, 1.2)
        if kind == "grunt":
            self.r = 15
            self.max_hp = 30 + wave * 5
            self.speed = min(150, 90 + wave * 5)
            self.score = 10
        else:  # archer
            self.r = 13
            self.max_hp = 22 + wave * 3
            self.speed = min(125, 80 + wave * 3)
            self.score = 15
        self.hp = self.max_hp

    def hurt(self, dmg, direction):
        self.hp -= dmg
        self.flash = 0.1
        if direction.length_squared() > 0:
            self.knock = direction.normalize() * 380

    def update(self, dt, game):
        p = game.player
        to_p = p.pos - self.pos
        dist = to_p.length() or 1.0
        dirv = to_p / dist
        self.flash -= dt
        self.pos += self.knock * dt
        self.knock *= max(0.0, 1 - 9 * dt)

        if self.windup >= 0:
            self.windup -= dt
            if self.windup < 0:
                if self.kind == "grunt":
                    if dist <= self.r + p.r + 22:
                        p.take_damage(11, self.pos)
                    self.atk_cd = 1.0
                else:
                    game.projectiles.append(Projectile(self.pos + dirv * 14, dirv * 330, 9))
                    self.atk_cd = 1.9
            return

        self.atk_cd -= dt
        if self.kind == "grunt":
            if dist > self.r + p.r + 8:
                self.pos += dirv * self.speed * dt
            if dist <= self.r + p.r + 20 and self.atk_cd <= 0:
                self.windup = 0.38
        else:
            if dist > 300:
                self.pos += dirv * self.speed * dt
            elif dist < 190:
                self.pos -= dirv * self.speed * dt
            if dist <= 460 and self.atk_cd <= 0:
                self.windup = 0.5

    def draw(self, surf, player_pos):
        col = (255, 255, 255) if self.flash > 0 else ((96, 150, 70) if self.kind == "grunt" else (140, 90, 160))
        outline = (30, 30, 38)
        face = (player_pos - self.pos)
        face = face.normalize() if face.length_squared() else V(1, 0)
        right = V(-face.y, face.x)
        pygame.draw.ellipse(surf, (22, 24, 30), (self.pos.x - self.r, self.pos.y + self.r * 0.4, self.r * 2, self.r))
        pygame.draw.circle(surf, col, self.pos, self.r)
        pygame.draw.circle(surf, outline, self.pos, self.r, 2)
        for sgn in (-1, 1):
            pygame.draw.circle(surf, (230, 60, 50), self.pos + face * 6 + right * sgn * 5, 2.5)
        if self.kind == "grunt":
            # little club
            a = self.pos + right * 14
            pygame.draw.line(surf, (110, 80, 50), a, a + face * 18, 5)
            pygame.draw.circle(surf, (90, 65, 40), a + face * 19, 5)
        else:
            # bow
            c = self.pos + face * 14
            pygame.draw.line(surf, (110, 80, 50), c - right * 12, c + right * 12, 3)
            pygame.draw.line(surf, (200, 200, 200), c - right * 12, c - face * 5, 1)
            pygame.draw.line(surf, (200, 200, 200), c + right * 12, c - face * 5, 1)
        if self.windup >= 0:
            pygame.draw.circle(surf, (255, 80, 60), self.pos, self.r + 7, 2)
            pygame.draw.circle(surf, (255, 200, 60), self.pos - V(0, self.r + 14), 4)
        if self.hp < self.max_hp:
            w = 30
            x, y = self.pos.x - w / 2, self.pos.y - self.r - 12
            pygame.draw.rect(surf, (40, 20, 20), (x, y, w, 4))
            pygame.draw.rect(surf, (220, 60, 60), (x, y, w * max(0, self.hp) / self.max_hp, 4))


# --------------------------------------------------------------------------
# Player
# --------------------------------------------------------------------------
class Player:
    def __init__(self, race, game):
        d = RACES[race]
        self.game = game
        self.race = race
        self.pos = V(W / 2, H / 2)
        self.r = d["r"]
        self.max_hp = d["hp"]
        self.hp = self.max_hp
        self.speed = d["speed"]
        self.dmg = d["dmg"]
        self.swing_cd = d["swing_cd"]
        self.reach = d["reach"]
        self.max_stamina = 100.0
        self.stamina = self.max_stamina
        self.ang = 0.0
        self.knock = V()
        self.swing_t = -1.0
        self.hit_done = True
        self.cd = 0.0
        self.blocking = False
        self.guard_break = 0.0
        self.regen_delay = 0.0
        self.invuln = 0.0
        self.flash = 0.0

    def try_attack(self):
        if self.cd <= 0 and not self.blocking and self.swing_t < 0 and self.guard_break <= 0:
            self.swing_t = 0.0
            self.hit_done = False
            self.cd = self.swing_cd
            fwd = V(math.cos(self.ang), math.sin(self.ang))
            self.knock += fwd * 160

    def take_damage(self, dmg, source):
        if self.invuln > 0:
            return "ignored"
        to_src = source - self.pos
        src_ang = math.atan2(to_src.y, to_src.x) if to_src.length_squared() else self.ang
        if self.blocking and adiff(self.ang, src_ang) <= BLOCK_ARC:
            self.stamina -= dmg * 2.0
            self.game.burst(self.pos + V(math.cos(self.ang), math.sin(self.ang)) * (self.r + 14),
                            (255, 230, 120), 10)
            self.game.shake = max(self.game.shake, 3)
            self.knock += (self.pos - source).normalize() * 120 if (self.pos - source).length_squared() else V()
            if self.stamina <= 0:
                self.stamina = 0
                self.blocking = False
                self.guard_break = 1.1
                self.game.add_text("GUARD BROKEN", self.pos - V(0, 40), (255, 120, 90))
            return "blocked"
        self.hp -= dmg
        self.invuln = 0.35
        self.flash = 0.12
        self.game.burst(self.pos, (230, 60, 60), 12)
        self.game.shake = max(self.game.shake, 7)
        if (self.pos - source).length_squared():
            self.knock += (self.pos - source).normalize() * 260
        if self.hp <= 0:
            self.hp = 0
            self.game.state = "dead"
        return "hit"

    def update(self, dt, keys, mouse_pos, buttons):
        # movement
        move = V(
            (keys[pygame.K_d] or keys[pygame.K_RIGHT]) - (keys[pygame.K_a] or keys[pygame.K_LEFT]),
            (keys[pygame.K_s] or keys[pygame.K_DOWN]) - (keys[pygame.K_w] or keys[pygame.K_UP]),
        )
        if move.length_squared() > 0:
            move = move.normalize()
        speed = self.speed * (0.55 if self.blocking else 1.0) * (0.6 if self.swing_t >= 0 else 1.0)
        self.pos += move * speed * dt + self.knock * dt
        self.knock *= max(0.0, 1 - 9 * dt)
        self.pos.x = max(ARENA.left + self.r, min(ARENA.right - self.r, self.pos.x))
        self.pos.y = max(ARENA.top + self.r, min(ARENA.bottom - self.r, self.pos.y))

        # aim
        aim = V(mouse_pos) - self.pos
        if aim.length_squared() > 4:
            self.ang = math.atan2(aim.y, aim.x)

        # timers
        self.cd -= dt
        self.invuln -= dt
        self.flash -= dt
        self.guard_break -= dt

        # blocking / stamina
        want_block = (buttons[2] or keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT])
        self.blocking = bool(want_block and self.guard_break <= 0 and self.stamina > 0 and self.swing_t < 0)
        if self.blocking:
            self.stamina -= 5 * dt
            self.regen_delay = 0.7
        else:
            self.regen_delay -= dt
            if self.regen_delay <= 0 and self.guard_break <= 0:
                self.stamina = min(self.max_stamina, self.stamina + 30 * dt)
            elif self.guard_break > 0:
                self.stamina = min(self.max_stamina, self.stamina + 12 * dt)

        # swinging
        if self.swing_t >= 0:
            self.swing_t += dt
            if self.swing_t >= 0.07 and not self.hit_done:
                self.hit_done = True
                self.do_hits()
            if self.swing_t >= SWING_DUR:
                self.swing_t = -1.0

    def do_hits(self):
        for e in self.game.enemies:
            to_e = e.pos - self.pos
            dist = to_e.length()
            if dist <= self.reach + e.r and (
                    dist < 1 or adiff(self.ang, math.atan2(to_e.y, to_e.x)) <= 1.2):
                e.hurt(self.dmg, to_e)
                self.game.burst(e.pos, (255, 240, 200), 8)
                self.game.shake = max(self.game.shake, 4)

    def draw(self, surf):
        swing = None if self.swing_t < 0 else min(1.0, self.swing_t / SWING_DUR)
        blink = self.invuln > 0 and int(self.invuln * 30) % 2 == 0 and self.flash <= 0
        if blink:
            return
        draw_knight(surf, self.pos, self.ang, self.race, self.blocking, swing,
                    flash=self.flash, reach=self.reach)


# --------------------------------------------------------------------------
# Game
# --------------------------------------------------------------------------
class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Knight Arena")
        self.screen = pygame.display.set_mode((W, H))
        self.world = pygame.Surface((W, H))
        self.clock = pygame.time.Clock()
        self.f_big = pygame.font.SysFont(None, 84)
        self.f_med = pygame.font.SysFont(None, 40)
        self.f_small = pygame.font.SysFont(None, 26)
        self.f_tiny = pygame.font.SysFont(None, 22)
        self.state = "select"
        self.sel = 1
        self.t = 0.0
        self.race = "human"
        self.player = None
        self.enemies = []
        self.projectiles = []
        self.sparks = []
        self.texts = []
        self.wave = 0
        self.score = 0
        self.wave_timer = 0.0
        self.shake = 0.0
        self.best_wave = 0
        self.hint_t = 0.0

    # ---- helpers
    def burst(self, pos, color, n):
        for _ in range(n):
            self.sparks.append(Spark(pos, color))

    def add_text(self, s, pos, color):
        self.texts.append([s, V(pos), color, 1.0])

    def card_rect(self, i):
        w, h, gap = 260, 390, 30
        x0 = (W - (3 * w + 2 * gap)) // 2
        return pygame.Rect(x0 + i * (w + gap), 165, w, h)

    def start(self, race):
        self.race = race
        self.player = Player(race, self)
        self.enemies = []
        self.projectiles = []
        self.sparks = []
        self.texts = []
        self.wave = 0
        self.score = 0
        self.wave_timer = 1.2
        self.shake = 0
        self.hint_t = 0.0
        self.state = "play"

    def spawn_wave(self):
        self.wave += 1
        self.best_wave = max(self.best_wave, self.wave)
        n = min(14, 2 + self.wave * 2)
        archer_chance = 0 if self.wave < 2 else min(0.4, 0.1 * self.wave)
        for _ in range(n):
            kind = "archer" if random.random() < archer_chance else "grunt"
            for _try in range(20):
                side = random.choice("tblr")
                if side == "t":
                    pos = V(random.uniform(ARENA.left, ARENA.right), ARENA.top + 10)
                elif side == "b":
                    pos = V(random.uniform(ARENA.left, ARENA.right), ARENA.bottom - 10)
                elif side == "l":
                    pos = V(ARENA.left + 10, random.uniform(ARENA.top, ARENA.bottom))
                else:
                    pos = V(ARENA.right - 10, random.uniform(ARENA.top, ARENA.bottom))
                if (pos - self.player.pos).length() > 260:
                    break
            self.enemies.append(Enemy(kind, pos, self.wave))
        self.add_text(f"WAVE {self.wave}", V(W / 2, 90), (255, 235, 170))

    # ---- update
    def update(self, dt, events, keys, mouse_pos, buttons):
        self.t += dt
        for e in events:
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if self.state == "select":
                self.select_event(e)
            elif self.state == "play":
                if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                    self.player.try_attack()
                elif e.type == pygame.KEYDOWN and e.key == pygame.K_SPACE:
                    self.player.try_attack()
                elif e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                    self.state = "select"
            elif self.state == "dead":
                if e.type == pygame.KEYDOWN:
                    if e.key in (pygame.K_RETURN, pygame.K_SPACE):
                        self.start(self.race)
                    elif e.key == pygame.K_ESCAPE:
                        self.state = "select"

        if self.state in ("play", "dead"):
            self.update_world(dt, keys, mouse_pos, buttons)

    def select_event(self, e):
        if e.type == pygame.KEYDOWN:
            if e.key in (pygame.K_LEFT, pygame.K_a):
                self.sel = (self.sel - 1) % 3
            elif e.key in (pygame.K_RIGHT, pygame.K_d):
                self.sel = (self.sel + 1) % 3
            elif e.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.start(RACE_ORDER[self.sel])
            elif e.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()
        elif e.type == pygame.MOUSEMOTION:
            for i in range(3):
                if self.card_rect(i).collidepoint(e.pos):
                    self.sel = i
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            for i in range(3):
                if self.card_rect(i).collidepoint(e.pos):
                    self.sel = i
                    self.start(RACE_ORDER[i])

    def update_world(self, dt, keys, mouse_pos, buttons):
        p = self.player
        if self.state == "play":
            self.hint_t += dt
            p.update(dt, keys, mouse_pos, buttons)
            for e in self.enemies:
                e.update(dt, self)
            for pr in self.projectiles:
                pr.update(dt, self)
        # separation
        for i, a in enumerate(self.enemies):
            for b in self.enemies[i + 1:]:
                d = a.pos - b.pos
                l = d.length()
                m = a.r + b.r
                if 0 < l < m:
                    push = d / l * (m - l) * 0.5
                    a.pos += push
                    b.pos -= push
            d = a.pos - p.pos
            l = d.length()
            m = a.r + p.r
            if 0 < l < m:
                a.pos += d / l * (m - l)
            a.pos.x = max(ARENA.left + a.r, min(ARENA.right - a.r, a.pos.x))
            a.pos.y = max(ARENA.top + a.r, min(ARENA.bottom - a.r, a.pos.y))

        # deaths
        alive = []
        for e in self.enemies:
            if e.hp <= 0:
                self.score += e.score
                self.burst(e.pos, (150, 220, 110) if e.kind == "grunt" else (190, 130, 220), 16)
            else:
                alive.append(e)
        self.enemies = alive
        self.projectiles = [pr for pr in self.projectiles if pr.life > 0]

        # waves
        if self.state == "play" and not self.enemies:
            self.wave_timer -= dt
            if self.wave_timer <= 0:
                if self.wave > 0:
                    heal = int(p.max_hp * 0.2)
                    p.hp = min(p.max_hp, p.hp + heal)
                    p.stamina = p.max_stamina
                self.spawn_wave()
                self.wave_timer = 2.0

        for s in self.sparks:
            s.update(dt)
        self.sparks = [s for s in self.sparks if s.life > 0]
        for t in self.texts:
            t[3] -= dt
            t[1].y -= 20 * dt
        self.texts = [t for t in self.texts if t[3] > 0]
        self.shake = max(0.0, self.shake - 30 * dt)

    # ---- drawing
    def draw_floor(self, surf):
        surf.fill((38, 34, 44))
        pygame.draw.rect(surf, (84, 78, 92), ARENA.inflate(12, 12), border_radius=6)
        pygame.draw.rect(surf, (62, 58, 70), ARENA)
        tile = 64
        for x in range(ARENA.left, ARENA.right, tile):
            for y in range(ARENA.top, ARENA.bottom, tile):
                if ((x - ARENA.left) // tile + (y - ARENA.top) // tile) % 2 == 0:
                    pygame.draw.rect(surf, (68, 64, 76),
                                     (x, y, min(tile, ARENA.right - x), min(tile, ARENA.bottom - y)))

    def text(self, surf, s, font, color, pos, center=False, shadow=True):
        img = font.render(s, True, color)
        rect = img.get_rect()
        if center:
            rect.center = pos
        else:
            rect.topleft = pos
        if shadow:
            sh = font.render(s, True, (15, 15, 20))
            surf.blit(sh, rect.move(2, 2))
        surf.blit(img, rect)

    def draw(self, mouse_pos):
        if self.state == "select":
            self.draw_select()
        else:
            self.draw_play(mouse_pos)
        pygame.display.flip()

    def draw_select(self):
        s = self.screen
        s.fill((28, 26, 36))
        for i in range(0, W, 48):
            pygame.draw.line(s, (34, 32, 44), (i, 0), (i, H))
        self.text(s, "KNIGHT ARENA", self.f_big, (240, 215, 150), (W // 2, 70), center=True)
        self.text(s, "Choose your race", self.f_med, (200, 200, 215), (W // 2, 125), center=True)

        for i, key in enumerate(RACE_ORDER):
            d = RACES[key]
            rect = self.card_rect(i)
            selected = i == self.sel
            bg = (52, 48, 68) if selected else (40, 38, 52)
            border = (240, 215, 150) if selected else (80, 76, 98)
            pygame.draw.rect(s, bg, rect, border_radius=14)
            pygame.draw.rect(s, border, rect, 4 if selected else 2, border_radius=14)

            # knight preview
            c = V(rect.centerx, rect.top + 95)
            if selected:
                ang = math.sin(self.t * 1.5) * 0.9 - 1.0 + 0.5
                cyc = self.t % 2.4
                swing = cyc / 0.6 if cyc < 0.6 else None
                blocking = 1.4 < cyc < 2.2
                if swing is not None:
                    swing = min(1.0, swing)
                draw_knight(s, c, ang + 1.0, key, blocking=blocking and swing is None, swing=swing,
                            reach=d["reach"])
            else:
                draw_knight(s, c, math.pi / 2, key)

            self.text(s, d["name"], self.f_med, (245, 240, 230), (rect.centerx, rect.top + 175), center=True)
            for j, line in enumerate(d["blurb"].split("\n")):
                self.text(s, line, self.f_tiny, (180, 180, 200), (rect.centerx, rect.top + 203 + j * 20),
                          center=True, shadow=False)
            for j, (label, val) in enumerate(zip(BAR_LABELS, d["bars"])):
                y = rect.top + 280 + j * 24
                self.text(s, label, self.f_tiny, (190, 190, 205), (rect.left + 20, y), shadow=False)
                bx, bw = rect.left + 110, 125
                pygame.draw.rect(s, (30, 28, 40), (bx, y + 2, bw, 12), border_radius=4)
                pygame.draw.rect(s, d["armor"], (bx, y + 2, bw * val, 12), border_radius=4)

        self.text(s, "Left / Right to choose  -  Enter or click to start", self.f_small, (170, 170, 190),
                  (W // 2, H - 28), center=True, shadow=False)

    def draw_play(self, mouse_pos):
        w = self.world
        self.draw_floor(w)
        p = self.player

        for sp in self.sparks:
            sp.draw(w)
        # draw in y order
        drawables = [("e", e) for e in self.enemies]
        drawables.append(("p", p))
        drawables.sort(key=lambda it: it[1].pos.y)
        for kind, obj in drawables:
            if kind == "e":
                obj.draw(w, p.pos)
            else:
                obj.draw(w)
        for pr in self.projectiles:
            pr.draw(w)

        # shield arc hint while blocking
        if p.blocking:
            a0 = p.ang - BLOCK_ARC
            pts = [p.pos + V(math.cos(a0 + i * BLOCK_ARC * 2 / 14), math.sin(a0 + i * BLOCK_ARC * 2 / 14)) * (p.r + 42)
                   for i in range(15)]
            pygame.draw.lines(w, (255, 235, 150), False, pts, 1)

        for s, pos, col, life in self.texts:
            self.text(w, s, self.f_med, col, pos, center=True)

        # crosshair
        pygame.draw.circle(w, (255, 255, 255), mouse_pos, 6, 1)
        pygame.draw.circle(w, (255, 255, 255), mouse_pos, 1)

        self.draw_hud(w)

        if self.state == "dead":
            veil = pygame.Surface((W, H), pygame.SRCALPHA)
            veil.fill((10, 8, 14, 170))
            w.blit(veil, (0, 0))
            self.text(w, "YOU HAVE FALLEN", self.f_big, (230, 90, 80), (W // 2, H // 2 - 70), center=True)
            self.text(w, f"Reached wave {self.wave}   -   Score {self.score}", self.f_med, (235, 235, 245),
                      (W // 2, H // 2), center=True)
            self.text(w, "Enter: try again    Esc: change race", self.f_small, (190, 190, 205),
                      (W // 2, H // 2 + 50), center=True)

        off = V(random.uniform(-1, 1), random.uniform(-1, 1)) * self.shake
        self.screen.fill((0, 0, 0))
        self.screen.blit(w, (int(off.x), int(off.y)))

    def draw_hud(self, surf):
        p = self.player
        d = RACES[p.race]
        # health
        pygame.draw.rect(surf, (30, 20, 24), (20, 16, 240, 18), border_radius=5)
        pygame.draw.rect(surf, (210, 60, 70), (20, 16, 240 * p.hp / p.max_hp, 18), border_radius=5)
        pygame.draw.rect(surf, (230, 230, 240), (20, 16, 240, 18), 2, border_radius=5)
        self.text(surf, f"{d['name']}  {int(p.hp)}/{p.max_hp}", self.f_tiny, (255, 255, 255), (28, 17), shadow=True)
        # stamina
        broken = p.guard_break > 0
        scol = (230, 90, 60) if broken and int(self.t * 8) % 2 == 0 else (230, 200, 90)
        pygame.draw.rect(surf, (30, 28, 20), (20, 40, 240, 10), border_radius=4)
        pygame.draw.rect(surf, scol, (20, 40, 240 * p.stamina / p.max_stamina, 10), border_radius=4)
        pygame.draw.rect(surf, (230, 230, 240), (20, 40, 240, 10), 1, border_radius=4)
        self.text(surf, "SHIELD", self.f_tiny, (210, 205, 180), (268, 38), shadow=True)
        # wave/score
        self.text(surf, f"Wave {self.wave}", self.f_med, (245, 235, 200), (W - 150, 14))
        self.text(surf, f"Score {self.score}", self.f_small, (215, 215, 230), (W - 150, 46))
        self.draw_controls_hint(surf)

    def draw_controls_hint(self, surf):
        """Small controls tooltip that fades in, then out, shortly after the game starts."""
        total, fade = 4.5, 0.6
        t = self.hint_t
        if t >= total:
            return
        alpha = min(1.0, t / fade, (total - t) / fade)
        rows = [("WASD", "Move"), ("Mouse", "Aim"),
                ("Left click / Space", "Swing sword"), ("Right click / Shift", "Raise shield")]
        pw, ph = 330, 28 + len(rows) * 26
        panel = pygame.Surface((pw, ph), pygame.SRCALPHA)
        pygame.draw.rect(panel, (20, 18, 28, 215), (0, 0, pw, ph), border_radius=10)
        pygame.draw.rect(panel, (240, 215, 150, 255), (0, 0, pw, ph), 2, border_radius=10)
        for i, (key, action) in enumerate(rows):
            y = 14 + i * 26
            panel.blit(self.f_small.render(key, True, (240, 215, 150)), (16, y))
            panel.blit(self.f_small.render(action, True, (225, 225, 235)), (190, y))
        panel.set_alpha(int(255 * alpha))
        surf.blit(panel, ((W - pw) // 2, H - ph - 40))


def main():
    game = Game()
    while True:
        dt = min(game.clock.tick(FPS) / 1000.0, 0.05)
        events = pygame.event.get()
        game.update(dt, events, pygame.key.get_pressed(), pygame.mouse.get_pos(), pygame.mouse.get_pressed())
        game.draw(pygame.mouse.get_pos())


if __name__ == "__main__":
    main()

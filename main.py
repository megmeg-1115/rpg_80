import pygame
import sys
import random

pygame.init()

WIDTH, HEIGHT = 640, 360
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Simple Battle RPG")

clock = pygame.time.Clock()

def jp_font(size):
    candidates = ["meiryo", "msgothic", "Yu Gothic", "yugothic", "MS Mincho"]
    for name in candidates:
        try:
            return pygame.font.SysFont(name, size)
        except:
            pass
    return pygame.font.SysFont(None, size)

FONT = jp_font(18)
SMALL_FONT = jp_font(16)
BIG_FONT = jp_font(28)

# ---- 色設定 ----
WHITE = (255, 255, 255)
RED = (220, 90, 90)
GREEN = (120, 220, 140)
BLUE = (140, 180, 255)
YELLOW = (245, 225, 140)
GRAY = (120, 120, 120)
PANEL_COLOR = (33, 37, 53)

# ---- 初期化 ----
def init_battle():
    st = {
        "player_max_hp": 100,
        "player_hp": 100,
        "player_max_mp": 30,
        "player_mp": 30,
        "enemy_max_hp": 120,
        "enemy_hp": 120,
        "player_guard": False,
        "message": "たたかいが はじまった！",
        "turn": "player",
        "enemy_action_time": 0,
        "game_over": False,
        "hit_target": None,
        "hit_end_time": 0,
        "projectile": None,
    }
    return st

state = init_battle()

attack_btn = pygame.Rect(40, HEIGHT - 90, 150, 50)
guard_btn = pygame.Rect(245, HEIGHT - 90, 150, 50)
magic_btn = pygame.Rect(450, HEIGHT - 90, 150, 50)

PLAYER_POS = (120, 120)
ENEMY_POS = (WIDTH - 120, 118)

# ---- 描画系 ----
def draw_gradient_background():
    for y in range(HEIGHT):
        r = int(15 + 10 * (y / HEIGHT))
        g = int(15 + 25 * (y / HEIGHT))
        b = int(35 + 60 * (y / HEIGHT))
        pygame.draw.line(screen, (r, g, b), (0, y), (WIDTH, y))
    # 柔らかい光のサークル
    for i in range(6):
        radius = 100 + i * 20
        alpha = max(0, 120 - i * 20)
        surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        pygame.draw.circle(surf, (255, 255, 255, alpha), (WIDTH // 2, HEIGHT // 2), radius)
        screen.blit(surf, (0, 0))

def draw_hp_bar(x, y, w, h, current, maximum, color):
    pygame.draw.rect(screen, GRAY, (x, y, w, h), border_radius=4)
    rate = current / maximum
    rate = max(0, min(1, rate))
    inner_w = int(w * rate)
    pygame.draw.rect(screen, color, (x, y, inner_w, h), border_radius=4)

def draw_player(x, y, highlight=False):
    c = (255, 255, 190) if highlight else BLUE
    pygame.draw.rect(screen, c, (x - 14, y - 20, 28, 40), border_radius=6)
    pygame.draw.circle(screen, c, (x, y - 32), 10)
    pygame.draw.rect(screen, (180, 200, 230), (x - 30, y - 8, 10, 20), border_radius=3)
    pygame.draw.rect(screen, (230, 230, 255), (x + 18, y - 30, 4, 25))
    pygame.draw.polygon(screen, (230, 230, 255), [(x + 20, y - 34), (x + 26, y - 26), (x + 14, y - 26)])

def draw_slime(x, y, highlight=False):
    base = (255, 240, 210) if highlight else (255, 185, 185)
    pygame.draw.ellipse(screen, base, (x - 30, y - 15, 60, 30))
    pygame.draw.circle(screen, base, (x, y - 10), 20)
    pygame.draw.circle(screen, (235, 140, 140), (x - 7, y - 14), 3)
    pygame.draw.circle(screen, (235, 140, 140), (x + 7, y - 14), 3)
    pygame.draw.rect(screen, (235, 140, 140), (x - 10, y + 3, 20, 4), border_radius=2)

def set_hit_effect(st, target, now):
    st["hit_target"] = target
    st["hit_end_time"] = now + 150

def create_projectile(st, from_pos, to_pos, color, damage, target, actor, now):
    st["projectile"] = {
        "from": from_pos,
        "to": to_pos,
        "color": color,
        "damage": damage,
        "target": target,
        "actor": actor,
        "start": now,
        "duration": 250
    }
    st["turn"] = "anim"

def apply_damage_after_projectile(st, proj, now):
    if proj["target"] == "enemy":
        st["enemy_hp"] = max(0, st["enemy_hp"] - proj["damage"])
        set_hit_effect(st, "enemy", now)
    else:
        st["player_hp"] = max(0, st["player_hp"] - proj["damage"])
        set_hit_effect(st, "player", now)

# ---- 行動 ----
def player_attack(st, now):
    dmg = random.randint(10, 16)
    st["message"] = f"こうげき！ {dmg}の ダメージ！"
    create_projectile(st, PLAYER_POS, ENEMY_POS, (255, 240, 180), dmg, "enemy", "player", now)

def player_guard_action(st, now):
    cost = 5
    if st["player_mp"] < cost:
        st["message"] = "MPが たりない！"
        return False
    st["player_mp"] -= cost
    st["player_guard"] = True
    st["message"] = "ぼうぎょの たいせいを ととのえた！（MP-5）"
    return True

def player_magic(st, now):
    cost = 10
    if st["player_mp"] < cost:
        st["message"] = "MPが たりない！"
        return False
    st["player_mp"] -= cost
    dmg = random.randint(22, 30)
    st["message"] = f"まほう！ {dmg}の ダメージ！（MP-10）"
    create_projectile(st, PLAYER_POS, ENEMY_POS, (200, 220, 255), dmg, "enemy", "player", now)
    return True

def enemy_action(st, now):
    dmg = random.randint(14, 20)
    if st["player_guard"]:
        dmg //= 2
        st["player_guard"] = False
    st["message"] = f"てきの こうげき！ {dmg}の ダメージ！"
    create_projectile(st, ENEMY_POS, PLAYER_POS, (255, 210, 210), dmg, "player", "enemy", now)

def draw_button(rect, text, color):
    pygame.draw.rect(screen, color, rect, border_radius=6)
    label = FONT.render(text, True, WHITE)
    screen.blit(label, label.get_rect(center=rect.center))

# ---- メインループ ----
running = True
while running:
    dt = clock.tick(60)
    now = pygame.time.get_ticks()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                state = init_battle()

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if not state["game_over"] and state["turn"] == "player":
                mx, my = event.pos
                acted = False
                if attack_btn.collidepoint(mx, my):
                    player_attack(state, now)
                    acted = True
                elif guard_btn.collidepoint(mx, my):
                    acted = player_guard_action(state, now)
                elif magic_btn.collidepoint(mx, my):
                    acted = player_magic(state, now)

    # ---- 弾アニメーション ----
    if state["projectile"]:
        proj = state["projectile"]
        t = (now - proj["start"]) / proj["duration"]
        if t >= 1:
            apply_damage_after_projectile(state, proj, now)
            state["projectile"] = None

            if state["enemy_hp"] <= 0:
                state["message"] = "かちました！ おめでとう！"
                state["game_over"] = True
            elif state["player_hp"] <= 0:
                state["message"] = "まけました…"
                state["game_over"] = True
            else:
                if proj["actor"] == "player":
                    state["turn"] = "enemy_wait"
                    state["enemy_action_time"] = now + 500
                else:
                    state["turn"] = "player"
    elif not state["game_over"] and state["turn"] == "enemy_wait":
        if now >= state["enemy_action_time"]:
            enemy_action(state, now)

    if state["hit_target"] and now > state["hit_end_time"]:
        state["hit_target"] = None

    # ---- 描画 ----
    draw_gradient_background()

    pygame.draw.rect(screen, PANEL_COLOR, (0, 0, WIDTH, 120))
    draw_hp_bar(40, 30, 200, 16, state["player_hp"], state["player_max_hp"], GREEN)
    hp_txt = FONT.render(f"ゆうしゃ HP {state['player_hp']}/{state['player_max_hp']}", True, WHITE)
    screen.blit(hp_txt, (40, 5))
    mp_txt = SMALL_FONT.render(f"MP {state['player_mp']}/{state['player_max_mp']}", True, (200, 210, 255))
    screen.blit(mp_txt, (40, 50))

    draw_hp_bar(WIDTH - 240, 30, 200, 16, state["enemy_hp"], state["enemy_max_hp"], RED)
    e_txt = FONT.render(f"てき HP {state['enemy_hp']}/{state['enemy_max_hp']}", True, WHITE)
    screen.blit(e_txt, (WIDTH - 240, 5))

    player_hit = (state["hit_target"] == "player")
    enemy_hit = (state["hit_target"] == "enemy")

    draw_player(PLAYER_POS[0], PLAYER_POS[1], player_hit)
    draw_slime(ENEMY_POS[0], ENEMY_POS[1], enemy_hit)

    pygame.draw.rect(screen, PANEL_COLOR, (0, 120, WIDTH, 60))
    screen.blit(FONT.render(state["message"], True, YELLOW), (20, 135))

    pygame.draw.rect(screen, PANEL_COLOR, (0, HEIGHT - 110, WIDTH, 110))
    draw_button(attack_btn, "こうげき", (90, 90, 140))
    draw_button(guard_btn, "ぼうぎょ", (90, 140, 90))
    draw_button(magic_btn, "まほう", (140, 90, 90))

    if state["projectile"]:
        proj = state["projectile"]
        t = max(0, min(1, (now - proj["start"]) / proj["duration"]))
        sx, sy = proj["from"]
        ex, ey = proj["to"]
        cx, cy = sx + (ex - sx) * t, sy + (ey - sy) * t
        pygame.draw.circle(screen, proj["color"], (int(cx), int(cy)), 8)
        pygame.draw.circle(screen, WHITE, (int(cx), int(cy)), 10, 1)

    if state["game_over"]:
        over_txt = SMALL_FONT.render("Rキーでリトライできます", True, WHITE)
        screen.blit(over_txt, (WIDTH//2 - over_txt.get_width()//2, 200))

    pygame.display.flip()

pygame.quit()
sys.exit()

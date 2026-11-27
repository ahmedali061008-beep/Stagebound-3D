"""Stagebound 3D: 60 FPS Raycasting Platformer (Real Stagebound Platforms & 50-Stage Demo)"""
import math
import os
import random
import sys

_APP_DIR = os.path.dirname(os.path.abspath(__file__))
if _APP_DIR not in sys.path:
    sys.path.insert(0, _APP_DIR)

try:
    import pygame
except ImportError:
    pygame = None

from game_audio import play_boss_music, play_game_music, stop_audio

WIDTH, HEIGHT = 900, 520
FPS = 60
FOV = math.pi / 2.6
WORLD_W, WORLD_D = 18.0, 12.0

DEMO_BOSSES = (
    ('Stone Warden', (255, 210, 127), 250, 10),
    ('Iron Colossus', (192, 192, 192), 380, 14),
    ('Abyss Keeper', (155, 89, 182), 420, 16),
    ('Storm Tyrant', (93, 173, 226), 460, 18),
    ('Martin (3D Final Boss)', (231, 76, 60), 700, 24),
)

CHAPTER_THEMES = (
    ((67, 129, 110), (131, 199, 149), (34, 66, 54)),
    ((92, 75, 59), (158, 130, 103), (46, 36, 28)),
    ((60, 120, 152), (130, 185, 199), (28, 56, 74)),
    ((85, 60, 110), (169, 125, 199), (42, 28, 58)),
    ((59, 21, 34), (143, 53, 72), (34, 14, 22)),
)


def to_3d_x(px):
    return 1.0 + (px / WIDTH) * (WORLD_W - 2.0)


def to_3d_h(py):
    return max(0.0, (480.0 - py) / 110.0)


def build_real_stage_3d(stage):
    rng = random.Random(104729 + stage * 7919)
    platforms, switches, hazards, monsters = [], [], [], []
    boss = None
    if stage % 10 == 0:
        platforms.append({'x1': to_3d_x(120), 'x2': to_3d_x(780), 'z1': 4.2, 'z2': 8.2, 'h': to_3d_h(300), 'goal': False})
        platforms.append({'x1': to_3d_x(120), 'x2': to_3d_x(260), 'z1': 2.2, 'z2': 4.4, 'h': to_3d_h(420), 'goal': False})
        platforms.append({'x1': to_3d_x(640), 'x2': to_3d_x(780), 'z1': 2.2, 'z2': 4.4, 'h': to_3d_h(420), 'goal': False})
        platforms.append({'x1': to_3d_x(270), 'x2': to_3d_x(410), 'z1': 3.2, 'z2': 5.2, 'h': to_3d_h(360), 'goal': False})
        platforms.append({'x1': to_3d_x(490), 'x2': to_3d_x(630), 'z1': 3.2, 'z2': 5.2, 'h': to_3d_h(360), 'goal': False})
        goal_plat = {'x1': to_3d_x(390), 'x2': to_3d_x(510), 'z1': 7.5, 'z2': 9.8, 'h': to_3d_h(240), 'goal': True}
        platforms.append(goal_plat)
        b_name, b_col, b_hp, b_dmg = DEMO_BOSSES[min(stage // 10 - 1, 4)]
        boss = {'name': b_name, 'color': b_col, 'hp': b_hp, 'max_hp': b_hp, 'dmg': b_dmg, 'x': WORLD_W / 2.0, 'z': 6.2, 'h': to_3d_h(300), 'vx': 2.2, 'cool': 70, 'defeated': False}
    else:
        prev_x = rng.randint(180, 260)
        for idx, py in enumerate((405, 345, 285, 225)):
            cx = rng.randint(max(130, prev_x - 115), min(WIDTH - 130, prev_x + 115))
            pz = 2.6 + idx * 1.45
            platforms.append({'x1': to_3d_x(cx - 85), 'x2': to_3d_x(cx + 85), 'z1': pz - 1.1, 'z2': pz + 1.1, 'h': to_3d_h(py), 'goal': False})
            prev_x = cx
        goal_plat = {'x1': to_3d_x(380), 'x2': to_3d_x(520), 'z1': 8.2, 'z2': 10.4, 'h': to_3d_h(180), 'goal': True}
        platforms.append(goal_plat)
        for sx in rng.sample((220, 320, 440, 560, 680), min(2 + stage // 12, 4)):
            hazards.append({'x1': to_3d_x(sx), 'x2': to_3d_x(sx + 54), 'z1': 3.5, 'z2': 5.5})
        if stage % 3 == 0:
            switches.append({'x': to_3d_x(160), 'z': 2.4, 'h': 0.0, 'active': False})
            switches.append({'x': to_3d_x(740), 'z': 2.4, 'h': 0.0, 'active': False})
        m_col = (107, 217, 104) if stage <= 20 else ((92, 200, 255) if stage <= 40 else (255, 92, 119))
        for p in platforms[:min(2 + stage // 15, 4)]:
            if p.get('goal'):
                continue
            monsters.append({'x': (p['x1'] + p['x2']) / 2.0, 'z': (p['z1'] + p['z2']) / 2.0, 'h': p['h'], 'min_x': p['x1'] + 0.3, 'max_x': p['x2'] - 0.3, 'vx': 1.8 * rng.choice((-1, 1)), 'hp': 30 + (stage // 10) * 10, 'color': m_col, 'cool': 0})
    return platforms, goal_plat, switches, hazards, monsters, boss


def run_stagebound_3d():
    if pygame is None:
        print('pygame-ce is not installed! Install it with: pip install pygame-ce')
        return
    pygame.init()
    info = pygame.display.Info()
    full_w = info.current_w if info.current_w > 0 else WIDTH
    full_h = info.current_h if info.current_h > 0 else HEIGHT
    is_fullscreen = True
    display = pygame.display.set_mode((full_w, full_h), pygame.NOFRAME)
    screen = pygame.Surface((WIDTH, HEIGHT))
    pygame.display.set_caption('Stagebound 3D - Open Platformer Raycasting (60 FPS)')
    clock = pygame.time.Clock()
    font_hud = pygame.font.SysFont('Segoe UI', 18, bold=True)
    font_small = pygame.font.SysFont('Segoe UI', 14, bold=True)
    font_big = pygame.font.SysFont('Segoe UI', 32, bold=True)
    stage, max_stage, player_hp = 1, 50, 100
    px, pz, py_h, vy_h, on_ground = 2.5, 1.6, 0.0, 0.0, True
    yaw, pitch, attack_timer, damage_flash = math.pi / 2.0, 0.0, 0, 0
    banner_text = 'STAGE 01 - JUMP ACROSS THE 3D PLATFORMS TO THE GOAL!'
    banner_timer = 160
    setting_stage = False
    stage_input_str = ''
    game_state = 'menu'
    menu_idx = 0
    menu_items = ('Start 3D Demo', 'Set Stage (1-50)', 'Controls', 'Exit')
    show_controls_box = False
    platforms, goal_plat, switches, hazards, monsters, boss = build_real_stage_3d(stage)
    projectiles = []

    def load_stage(num):
        nonlocal stage, px, pz, py_h, vy_h, on_ground, yaw, pitch
        nonlocal platforms, goal_plat, switches, hazards, monsters, boss, projectiles, banner_text, banner_timer
        stage = num
        px, pz, py_h, vy_h, on_ground, yaw, pitch = 2.5, 1.6, 0.0, 0.0, True, math.pi / 2.0, 0.0
        projectiles = []
        platforms, goal_plat, switches, hazards, monsters, boss = build_real_stage_3d(stage)
        if boss is not None:
            play_boss_music()
            bname = boss["name"].upper()
            banner_text = f'STAGE {stage:02d} BOSS: {bname}'
        else:
            play_game_music()
            banner_text = f'STAGE {stage:02d} / 50'
        banner_timer = 160

    def enter_game(start_num=1):
        nonlocal game_state, show_controls_box
        load_stage(start_num)
        game_state = 'play'
        show_controls_box = False
        pygame.mouse.set_visible(False)
        pygame.event.set_grab(True)

    def enter_menu():
        nonlocal game_state
        game_state = 'menu'
        play_game_music()
        pygame.event.set_grab(False)
        pygame.mouse.set_visible(True)

    enter_menu()
    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0
        if game_state == 'menu':
            mx_raw, my_raw = pygame.mouse.get_pos()
            mx = int(mx_raw * (WIDTH / full_w)) if is_fullscreen else mx_raw
            my = int(my_raw * (HEIGHT / full_h)) if is_fullscreen else my_raw
            for idx in range(len(menu_items)):
                by = 215 + idx * 54
                if WIDTH // 2 - 150 <= mx <= WIDTH // 2 + 150 and by <= my <= by + 42:
                    menu_idx = idx
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if setting_stage:
                        if event.key == pygame.K_ESCAPE:
                            setting_stage = False
                        elif event.key == pygame.K_BACKSPACE:
                            stage_input_str = stage_input_str[:-1]
                        elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                            setting_stage = False
                            if stage_input_str.isdigit():
                                enter_game(max(1, min(max_stage, int(stage_input_str))))
                        elif event.unicode.isdigit() and len(stage_input_str) < 2:
                            stage_input_str += event.unicode
                        continue
                    if event.key == pygame.K_F11:
                        is_fullscreen = not is_fullscreen
                        display = pygame.display.set_mode((full_w, full_h), pygame.NOFRAME) if is_fullscreen else pygame.display.set_mode((WIDTH, HEIGHT))
                    elif event.key in (pygame.K_UP, pygame.K_w):
                        menu_idx = (menu_idx - 1) % len(menu_items)
                    elif event.key in (pygame.K_DOWN, pygame.K_s):
                        menu_idx = (menu_idx + 1) % len(menu_items)
                    elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        if menu_idx == 0:
                            enter_game(1)
                        elif menu_idx == 1:
                            setting_stage = True
                            stage_input_str = str(stage)
                        elif menu_idx == 2:
                            show_controls_box = not show_controls_box
                        else:
                            running = False
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and not setting_stage:
                    for idx in range(len(menu_items)):
                        by = 215 + idx * 54
                        if WIDTH // 2 - 150 <= mx <= WIDTH // 2 + 150 and by <= my <= by + 42:
                            if idx == 0:
                                enter_game(1)
                            elif idx == 1:
                                setting_stage = True
                                stage_input_str = str(stage)
                            elif idx == 2:
                                show_controls_box = not show_controls_box
                            else:
                                running = False
            screen.fill((13, 19, 34))
            pygame.draw.rect(screen, (22, 34, 58), (0, HEIGHT // 2, WIDTH, HEIGHT // 2))
            title_s = font_big.render('STAGEBOUND 3D', True, (255, 233, 166))
            sub_s = font_hud.render('50-STAGE RAYCASTING PLATFORMER DEMO (60 FPS)', True, (168, 236, 241))
            screen.blit(title_s, (WIDTH // 2 - title_s.get_width() // 2, 70))
            screen.blit(sub_s, (WIDTH // 2 - sub_s.get_width() // 2, 120))
            for idx, label in enumerate(menu_items):
                by = 215 + idx * 54
                fill_c = (49, 93, 114) if idx == menu_idx else (24, 33, 51)
                pygame.draw.rect(screen, fill_c, (WIDTH // 2 - 150, by, 300, 42))
                pygame.draw.rect(screen, (216, 173, 93), (WIDTH // 2 - 150, by, 300, 42), 2)
                l_s = font_hud.render(label, True, (255, 233, 166))
                screen.blit(l_s, (WIDTH // 2 - l_s.get_width() // 2, by + 9))
            if show_controls_box:
                pygame.draw.rect(screen, (16, 24, 39), (140, 442, WIDTH - 280, 44))
                pygame.draw.rect(screen, (158, 255, 200), (140, 442, WIDTH - 280, 44), 2)
                c_s = font_small.render('Mouse: Look  |  WASD: Move  |  Space: Jump  |  Click/F: Attack  |  T: Set Stage  |  Esc: Menu', True, (158, 255, 200))
                screen.blit(c_s, (WIDTH // 2 - c_s.get_width() // 2, 454))
            if setting_stage:
                bw, bh = 360, 130
                bx, by = WIDTH // 2 - bw // 2, HEIGHT // 2 - bh // 2
                pygame.draw.rect(screen, (16, 24, 39), (bx, by, bw, bh))
                pygame.draw.rect(screen, (244, 201, 96), (bx, by, bw, bh), 3)
                t1 = font_hud.render('SET 3D STAGE (1 - 50)', True, (255, 233, 166))
                t2 = font_big.render(f'{stage_input_str}_', True, (158, 255, 200))
                t3 = font_small.render('Type stage number & press Enter (Esc to cancel)', True, (203, 215, 237))
                screen.blit(t1, (WIDTH // 2 - t1.get_width() // 2, by + 14))
                screen.blit(t2, (WIDTH // 2 - t2.get_width() // 2, by + 48))
                screen.blit(t3, (WIDTH // 2 - t3.get_width() // 2, by + 96))
            if is_fullscreen:
                pygame.transform.scale(screen, (full_w, full_h), display)
            else:
                display.blit(screen, (0, 0))
            pygame.display.flip()
            continue
        for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if setting_stage:
                        if event.key == pygame.K_ESCAPE:
                            setting_stage = False
                            pygame.mouse.set_visible(False)
                            pygame.event.set_grab(True)
                        elif event.key == pygame.K_BACKSPACE:
                            stage_input_str = stage_input_str[:-1]
                        elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                            if stage_input_str.isdigit():
                                load_stage(max(1, min(max_stage, int(stage_input_str))))
                            setting_stage = False
                            pygame.mouse.set_visible(False)
                            pygame.event.set_grab(True)
                        elif event.unicode.isdigit() and len(stage_input_str) < 2:
                            stage_input_str += event.unicode
                        continue
                    if event.key == pygame.K_ESCAPE:
                        enter_menu()
                        continue
                    elif event.key == pygame.K_t:
                        setting_stage = True
                        stage_input_str = str(stage)
                        pygame.event.set_grab(False)
                        pygame.mouse.set_visible(True)
                    elif event.key == pygame.K_F11:
                        is_fullscreen = not is_fullscreen
                        display = pygame.display.set_mode((full_w, full_h), pygame.NOFRAME) if is_fullscreen else pygame.display.set_mode((WIDTH, HEIGHT))
                    elif event.key == pygame.K_SPACE and on_ground:
                        vy_h = 4.6
                        on_ground = False
                    elif event.key in (pygame.K_f, pygame.K_m) and attack_timer <= 0:
                        attack_timer = 14
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and attack_timer <= 0 and not setting_stage:
                    attack_timer = 14
                elif event.type == pygame.MOUSEMOTION and not setting_stage:
                    mdx, mdy = event.rel
                    yaw += mdx * 0.0038
                    pitch = max(-160.0, min(180.0, pitch - mdy * 0.65))
        keys = pygame.key.get_pressed()
        move_speed = 4.6 * dt
        dx, dz = 0.0, 0.0
        cos_y, sin_y = math.cos(yaw), math.sin(yaw)
        if keys[pygame.K_w] or keys[pygame.K_UP]:
                dx += cos_y * move_speed
                dz += sin_y * move_speed
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
                dx -= cos_y * move_speed
                dz -= sin_y * move_speed
        if keys[pygame.K_a]:
                dx += sin_y * move_speed * 0.85
                dz -= cos_y * move_speed * 0.85
        if keys[pygame.K_d]:
                dx -= sin_y * move_speed * 0.85
                dz += cos_y * move_speed * 0.85
        px = max(0.6, min(WORLD_W - 0.6, px + dx))
        pz = max(0.6, min(WORLD_D - 0.6, pz + dz))
        prev_h = py_h
        vy_h -= 11.5 * dt
        py_h += vy_h * dt
        on_ground = False
        if py_h <= 0.0:
                py_h, vy_h, on_ground = 0.0, 0.0, True
        elif vy_h <= 0.0:
                for p in platforms:
                    ph = p['h']
                    if p['x1'] - 0.25 <= px <= p['x2'] + 0.25 and p['z1'] - 0.25 <= pz <= p['z2'] + 0.25 and prev_h >= ph - 0.08 and py_h <= ph + 0.05:
                        py_h, vy_h, on_ground = ph, 0.0, True
                        break
        if attack_timer == 12:
                if boss is not None and not boss['defeated']:
                    if math.hypot(boss['x'] - px, boss['z'] - pz) < 2.6 and abs(boss['h'] - py_h) < 1.2:
                        boss['hp'] = max(0, boss['hp'] - 45)
                        if boss['hp'] <= 0:
                            boss['defeated'] = True
                            play_game_music()
                            bname = boss["name"].upper()
                            banner_text = f'{bname} DEFEATED! CLIMB TO THE GOAL!'
                            banner_timer = 180
                for m in list(monsters):
                    if math.hypot(m['x'] - px, m['z'] - pz) < 2.2 and abs(m['h'] - py_h) < 1.0:
                        m['hp'] -= 35
                        if m['hp'] <= 0:
                            monsters.remove(m)
        if attack_timer > 0:
                attack_timer -= 1
        if damage_flash > 0:
                damage_flash -= 1
        if banner_timer > 0:
                banner_timer -= 1
        for hz in hazards:
                if py_h < 0.25 and hz['x1'] <= px <= hz['x2'] and hz['z1'] <= pz <= hz['z2']:
                    player_hp = max(0, player_hp - 12)
                    vy_h, on_ground, damage_flash = 3.8, False, 10
        for sw in switches:
                if not sw['active'] and math.hypot(sw['x'] - px, sw['z'] - pz) < 1.0 and abs(sw['h'] - py_h) < 0.6:
                    sw['active'] = True
                    banner_text, banner_timer = 'SWITCH ACTIVATED!', 90
        for m in monsters:
                m['cool'] = max(0, m['cool'] - 1)
                mx = m['x'] + m['vx'] * dt
                if mx <= m['min_x'] or mx >= m['max_x']:
                    m['vx'] *= -1
                else:
                    m['x'] = mx
                if math.hypot(m['x'] - px, m['z'] - pz) < 0.75 and abs(m['h'] - py_h) < 0.65 and m['cool'] == 0:
                    player_hp = max(0, player_hp - 10)
                    m['cool'], damage_flash = 50, 12
        if boss is not None and not boss['defeated']:
                bx = boss['x'] + boss['vx'] * dt
                if bx < 3.0 or bx > WORLD_W - 3.0:
                    boss['vx'] *= -1
                else:
                    boss['x'] = bx
                boss['cool'] -= 1
                if boss['cool'] <= 0:
                    dist = max(0.5, math.hypot(px - boss['x'], pz - boss['z']))
                    projectiles.append({'x': boss['x'], 'z': boss['z'], 'h': boss['h'] + 0.35, 'vx': ((px - boss['x']) / dist) * 4.2, 'vz': ((pz - boss['z']) / dist) * 4.2, 'life': 150})
                    boss['cool'] = 95
        for pr in list(projectiles):
                pr['x'] += pr['vx'] * dt
                pr['z'] += pr['vz'] * dt
                pr['life'] -= 1
                if pr['life'] <= 0:
                    projectiles.remove(pr)
                    continue
                if math.hypot(pr['x'] - px, pr['z'] - pz) < 0.55 and abs(pr['h'] - (py_h + 0.4)) < 0.65:
                    player_hp = max(0, player_hp - (boss['dmg'] if boss else 12))
                    damage_flash = 14
                    projectiles.remove(pr)
        if player_hp <= 0:
                player_hp = 100
                load_stage(stage)
                banner_text = 'DEFEATED! STAGE RESTARTED'
        switches_ok = all(sw['active'] for sw in switches)
        boss_ok = (boss is None or boss['defeated'])
        in_goal = (goal_plat['x1'] - 0.3 <= px <= goal_plat['x2'] + 0.3 and goal_plat['z1'] - 0.3 <= pz <= goal_plat['z2'] + 0.3 and abs(py_h - goal_plat['h']) < 0.45)
        if switches_ok and boss_ok and in_goal:
                if stage >= max_stage:
                    enter_menu()
                continue
                load_stage(stage + 1)
        sky_col, plat_col, ground_col = CHAPTER_THEMES[min((stage - 1) // 10, 4)]
        horizon = int(HEIGHT * 0.48 + py_h * 55 + pitch)
        pygame.draw.rect(screen, sky_col, (0, 0, WIDTH, max(0, horizon)))
        pygame.draw.rect(screen, ground_col, (0, max(0, horizon), WIDTH, HEIGHT - max(0, horizon)))
        eye_h = py_h + 0.85
        cam_cos, cam_sin = math.cos(yaw), math.sin(yaw)
        def project_pt(wx, wz, wh):
            rx, rz = wx - px, wz - pz
            cz = rx * cam_cos + rz * cam_sin
            cx = -rx * cam_sin + rz * cam_cos
            if cz <= 0.15:
                cz = 0.15
            fov_scale = (WIDTH / 2.0) / math.tan(FOV / 2.0)
            sx = WIDTH / 2.0 + (cx / cz) * fov_scale
            sy = horizon - ((wh - eye_h) / cz) * (fov_scale * 0.65)
            return (int(sx), int(sy), cz)
        sorted_plats = sorted(platforms, key=lambda p: ((p['x1'] + p['x2']) / 2.0 - px) ** 2 + ((p['z1'] + p['z2']) / 2.0 - pz) ** 2, reverse=True)
        for p in sorted_plats:
            x1, x2, z1, z2, ph = p['x1'], p['x2'], p['z1'], p['z2'], p['h']
            corners = ((x1, z1), (x2, z1), (x2, z2), (x1, z2))
            if max((wx - px) * cam_cos + (wz - pz) * cam_sin for wx, wz in corners) <= 0.25:
                continue
            top_pts = [project_pt(wx, wz, ph) for wx, wz in corners]
            bot_pts = [project_pt(wx, wz, max(0.0, ph - 0.18)) for wx, wz in corners]
            top_poly = [(pt[0], pt[1]) for pt in top_pts]
            bot_poly = [(pt[0], pt[1]) for pt in bot_pts]
            is_goal = p['goal']
            fill_top = (245, 187, 89) if (is_goal and switches_ok and boss_ok) else ((104, 113, 129) if is_goal else plat_col)
            side_col = (max(0, fill_top[0] - 45), max(0, fill_top[1] - 45), max(0, fill_top[2] - 45))
            for side_i in range(4):
                nxt = (side_i + 1) % 4
                quad = [top_poly[side_i], top_poly[nxt], bot_poly[nxt], bot_poly[side_i]]
                pygame.draw.polygon(screen, side_col, quad)
            pygame.draw.polygon(screen, fill_top, top_poly)
            pygame.draw.polygon(screen, (255, 245, 210), top_poly, 2)
        for hz in hazards:
            h_corners = ((hz['x1'], hz['z1']), (hz['x2'], hz['z1']), (hz['x2'], hz['z2']), (hz['x1'], hz['z2']))
            if max((wx - px) * cam_cos + (wz - pz) * cam_sin for wx, wz in h_corners) > 0.25:
                h_poly = [(project_pt(wx, wz, 0.04)[0], project_pt(wx, wz, 0.04)[1]) for wx, wz in h_corners]
                pygame.draw.polygon(screen, (232, 75, 95), h_poly)
                pygame.draw.polygon(screen, (255, 225, 181), h_poly, 2)
        entities = []
        for m in monsters:
            entities.append((m['x'], m['z'], m['h'], m['color'], 0.55, 'monster'))
        for sw in switches:
            entities.append((sw['x'], sw['z'], sw['h'], (127, 255, 127) if sw['active'] else (232, 75, 95), 0.35, 'switch'))
        for pr in projectiles:
            entities.append((pr['x'], pr['z'], pr['h'], (255, 110, 45), 0.30, 'proj'))
        if boss is not None and not boss['defeated']:
            entities.append((boss['x'], boss['z'], boss['h'], boss['color'], 1.05, 'boss'))
        entities.sort(key=lambda e: (e[0] - px) ** 2 + (e[1] - pz) ** 2, reverse=True)
        for ex, ez, eh, ecol, e_size, ekind in entities:
            rx, rz = ex - px, ez - pz
            if rx * cam_cos + rz * cam_sin <= 0.25:
                continue
            sx, sy_bot, _ = project_pt(ex, ez, eh)
            _, sy_top, _ = project_pt(ex, ez, eh + e_size)
            sh = max(10, sy_bot - sy_top)
            sw = max(10, int(sh * 0.85))
            pygame.draw.ellipse(screen, ecol, (sx - sw // 2, sy_top, sw, sh))
            pygame.draw.ellipse(screen, (255, 245, 210), (sx - sw // 2, sy_top, sw, sh), 2)
            if ekind in ('boss', 'monster'):
                er = max(2, sw // 9)
                ey = sy_top + int(sh * 0.35)
                pygame.draw.circle(screen, (255, 245, 160), (sx - sw // 5, ey), er)
                pygame.draw.circle(screen, (255, 245, 160), (sx + sw // 5, ey), er)
                if ekind == 'boss':
                    cw = sw // 3
                    pygame.draw.polygon(screen, (255, 215, 80), [(sx - cw, sy_top), (sx - cw // 2, sy_top - sh // 6), (sx, sy_top), (sx + cw // 2, sy_top - sh // 6), (sx + cw, sy_top)])
        swing = math.sin((14 - attack_timer) * 0.35) * 45 if attack_timer > 0 else 0
        bob_y = math.sin(pygame.time.get_ticks() * 0.008) * 5 if (abs(dx) + abs(dz)) > 0 else 0
        sx0, sy0 = WIDTH - 170 - swing, HEIGHT - 15 + bob_y
        pygame.draw.polygon(screen, (220, 232, 244), [(sx0, sy0), (sx0 - 38 - swing, sy0 - 155), (sx0 - 16 - swing, sy0 - 165), (sx0 + 18, sy0)])
        pygame.draw.line(screen, (216, 173, 93), (sx0 - 24, sy0 - 25), (sx0 + 30, sy0 - 35), 7)
        if damage_flash > 0:
            pygame.draw.rect(screen, (230, 50, 60), (0, 0, WIDTH, HEIGHT), 10)
        pygame.draw.rect(screen, (16, 24, 39), (12, 12, 220, 48))
        pygame.draw.rect(screen, (216, 173, 93), (12, 12, 220, 48), 2)
        screen.blit(font_small.render(f'PLAYER 1  |  HP: {player_hp}/100', True, (244, 246, 255)), (20, 17))
        pygame.draw.rect(screen, (77, 184, 255), (20, 38, int(200 * (player_hp / 100.0)), 14))
        stage_surf = font_hud.render(f'3D STAGE {stage:02d}/50', True, (255, 233, 166))
        screen.blit(stage_surf, (WIDTH // 2 - stage_surf.get_width() // 2, 14))
        pygame.draw.rect(screen, (20, 35, 59), (12, 68, 130, 26))
        pygame.draw.rect(screen, (244, 201, 96), (12, 68, 130, 26), 1)
        screen.blit(font_small.render('[T] Set Stage', True, (168, 236, 241)), (24, 71))
        if boss is not None and not boss['defeated']:
            bw = 260
            pygame.draw.rect(screen, (16, 24, 39), (WIDTH // 2 - bw // 2, 42, bw, 22))
            pygame.draw.rect(screen, boss['color'], (WIDTH // 2 - bw // 2 + 2, 44, int((bw - 4) * (boss['hp'] / boss['max_hp'])), 18))
            b_lbl = font_small.render(boss['name'], True, (255, 244, 214))
            screen.blit(b_lbl, (WIDTH // 2 - b_lbl.get_width() // 2, 66))
        if banner_timer > 0:
            b_surf = font_hud.render(banner_text, True, (158, 255, 200))
            screen.blit(b_surf, (WIDTH // 2 - b_surf.get_width() // 2, HEIGHT - 64))
        if setting_stage:
            bw, bh = 360, 130
            bx, by = WIDTH // 2 - bw // 2, HEIGHT // 2 - bh // 2
            pygame.draw.rect(screen, (16, 24, 39), (bx, by, bw, bh))
            pygame.draw.rect(screen, (244, 201, 96), (bx, by, bw, bh), 3)
            t1 = font_hud.render('SET 3D STAGE (1 - 50)', True, (255, 233, 166))
            t2 = font_big.render(f'{stage_input_str}_', True, (158, 255, 200))
            t3 = font_small.render('Type stage number & press Enter (Esc to cancel)', True, (203, 215, 237))
            screen.blit(t1, (WIDTH // 2 - t1.get_width() // 2, by + 14))
            screen.blit(t2, (WIDTH // 2 - t2.get_width() // 2, by + 48))
            screen.blit(t3, (WIDTH // 2 - t3.get_width() // 2, by + 96))
        rad_x0, rad_y0 = WIDTH - 140, 12
        pygame.draw.rect(screen, (16, 24, 39), (rad_x0, rad_y0, 128, 86))
        pygame.draw.rect(screen, (216, 173, 93), (rad_x0, rad_y0, 128, 86), 1)
        for p in platforms:
            rx1 = int(rad_x0 + (p['x1'] / WORLD_W) * 124)
            rx2 = int(rad_x0 + (p['x2'] / WORLD_W) * 124)
            rz1 = int(rad_y0 + (p['z1'] / WORLD_D) * 82)
            rz2 = int(rad_y0 + (p['z2'] / WORLD_D) * 82)
            rc = (245, 187, 89) if p['goal'] else (130, 185, 199)
            pygame.draw.rect(screen, rc, (rx1, rz1, max(2, rx2 - rx1), max(2, rz2 - rz1)))
        rpx = int(rad_x0 + (px / WORLD_W) * 124)
        rpz = int(rad_y0 + (pz / WORLD_D) * 82)
        pygame.draw.circle(screen, (0, 255, 136), (rpx, rpz), 3)
        ctrl_surf = font_small.render('Mouse: Look  |  WASD: Move  |  Space: Jump  |  Click/F: Attack  |  T: Set Stage  |  Esc: Menu', True, (203, 215, 237))
        screen.blit(ctrl_surf, (WIDTH // 2 - ctrl_surf.get_width() // 2, HEIGHT - 24))
        if is_fullscreen:
            pygame.transform.scale(screen, (full_w, full_h), display)
        else:
            display.blit(screen, (0, 0))
        pygame.display.flip()
    pygame.event.set_grab(False)
    pygame.mouse.set_visible(True)
    stop_audio()
    pygame.quit()


if __name__ == '__main__':
    run_stagebound_3d()

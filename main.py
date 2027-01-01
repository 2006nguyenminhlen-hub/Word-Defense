import os
import random
import sys
import pygame

from audio import SoundManager
from database import DatabaseManager
from game_entities import (
    BackgroundGrid,
    CyberCore,
    Enemy,
    FloatText,
    Shockwave,
    draw_glow,
    LaserBeam,
    NEON_BLUE,
    NEON_CYAN,
    NEON_GREEN,
    NEON_ORANGE,
    NEON_PURPLE,
    NEON_RED,
    NEON_YELLOW,
    NeonButton,
    Particle,
    INK,
    draw_glass_panel,
)

WIDTH, HEIGHT = 1024, 720
FPS = 60
LANES = (175, 290, 405, 520)
CORE_POS = (115, 345)


def load_vn_font(size, bold=False):
    candidates = (
        [r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\tahomabd.ttf"]
        if bold
        else [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf", r"C:\Windows\Fonts\tahoma.ttf"]
    )
    for path in candidates:
        if os.path.exists(path):
            try:
                return pygame.font.Font(path, size)
            except pygame.error:
                pass
    return pygame.font.SysFont("arial", size, bold=bold)


def combo_multiplier(combo):
    if combo >= 15:
        return 2.5
    if combo >= 10:
        return 2.0
    if combo >= 5:
        return 1.5
    return 1.0


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Word Defense: Cyber Core (SQLite + Pygame)")
    clock = pygame.time.Clock()

    sound = SoundManager()
    sound.play_bgm("bgm_menu.wav", volume=0.35)

    font_xs = load_vn_font(18, bold=True)
    font_sm = load_vn_font(19, bold=True)
    font_md = load_vn_font(24, bold=True)
    font_lg = load_vn_font(44, bold=True)
    font_xl = load_vn_font(56, bold=True)

    db = DatabaseManager()
    bg = BackgroundGrid(WIDTH, HEIGHT)
    core = CyberCore(*CORE_POS)

    # Trạng thái game
    state = "MENU"  # MENU | TOPIC | TUTORIAL | PLAY | PAUSE | GAMEOVER | REVIEW | LEADERBOARD
    topic = "Random"
    difficulty = "Normal"
    hp = 100
    max_hp = 100
    score = 0
    combo = 0
    best_combo = 0
    wave = 1
    defeated = 0
    highscore, all_best_combo = db.get_highscore()
    session_id = None

    # Dữ liệu chơi
    word_pool = []
    enemies = []
    target_enemy = None
    user_input = ""
    spawn_timer = 0.0
    lasers = []
    particles = []
    shake_timer = 0.0
    damage_flash = 0.0
    feedback_text = ""
    feedback_color = NEON_GREEN
    feedback_timer = 0.0

    # Phân trang bảng Review
    review_page = 0
    REVIEW_PER_PAGE = 9

    # Kỹ năng Power-ups
    freeze_charges = 0
    emp_charges = 0
    freeze_timer = 0.0
    shield_active = False

    # Nút bấm Menu
    btn_start = NeonButton((WIDTH // 2 - 150, 320, 300, 56), "BẮT ĐẦU CHƠI", NEON_GREEN)
    btn_topic = NeonButton((WIDTH // 2 - 150, 392, 300, 52), "CHỌN CHỦ ĐỀ & ĐỘ KHÓ", NEON_CYAN)
    btn_tut = NeonButton((WIDTH // 2 - 150, 458, 300, 52), "HƯỚNG DẪN CHƠI", NEON_BLUE)
    btn_board = NeonButton((WIDTH // 2 - 150, 524, 300, 52), "BẢNG XẾP HẠNG (SQL)", NEON_PURPLE)

    # Nút màn hình Topic & Difficulty
    topic_btns = {
        "Animals": NeonButton((180, 225, 195, 56), "ANIMALS (100)", NEON_GREEN),
        "Food": NeonButton((415, 225, 195, 56), "FOOD (100)", NEON_YELLOW),
        "School": NeonButton((650, 225, 195, 56), "SCHOOL (100)", NEON_CYAN),
        "Random": NeonButton((180, 300, 320, 56), "RANDOM (300 TỪ)", NEON_PURPLE),
        "Review": NeonButton((525, 300, 320, 56), "ÔN TỪ SAI (SQL)", NEON_ORANGE),
    }
    diff_btns = {
        "Easy": NeonButton((235, 435, 165, 50), "EASY", NEON_GREEN),
        "Normal": NeonButton((430, 435, 165, 50), "NORMAL", NEON_YELLOW),
        "Hard": NeonButton((625, 435, 165, 50), "HARD", NEON_RED),
    }
    btn_back_menu = NeonButton((WIDTH // 2 - 115, 610, 230, 52), "QUAY LẠI MENU", NEON_CYAN)
    btn_prev_page = NeonButton((120, 610, 180, 52), "< TRƯỚC", NEON_YELLOW)
    btn_next_page = NeonButton((WIDTH - 300, 610, 180, 52), "SAU >", NEON_YELLOW)

    # Nút màn Pause & GameOver
    btn_pause_hud = NeonButton((WIDTH - 108, 12, 92, 42), "PAUSE", NEON_YELLOW)
    btn_hint = NeonButton((WIDTH - 220, HEIGHT - 76, 190, 52), "GỢI Ý (F1)", NEON_YELLOW)
    btn_resume = NeonButton((WIDTH // 2 - 120, 330, 240, 52), "TIẾP TỤC", NEON_GREEN)
    btn_pause_menu = NeonButton((WIDTH // 2 - 120, 400, 240, 52), "VỀ MENU", NEON_RED)

    btn_retry = NeonButton((WIDTH // 2 - 255, 555, 160, 54), "CHƠI LẠI", NEON_GREEN)
    btn_review = NeonButton((WIDTH // 2 - 80, 555, 175, 54), "ÔN TỪ SAI", NEON_YELLOW)
    btn_gov_menu = NeonButton((WIDTH // 2 + 110, 555, 150, 54), "MENU", NEON_CYAN)

    def set_feedback(text, color, duration=1.2):
        nonlocal feedback_text, feedback_color, feedback_timer
        feedback_text = text
        feedback_color = color
        feedback_timer = duration

    def refill_pool():
        nonlocal word_pool
        word_pool = db.get_words_for_topic(topic)
        if not word_pool and topic == "Review":
            word_pool = db.get_words_for_topic("Random")
        random.shuffle(word_pool)

    def spawn_enemy():
        if not word_pool:
            refill_pool()
        wdata = word_pool.pop()
        lane_y = random.choice(LANES)
        enemies.append(Enemy(wdata, wave, lane_y, WIDTH, difficulty))

    def select_nearest_target():
        nonlocal target_enemy
        if not enemies:
            target_enemy = None
            return
        if target_enemy not in enemies:
            target_enemy = min(enemies, key=lambda e: e.x)

    def start_game():
        nonlocal state, hp, score, combo, best_combo, wave, defeated, session_id
        nonlocal enemies, target_enemy, user_input, spawn_timer
        nonlocal freeze_charges, emp_charges, freeze_timer, shield_active
        nonlocal lasers, particles, shake_timer, feedback_timer
        if topic == "Review" and db.count_all_wrong_words() == 0:
            set_feedback("CHƯA CÓ TỪ SAI NÀO! HÃY CHƠI CHỦ ĐỀ KHÁC TRƯỚC", NEON_YELLOW, 2.0)
            return
        hp = max_hp
        score = 0
        combo = 0
        best_combo = 0
        wave = 1
        defeated = 0
        enemies = []
        target_enemy = None
        user_input = ""
        lasers = []
        particles = []
        freeze_charges = 1 if difficulty == "Easy" else 0
        emp_charges = 0
        freeze_timer = 0.0
        shield_active = False
        shake_timer = 0.0
        feedback_timer = 0.0
        session_id = db.create_session(topic, difficulty)
        refill_pool()
        spawn_enemy()
        select_nearest_target()
        spawn_timer = 2.6
        state = "PLAY"
        sound.play_bgm("bgm.wav", volume=0.35)

    def trigger_gameover():
        nonlocal state, highscore, all_best_combo, feedback_timer
        sound.play("gameover")
        feedback_timer = 0.0
        if session_id is not None:
            db.update_session(session_id, score, wave, best_combo)
        highscore, all_best_combo = db.get_highscore()
        state = "GAMEOVER"

    def spawn_explosion(x, y, color, count=22):
        for _ in range(count):
            particles.append(Particle(x, y, color))

    def max_enemies_for_wave():
        base = 1 if wave < 4 else (2 if wave < 8 else (3 if wave < 14 else 4))
        if difficulty == "Hard":
            return min(5, base + 1)
        if difficulty == "Easy":
            return max(1, base - 1 if wave >= 4 else 1)
        return base

    def handle_submit_answer():
        nonlocal score, combo, best_combo, wave, defeated, user_input
        nonlocal freeze_charges, emp_charges, shield_active, shake_timer
        if not target_enemy:
            return
        ans = user_input.strip().lower()
        user_input = ""
        if not ans:
            return

        if ans in target_enemy.synonyms:
            sound.play("correct")
            combo += 1
            best_combo = max(best_combo, combo)
            defeated += 1
            if topic == "Review":
                db.remove_wrong_word(target_enemy.word_id)
            mult = combo_multiplier(combo)
            gained = target_enemy.points(10 * mult)
            score += gained

            if combo == 5:
                freeze_charges += 1
                set_feedback(f"+{gained} ĐIỂM! COMBO x{mult} • +1 FREEZE [1]", NEON_CYAN, 1.8)
            elif combo == 10:
                emp_charges += 1
                shield_active = True
                set_feedback(f"+{gained} ĐIỂM! COMBO x{mult} • +1 EMP [2] & SHIELD", NEON_PURPLE, 2.0)
            else:
                set_feedback(f"+{gained} ĐIỂM (x{mult})", NEON_GREEN, 0.9)

            lasers.append(LaserBeam(CORE_POS, (target_enemy.x, target_enemy.y), target_enemy.color))
            particles.append(Shockwave(target_enemy.x, target_enemy.y, target_enemy.color))
            particles.append(FloatText(target_enemy.x, target_enemy.y - 30, font_lg.render(f"+{gained}", True, NEON_YELLOW)))
            spawn_explosion(target_enemy.x, target_enemy.y, target_enemy.color, 26)
            enemies.remove(target_enemy)

            if defeated % 3 == 0:
                wave += 1
            if not enemies:
                spawn_enemy()
            select_nearest_target()
        else:
            sound.play("wrong")
            combo = 0
            shake_timer = 0.14
            if session_id is not None:
                db.record_wrong_word(session_id, target_enemy.word_id, ans)
            if difficulty == "Easy":
                set_feedback(f"SAI RỒI! Đáp án: {target_enemy.en_display}", NEON_RED, 1.6)
            elif difficulty == "Normal":
                first = target_enemy.en_display[0]
                set_feedback(f"SAI RỒI! Bắt đầu bằng '{first}...' ({len(target_enemy.en_display)} chữ cái)", NEON_RED, 1.4)
            else:
                set_feedback("SAI RỒI! HÃY THỬ LẠI!", NEON_RED, 1.0)

    def use_hint():
        if not target_enemy:
            return
        if difficulty == "Hard":
            set_feedback("CHẾ ĐỘ HARD KHÔNG HỖ TRỢ GỢI Ý!", NEON_RED, 1.2)
            return
        ch = target_enemy.reveal_letter()
        if ch is None:
            set_feedback("ĐÃ HIỆN HẾT CHỮ CÁI!", NEON_CYAN, 1.2)
            return
        sound.play("click")
        set_feedback(f"GỢI Ý: thêm chữ '{ch.upper()}' • Điểm thưởng còn {target_enemy.points(10 * combo_multiplier(combo + 1))}", NEON_YELLOW, 1.5)

    def draw_hud():
        draw_glass_panel(screen, (0, 0, WIDTH, 66), (255, 255, 255, 240), NEON_BLUE, 1, radius=0)
        stats = [
            (f"SCORE: {score}", NEON_YELLOW),
            (f"COMBO: {combo} (x{combo_multiplier(combo)})", NEON_CYAN),
            (f"WAVE: {wave}", NEON_ORANGE),
            (f"HIGH: {highscore}", INK),
        ]
        hp_col = NEON_GREEN if hp > 50 else (NEON_YELLOW if hp > 25 else NEON_RED)
        pygame.draw.rect(screen, (220, 226, 240), (20, 18, 210, 30), border_radius=15)
        if hp > 0:
            pygame.draw.rect(screen, hp_col, (20, 18, max(30, 210 * hp // max_hp), 30), border_radius=15)
        pygame.draw.rect(screen, INK, (20, 18, 210, 30), 2, border_radius=15)
        label = font_sm.render(f"HP {hp}/{max_hp}", True, INK, (255, 255, 255))
        screen.blit(label, label.get_rect(center=(125, 33)))
        x = 258
        for text, col in stats:
            t = font_sm.render(text, True, col)
            screen.blit(t, (x, 21))
            x += t.get_width() + 28
        btn_pause_hud.draw(screen, font_xs, mouse_pos)

    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0
        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if state == "MENU":
                    if btn_start.is_clicked(mouse_pos):
                        sound.play("click")
                        start_game()
                    elif btn_topic.is_clicked(mouse_pos):
                        sound.play("click")
                        state = "TOPIC"
                    elif btn_tut.is_clicked(mouse_pos):
                        sound.play("click")
                        state = "TUTORIAL"
                    elif btn_board.is_clicked(mouse_pos):
                        sound.play("click")
                        state = "LEADERBOARD"

                elif state == "TOPIC":
                    for name, b in topic_btns.items():
                        if b.is_clicked(mouse_pos):
                            sound.play("click")
                            topic = name
                    for name, b in diff_btns.items():
                        if b.is_clicked(mouse_pos):
                            sound.play("click")
                            difficulty = name
                    if btn_back_menu.is_clicked(mouse_pos):
                        sound.play("click")
                        state = "MENU"

                elif state in ("TUTORIAL", "LEADERBOARD"):
                    if btn_back_menu.is_clicked(mouse_pos):
                        sound.play("click")
                        state = "MENU"

                elif state == "PLAY":
                    if btn_pause_hud.is_clicked(mouse_pos):
                        sound.play("click")
                        state = "PAUSE"
                        sound.pause_bgm()
                    elif btn_hint.is_clicked(mouse_pos):
                        use_hint()
                    else:
                        for e in enemies:
                            if e.contains_point(mouse_pos):
                                sound.play("click")
                                target_enemy = e
                                break

                elif state == "PAUSE":
                    if btn_resume.is_clicked(mouse_pos):
                        sound.play("click")
                        state = "PLAY"
                        sound.unpause_bgm()
                    elif btn_pause_menu.is_clicked(mouse_pos):
                        sound.play("click")
                        feedback_timer = 0.0
                        if session_id is not None:
                            db.update_session(session_id, score, wave, best_combo)
                        highscore, all_best_combo = db.get_highscore()
                        state = "MENU"
                        sound.play_bgm("bgm_menu.wav", volume=0.35)

                elif state == "GAMEOVER":
                    if btn_retry.is_clicked(mouse_pos):
                        sound.play("click")
                        start_game()
                    elif btn_review.is_clicked(mouse_pos):
                        sound.play("click")
                        review_page = 0
                        state = "REVIEW"
                        sound.play_bgm("bgm_menu.wav", volume=0.35)
                    elif btn_gov_menu.is_clicked(mouse_pos):
                        sound.play("click")
                        feedback_timer = 0.0
                        state = "MENU"
                        sound.play_bgm("bgm_menu.wav", volume=0.35)

                elif state == "REVIEW":
                    wrongs_cnt = len(db.get_session_wrong_words(session_id)) if session_id else 0
                    max_page = max(0, (wrongs_cnt - 1) // REVIEW_PER_PAGE)
                    if btn_back_menu.is_clicked(mouse_pos):
                        sound.play("click")
                        feedback_timer = 0.0
                        state = "MENU"
                        sound.play_bgm("bgm_menu.wav", volume=0.35)
                    elif btn_prev_page.is_clicked(mouse_pos) and review_page > 0:
                        sound.play("click")
                        review_page -= 1
                    elif btn_next_page.is_clicked(mouse_pos) and review_page < max_page:
                        sound.play("click")
                        review_page += 1

            elif event.type == pygame.KEYDOWN:
                if state == "PLAY":
                    if event.key == pygame.K_ESCAPE:
                        state = "PAUSE"
                        sound.pause_bgm()
                    elif event.key == pygame.K_F2:
                        muted = sound.toggle_mute()
                        set_feedback("ĐÃ TẮT TIẾNG" if muted else "ĐÃ BẬT TIẾNG", NEON_CYAN, 1.0)
                    elif event.key == pygame.K_TAB and len(enemies) > 1:
                        idx = enemies.index(target_enemy) if target_enemy in enemies else -1
                        target_enemy = enemies[(idx + 1) % len(enemies)]
                    elif event.key == pygame.K_1 and freeze_charges > 0:
                        sound.play("freeze")
                        freeze_charges -= 1
                        freeze_timer = 5.0
                        set_feedback("FREEZE KÍCH HOẠT (5 GIÂY)!", NEON_CYAN, 1.5)
                    elif event.key == pygame.K_2 and emp_charges > 0 and enemies:
                        sound.play("emp")
                        emp_charges -= 1
                        count = len(enemies)
                        for e in enemies:
                            lasers.append(LaserBeam(CORE_POS, (e.x, e.y), NEON_PURPLE, 0.28))
                            spawn_explosion(e.x, e.y, NEON_PURPLE, 18)
                            score += e.points(10)
                        enemies.clear()
                        target_enemy = None
                        shake_timer = 0.25
                        set_feedback(f"EMP QUÉT SẠCH {count} QUÁI!", NEON_PURPLE, 1.6)
                        spawn_enemy()
                        select_nearest_target()
                    elif event.key == pygame.K_F1:
                        use_hint()
                    elif event.key == pygame.K_BACKSPACE:
                        user_input = user_input[:-1]
                    elif event.key == pygame.K_RETURN:
                        handle_submit_answer()
                    else:
                        if event.unicode.isprintable() and len(user_input) < 28:
                            user_input += event.unicode
                elif state == "PAUSE" and event.key == pygame.K_ESCAPE:
                    state = "PLAY"
                    sound.unpause_bgm()

        # --- CẬP NHẬT TRẠNG THÁI ---
        bg.update(dt)
        core.update(dt)

        if feedback_timer > 0:
            feedback_timer = max(0.0, feedback_timer - dt)

        if state == "PLAY":
            if freeze_timer > 0:
                freeze_timer = max(0.0, freeze_timer - dt)

            spawn_timer -= dt
            if spawn_timer <= 0 and len(enemies) < max_enemies_for_wave():
                spawn_enemy()
                select_nearest_target()
                spawn_timer = max(1.3, 3.2 - wave * 0.12)

            for e in list(enemies):
                hit = e.update(dt, CORE_POS[0], CORE_POS[1], frozen=(freeze_timer > 0))
                if hit:
                    sound.play("hit")
                    spawn_explosion(CORE_POS[0] + 40, CORE_POS[1], NEON_RED, 28)
                    enemies.remove(e)
                    if session_id is not None:
                        db.record_wrong_word(session_id, e.word_id, "(bỏ lỡ)")
                    if shield_active:
                        shield_active = False
                        set_feedback("KHIÊN ĐÃ CHẶN SÁT THƯƠNG!", NEON_GREEN, 1.5)
                    else:
                        hp -= e.damage
                        damage_flash = 0.4
                        combo = 0
                        shake_timer = 0.22
                        set_feedback(f"-{e.damage} HP! Đáp án: {e.en_display}", NEON_RED, 1.7)
                    if hp <= 0:
                        hp = 0
                        trigger_gameover()
                        break
                    if not enemies:
                        spawn_enemy()
                    select_nearest_target()

            lasers = [l for l in lasers if l.update(dt)]
            particles = [p for p in particles if p.update(dt)]
            if shake_timer > 0:
                shake_timer -= dt
            damage_flash = max(0.0, damage_flash - dt)

        # --- VẼ MÀN HÌNH ---
        bg.draw(screen)

        if state == "MENU":
            title = font_xl.render("WORD DEFENSE", True, NEON_CYAN)
            sub = font_md.render("VỪA CHƠI VỪA HỌC TỪ VỰNG TIẾNG ANH", True, NEON_PURPLE)
            draw_glass_panel(screen, (WIDTH // 2 - 300, 115, 600, 125), radius=30, border=NEON_ORANGE, width=5)
            x = WIDTH // 2 - font_xl.size("WORD DEFENSE")[0] // 2
            for i, ch in enumerate("WORD DEFENSE"):
                hop = abs(pygame.math.Vector2(0, 8).rotate(pygame.time.get_ticks() / 5 + i * 25).y)
                img = font_xl.render(ch, True, bg.COLORS[i % 6])
                screen.blit(img, (x, 130 - hop))
                x += font_xl.size(ch)[0]
            screen.blit(sub, (WIDTH // 2 - sub.get_width() // 2, 200))

            info = font_sm.render(f"Chủ đề: {topic}   |   Độ khó: {difficulty}   |   High Score: {highscore}", True, INK)
            draw_glass_panel(screen, (WIDTH // 2 - info.get_width() // 2 - 26, 250, info.get_width() + 52, 42), border=NEON_BLUE, radius=20)
            screen.blit(info, (WIDTH // 2 - info.get_width() // 2, 259))

            btn_start.draw(screen, font_md, mouse_pos)
            btn_topic.draw(screen, font_sm, mouse_pos)
            btn_tut.draw(screen, font_sm, mouse_pos)
            btn_board.draw(screen, font_sm, mouse_pos)

            if feedback_timer > 0:
                fb = font_sm.render(feedback_text, True, feedback_color)
                draw_glass_panel(screen, (WIDTH // 2 - fb.get_width() // 2 - 20, 600, fb.get_width() + 40, 38), border=feedback_color, radius=18)
                screen.blit(fb, (WIDTH // 2 - fb.get_width() // 2, 608))

        elif state == "TOPIC":
            t = font_lg.render("CHỌN CHỦ ĐỀ & ĐỘ KHÓ", True, NEON_CYAN)
            screen.blit(t, (WIDTH // 2 - t.get_width() // 2, 105))
            l1 = font_sm.render("Chủ đề từ vựng (từ SQLite):", True, INK)
            screen.blit(l1, (180, 185))

            wrong_cnt = db.count_all_wrong_words()
            topic_btns["Review"].text = f"ÔN TỪ SAI ({wrong_cnt} TỪ)"

            for name, b in topic_btns.items():
                b.draw(screen, font_sm, mouse_pos, selected=(topic == name))

            l2 = font_sm.render("Mức độ thử thách:", True, INK)
            screen.blit(l2, (235, 395))
            for name, b in diff_btns.items():
                b.draw(screen, font_sm, mouse_pos, selected=(difficulty == name))

            btn_back_menu.draw(screen, font_sm, mouse_pos)

        elif state == "TUTORIAL":
            t = font_lg.render("HƯỚNG DẪN CHƠI", True, NEON_CYAN)
            screen.blit(t, (WIDTH // 2 - t.get_width() // 2, 75))
            draw_glass_panel(screen, (65, 150, WIDTH - 130, 420), border=NEON_BLUE, radius=16)
            lines = [
                ("1. MỤC TIÊU:", "Gõ nghĩa tiếng Anh của quái bị khóa (viền vàng) rồi nhấn Enter.", NEON_GREEN),
                ("2. ĐỔI MỤC TIÊU:", "Tự động khóa quái gần căn cứ nhất, hoặc nhấn TAB / click chuột để đổi.", NEON_CYAN),
                ("3. COMBO & ĐIỂM:", "Combo 5+ nhân x1.5, 10+ nhân x2.0, 15+ nhân x2.5.", NEON_YELLOW),
                ("4. KỸ NĂNG:", "Combo 5 tặng FREEZE [phím 1] • Combo 10 tặng EMP [phím 2] + SHIELD.", NEON_PURPLE),
                ("5. GỢI Ý:", "F1 hoặc nút GỢI Ý: mở thêm 1 chữ, điểm thưởng giảm dần (Hard khóa).", NEON_ORANGE),
                ("6. TỪ ĐỒNG NGHĨA:", "Hỗ trợ nhiều đáp án đúng (ví dụ 'lợn' -> pig / pork).", INK),
                ("7. ÔN TẬP:", "Mọi từ làm sai được lưu vào SQLite để ôn lại sau màn Game Over.", INK),
            ]
            y = 185
            for head, desc, col in lines:
                screen.blit(font_sm.render(head, True, col), (105, y))
                screen.blit(font_xs.render(desc, True, INK), (295, y + 3))
                y += 50
            btn_back_menu.draw(screen, font_sm, mouse_pos)

        elif state == "LEADERBOARD":
            t = font_lg.render("BẢNG XẾP HẠNG (SQLITE)", True, NEON_PURPLE)
            screen.blit(t, (WIDTH // 2 - t.get_width() // 2, 75))
            draw_glass_panel(screen, (90, 155, WIDTH - 180, 415), border=NEON_PURPLE, radius=16)
            headers = [("HẠNG", 125), ("CHỦ ĐỀ", 215), ("ĐỘ KHÓ", 350), ("ĐIỂM", 465), ("WAVE", 555), ("COMBO", 640), ("THỜI GIAN", 740)]
            for h, hx in headers:
                screen.blit(font_xs.render(h, True, NEON_CYAN), (hx, 185))
            pygame.draw.line(screen, NEON_BLUE, (120, 215), (WIDTH - 120, 215), 2)

            rows = db.get_top_sessions(7)
            if not rows:
                empty = font_sm.render("Chưa có dữ liệu trận đấu. Hãy chơi một ván!", True, INK)
                screen.blit(empty, (WIDTH // 2 - empty.get_width() // 2, 340))
            else:
                for idx, r in enumerate(rows):
                    ry = 232 + idx * 44
                    vals = [
                        f"#{idx + 1}",
                        r["topic_name"],
                        r["difficulty"],
                        str(r["score"]),
                        str(r["wave_reached"]),
                        str(r["best_combo"]),
                        r["played_at"],
                    ]
                    for val, (_, hx) in zip(vals, headers):
                        screen.blit(font_xs.render(val, True, NEON_YELLOW if idx == 0 else INK), (hx, ry))
            btn_back_menu.draw(screen, font_sm, mouse_pos)

        elif state in ("PLAY", "PAUSE"):
            ox = random.randint(-5, 5) if shake_timer > 0 else 0
            oy = random.randint(-5, 5) if shake_timer > 0 else 0
            core.draw(screen, hp, max_hp, shield_active=shield_active)
            for l in lasers:
                l.draw(screen)
            for e in enemies:
                e.draw(screen, font_sm, is_target=(e is target_enemy), frozen=(freeze_timer > 0))
            for p in particles:
                p.draw(screen)

            if damage_flash > 0:
                red = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                red.fill((255, 30, 60, int(damage_flash * 250)))
                screen.blit(red, (0, 0))
            if freeze_timer > 0:
                pygame.draw.rect(screen, NEON_CYAN, (0, 66, WIDTH, HEIGHT - 66), 8)

            draw_hud()

            hint_label = "[F1] KHÓA" if difficulty == "Hard" else "[F1] GỢI Ý"
            skill_text = f"[1] FREEZE: {freeze_charges}   |   [2] EMP: {emp_charges}   |   {hint_label}   |   [F2] ÂM THANH"
            screen.blit(font_xs.render(skill_text, True, NEON_CYAN), (26 + ox, HEIGHT - 108 + oy))
            btn_hint.draw(screen, font_sm, mouse_pos)

            box = pygame.Rect(WIDTH // 2 - 255 + ox, HEIGHT - 76 + oy, 510, 52)
            draw_glass_panel(screen, box, (255, 255, 255, 240), NEON_CYAN if not freeze_timer else NEON_BLUE, 2, 12)
            txt = font_md.render(user_input + "|", True, INK)
            screen.blit(txt, (box.x + 18, box.y + 10))

            if feedback_timer > 0:
                fb = font_sm.render(feedback_text, True, feedback_color)
                draw_glass_panel(screen, (WIDTH // 2 - fb.get_width() // 2 - 20, 84, fb.get_width() + 40, 38), border=feedback_color, radius=18)
                screen.blit(fb, (WIDTH // 2 - fb.get_width() // 2, 92))

            if state == "PAUSE":
                overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                overlay.fill((5, 8, 16, 170))
                screen.blit(overlay, (0, 0))
                draw_glass_panel(screen, (WIDTH // 2 - 200, 210, 400, 285), border=NEON_YELLOW, radius=16)
                pt = font_lg.render("TẠM DỪNG", True, NEON_YELLOW)
                screen.blit(pt, (WIDTH // 2 - pt.get_width() // 2, 245))
                btn_resume.draw(screen, font_sm, mouse_pos)
                btn_pause_menu.draw(screen, font_sm, mouse_pos)

        elif state == "GAMEOVER":
            t = font_xl.render("CỐ LÊN, THỬ LẠI NHÉ!", True, NEON_RED)
            screen.blit(t, (WIDTH // 2 - t.get_width() // 2, 105))
            draw_glass_panel(screen, (WIDTH // 2 - 260, 200, 520, 300), border=NEON_RED, radius=16)
            summary = [
                (f"SCORE: {score}", NEON_YELLOW),
                (f"WAVE REACHED: {wave}", NEON_ORANGE),
                (f"BEST COMBO: {best_combo}", NEON_CYAN),
                (f"HIGH SCORE: {highscore}", NEON_GREEN),
                (f"TỪ CẦN ÔN LẠI: {len(db.get_session_wrong_words(session_id)) if session_id else 0}", INK),
            ]
            for i, (s, col) in enumerate(summary):
                lbl = font_md.render(s, True, col)
                screen.blit(lbl, (WIDTH // 2 - lbl.get_width() // 2, 232 + i * 50))
            btn_retry.draw(screen, font_sm, mouse_pos)
            btn_review.draw(screen, font_sm, mouse_pos)
            btn_gov_menu.draw(screen, font_sm, mouse_pos)

        elif state == "REVIEW":
            t = font_lg.render("ÔN TẬP TỪ ĐÃ SAI", True, NEON_YELLOW)
            screen.blit(t, (WIDTH // 2 - t.get_width() // 2, 65))
            draw_glass_panel(screen, (95, 135, WIDTH - 190, 445), border=NEON_YELLOW, radius=16)
            wrongs = db.get_session_wrong_words(session_id) if session_id else []
            if not wrongs:
                ok = font_md.render("Tuyệt vời! Bạn không làm sai từ nào trong ván vừa rồi.", True, NEON_GREEN)
                screen.blit(ok, (WIDTH // 2 - ok.get_width() // 2, 330))
            else:
                total_pages = max(1, (len(wrongs) + REVIEW_PER_PAGE - 1) // REVIEW_PER_PAGE)
                review_page = min(review_page, total_pages - 1)
                start_i = review_page * REVIEW_PER_PAGE
                page_items = wrongs[start_i : start_i + REVIEW_PER_PAGE]

                screen.blit(font_xs.render("NGHĨA TIẾNG VIỆT", True, NEON_CYAN), (130, 165))
                screen.blit(font_xs.render("ĐÁP ÁN ĐÚNG", True, NEON_GREEN), (410, 165))
                screen.blit(font_xs.render("BẠN ĐÃ GÕ", True, NEON_RED), (680, 165))
                page_lbl = font_xs.render(f"Trang {review_page + 1}/{total_pages}", True, INK)
                screen.blit(page_lbl, (WIDTH - 220, 165))
                pygame.draw.line(screen, NEON_BLUE, (125, 195), (WIDTH - 125, 195), 2)

                for idx, w in enumerate(page_items):
                    ry = 212 + idx * 38
                    screen.blit(font_xs.render(w["vn_meaning"], True, INK), (130, ry))
                    screen.blit(font_xs.render(w["answers"], True, NEON_GREEN), (410, ry))
                    screen.blit(font_xs.render(w["user_answer"] or "-", True, NEON_RED), (680, ry))

                if review_page > 0:
                    btn_prev_page.draw(screen, font_sm, mouse_pos)
                if review_page < total_pages - 1:
                    btn_next_page.draw(screen, font_sm, mouse_pos)

            btn_back_menu.draw(screen, font_sm, mouse_pos)

        pygame.display.flip()

    db.close()
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
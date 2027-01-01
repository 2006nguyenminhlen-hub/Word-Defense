import math
import os
import random
import unicodedata
import pygame

# Bảng màu Cyberpunk Neon
BG_DARK = (7, 11, 22)
GRID_COLOR = (20, 42, 74)
LANE_COLOR = (16, 36, 66)
WHITE = (240, 245, 255)
INK = (35, 40, 75)
NEON_CYAN = (0, 145, 200)
NEON_BLUE = (45, 105, 235)
NEON_PURPLE = (145, 70, 220)
NEON_GREEN = (20, 160, 80)
NEON_YELLOW = (225, 140, 0)
NEON_ORANGE = (240, 100, 30)
NEON_RED = (225, 45, 85)

# Thư mục chứa ảnh sprite PNG & icon từ vựng
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
ICON_DIR = os.path.join(BASE_DIR, "icons")

_IMAGE_CACHE = {}
_ICON_CACHE = {}


def load_sprite(filename, size=None):
    """Nạp ảnh PNG từ thư mục assets/ với bộ nhớ đệm. Trả về None nếu không có file."""
    key = (filename, size)
    if key in _IMAGE_CACHE:
        return _IMAGE_CACHE[key]

    path = os.path.join(ASSETS_DIR, filename)
    img = None
    if os.path.exists(path):
        try:
            loaded = pygame.image.load(path).convert_alpha()
            if size is not None:
                loaded = pygame.transform.smoothscale(loaded, size)
            img = loaded
        except pygame.error:
            img = None
    _IMAGE_CACHE[key] = img
    return img


def get_icon(word, size):
    """Tìm ảnh icon khớp với từ vựng tiếng Việt trong thư mục icons/."""
    key = (word, size)
    if key not in _ICON_CACHE:
        _ICON_CACHE[key] = None
        if not word:
            return None

        # Chuẩn hóa Unicode NFC để khớp tên file tiếng Việt trên Windows/macOS/Linux
        clean_name = unicodedata.normalize("NFC", word.strip().lower())

        for ext in (".png", ".jpg", ".webp"):
            path = os.path.join(ICON_DIR, clean_name + ext)
            if os.path.isfile(path):
                try:
                    img = pygame.image.load(path).convert_alpha()
                    _ICON_CACHE[key] = pygame.transform.smoothscale(img, (size, size))
                except pygame.error:
                    pass
                break
    return _ICON_CACHE[key]


# [MỚI] Hàm tạo chuỗi gợi ý chữ cái (ẩn ~2/3 thành dấu gạch dưới _)
def make_hint(word):
    spots = [i for i, ch in enumerate(word) if ch.isalpha()]
    keep = set(random.sample(spots, max(1, len(spots) // 3))) if spots else set()
    return keep


_GLOW_CACHE = {}


def draw_glow(surface, pos, radius, color, strength=90):
    """Quầng sáng cộng màu (additive), có bộ nhớ đệm."""
    key = (radius, color, strength)
    g = _GLOW_CACHE.get(key)
    if g is None:
        g = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        for r in range(radius, 0, -2):
            alpha = int((1 - r / radius) ** 1.2 * strength)
            pygame.draw.circle(g, (*color, alpha), (radius, radius), r)
        _GLOW_CACHE[key] = g
    surface.blit(g, (int(pos[0]) - radius, int(pos[1]) - radius))


class Shockwave:
    def __init__(self, x, y, color):
        self.pos, self.color, self.life = (int(x), int(y)), color, 0.45

    def update(self, dt):
        self.life -= dt
        return self.life > 0

    def draw(self, surface):
        k = max(0.0, self.life / 0.45)
        pygame.draw.circle(surface, self.color, self.pos, int(20 + 70 * (1 - k)), max(1, int(6 * k)))


class FloatText:
    def __init__(self, x, y, image):
        self.x, self.y, self.image, self.life = x, y, image, 0.9

    def update(self, dt):
        self.life -= dt
        self.y -= 55 * dt
        return self.life > 0

    def draw(self, surface):
        self.image.set_alpha(int(255 * max(0.0, min(1.0, self.life * 2))))
        surface.blit(self.image, self.image.get_rect(center=(int(self.x), int(self.y))))


def draw_glass_panel(surface, rect, fill=(255, 255, 255, 232), border=NEON_CYAN, width=2, radius=12):
    """Vẽ khung kính mờ (Glassmorphism) kèm viền neon."""
    r = pygame.Rect(rect)
    panel = pygame.Surface((r.width, r.height), pygame.SRCALPHA)
    pygame.draw.rect(panel, fill, panel.get_rect(), border_radius=radius)
    surface.blit(panel, r.topleft)
    pygame.draw.rect(surface, border, r, width=width, border_radius=radius)


class NeonButton:
    """Nút bấm phong cách Cyberpunk có hiệu ứng hover và chọn."""

    def __init__(self, rect, text, color=NEON_CYAN):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.color = color

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)

    def draw(self, surface, font, mouse_pos, selected=False):
        hover = self.rect.collidepoint(mouse_pos)
        r = self.rect.move(0, -3 if hover else 0)
        dark = [int(c * 0.65) for c in self.color]
        light = [min(255, c + 35) for c in self.color]
        pygame.draw.rect(surface, dark, self.rect.move(0, 5), border_radius=18)
        pygame.draw.rect(surface, light if hover or selected else self.color, r, border_radius=18)
        pygame.draw.rect(surface, INK if selected else WHITE, r, 5 if selected else 3, border_radius=18)
        lbl = font.render(self.text, True, WHITE)
        shadow = font.render(self.text, True, dark)
        pos = lbl.get_rect(center=r.center)
        surface.blit(shadow, pos.move(1, 2))
        surface.blit(lbl, pos)


class BackgroundGrid:
    """Nền lớp học ngoài trời: bầu trời, cầu vồng, mây, đồi cỏ và chữ cái bay."""

    COLORS = (NEON_RED, NEON_ORANGE, NEON_YELLOW, NEON_GREEN, NEON_CYAN, NEON_PURPLE)

    def __init__(self, width, height):
        self.width, self.height = width, height
        self.time = 0.0
        self.sky = None
        self.letters = None

    def _make_sky(self):
        w, h = self.width, self.height
        sky = pygame.Surface((w, h))
        for y in range(h):
            k = y / h
            pygame.draw.line(sky, (int(150 + 105 * k), int(215 + 33 * k), int(255 - 40 * k)), (0, y), (w, y))
        for i, col in enumerate(((255, 120, 130), (255, 175, 90), (255, 225, 100), (140, 220, 130), (120, 190, 255), (190, 150, 240))):
            pygame.draw.circle(sky, col, (w // 2, h + 120), 620 - i * 18, 18)
        pygame.draw.ellipse(sky, (150, 220, 110), (-250, h - 150, 900, 360))
        pygame.draw.ellipse(sky, (110, 200, 100), (380, h - 120, 950, 340))
        rng = random.Random(3)
        for _ in range(55):  # hoa trên cỏ
            p = (rng.randrange(w), rng.randrange(h - 60, h - 5))
            pygame.draw.circle(sky, rng.choice(self.COLORS), p, 5)
            pygame.draw.circle(sky, (255, 250, 170), p, 2)
        return sky

    def update(self, dt):
        self.time += dt

    def draw(self, surface):
        if self.sky is None:
            self.sky = self._make_sky()
            font = pygame.font.Font(None, 54)
            self.letters = [font.render(c, True, self.COLORS[i % 6]) for i, c in enumerate("ABCDEFGH123")]
            for img in self.letters:
                img.set_alpha(95)
        surface.blit(self.sky, (0, 0))
        t, w = self.time, self.width
        sun = (900, 130)
        draw_glow(surface, sun, 95, (255, 220, 60), 200)
        for i in range(12):
            a = t * 0.4 + i * math.pi / 6
            d = pygame.math.Vector2(math.cos(a), math.sin(a))
            pygame.draw.line(surface, (255, 195, 30), d * 46 + sun, d * 62 + sun, 5)
        pygame.draw.circle(surface, (255, 210, 40), sun, 38)
        for i, (x, y) in enumerate(((100, 110), (430, 90), (700, 210), (260, 600))):
            cx = int((x + t * (12 + i * 4)) % (w + 200)) - 100
            for dx, dy, r in ((0, 0, 30), (32, -14, 36), (68, 0, 28), (34, 10, 30)):
                pygame.draw.circle(surface, (255, 255, 255), (cx + dx, y + dy), r)
        for i, img in enumerate(self.letters):
            x = (i * 97 + 40) % w
            y = self.height - (t * (18 + i % 4 * 7) + i * 131) % self.height
            surface.blit(img, (x + math.sin(t + i) * 18, y))
        for ly, col in zip((175, 290, 405, 520), self.COLORS[::2] + (NEON_CYAN,)):
            for x in range(130, w, 34):
                pygame.draw.circle(surface, col, (x, ly), 3)


class CyberCore:
    """Căn cứ năng lượng ở bên trái, có vòng xoay radar và khiên bảo vệ."""

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.angle = 0.0

    def update(self, dt):
        self.angle = (self.angle + 42.0 * dt) % 360

    def draw(self, surface, hp, max_hp, shield_active=False):
        ratio = max(0.0, hp / max_hp)
        color = NEON_CYAN if ratio > 0.65 else NEON_YELLOW if ratio > 0.35 else NEON_RED
        cx = int(self.x)
        cy = int(self.y) + int(math.sin(math.radians(self.angle * 4)) * 2)
        skin, hair, blue = (255, 208, 170), (60, 38, 30), (45, 80, 170)
        R, C, L = pygame.draw.rect, pygame.draw.circle, pygame.draw.line

        aura = pygame.Surface((200, 200), pygame.SRCALPHA)
        C(aura, (*color, 40), (100, 100), 84)
        surface.blit(aura, (cx - 100, cy - 100))
        draw_glow(surface, (cx, cy), 120, color, int(70 + 30 * math.sin(math.radians(self.angle * 6))))
        ring = pygame.Rect(cx - 82, cy - 82, 164, 164)
        for k in range(3):
            a = math.radians(self.angle * 2) + k * 2.094
            pygame.draw.arc(surface, color, ring, a, a + 1.1, 4)
            a = -a * 1.4
            pygame.draw.arc(surface, NEON_PURPLE, ring.inflate(20, 20), a, a + 0.5, 2)

        R(surface, (230, 70, 80), (cx - 40, cy - 6, 26, 46), border_radius=10)  # ba lô
        for dx in (-17, 4):
            R(surface, blue, (cx + dx, cy + 38, 13, 30), border_radius=4)  # chân
            R(surface, INK, (cx + dx - 1, cy + 64, 18, 9), border_radius=4)  # giày
        R(surface, WHITE, (cx - 22, cy - 8, 44, 50), border_radius=12)  # áo trắng
        pygame.draw.polygon(
            surface,
            (220, 40, 60),
            [
                (cx - 9, cy - 8),
                (cx + 9, cy - 8),
                (cx + 3, cy + 2),
                (cx + 8, cy + 22),
                (cx, cy + 14),
                (cx - 6, cy + 20),
                (cx - 3, cy + 2),
            ],
        )
        L(surface, skin, (cx - 20, cy + 4), (cx - 30, cy + 28), 9)
        L(surface, skin, (cx + 20, cy + 4), (cx + 38, cy + 14), 9)
        R(surface, NEON_BLUE, (cx + 30, cy + 2, 24, 30), border_radius=3)  # sách
        R(surface, WHITE, (cx + 34, cy + 8, 16, 4))

        C(surface, hair, (cx, cy - 34), 29)
        C(surface, skin, (cx, cy - 30), 25)
        pygame.draw.polygon(
            surface,
            hair,
            [
                (cx - 26, cy - 36),
                (cx - 16, cy - 57),
                (cx + 14, cy - 58),
                (cx + 27, cy - 38),
                (cx + 6, cy - 46),
                (cx - 4, cy - 38),
                (cx - 10, cy - 47),
            ],
        )
        for dx in (-9, 9):
            C(surface, INK, (cx + dx, cy - 30), 4)
            C(surface, WHITE, (cx + dx + 1, cy - 31), 1)
            C(surface, (255, 150, 150), (cx + dx * 2, cy - 21), 4)
        if ratio > 0.35:
            pygame.draw.arc(surface, INK, (cx - 8, cy - 27, 16, 13), math.pi, 2 * math.pi, 2)
        else:
            pygame.draw.arc(surface, INK, (cx - 8, cy - 17, 16, 12), 0, math.pi, 2)

        if shield_active:
            C(surface, NEON_GREEN, (cx, int(self.y)), 84, 3)


class Enemy:
    """Quái vật dữ liệu: hỗ trợ ảnh icon theo từ vựng hoặc PNG theo độ khó + khung từ vựng neon + gợi ý kí tự."""

    def __init__(self, word_data, wave, lane_y, screen_w, difficulty="Normal"):
        self.word_id = word_data["id"]
        self.vn_meaning = word_data["vn"]
        syns = [s.strip().lower() for s in word_data.get("synonyms", []) if s and s.strip()]
        self.synonyms = set(syns)
        self.en_display = word_data.get("en") or (syns[0] if syns else "")
        if self.en_display:
            self.synonyms.add(self.en_display.strip().lower())

        self.revealed = make_hint(self.en_display)
        self.new_letter = None
        self.hidden_start = sum(c.isalpha() for c in self.en_display) - len(self.revealed)
        self.flash = 0.0
        self.age = 0.0

        self.x = float(screen_w + random.randint(20, 70))
        self.y = float(lane_y)
        self.bob_phase = random.uniform(0, math.pi * 2)

        # Phân loại quái theo wave & độ khó
        diff_mult = {"Easy": 0.78, "Normal": 1.0, "Hard": 1.28}.get(difficulty, 1.0)
        if wave >= 10 and random.random() < 0.25:
            self.kind = "boss"
            self.sprite_file = "enemy_boss.png"
            self.color = NEON_PURPLE
            self.radius = 28
            self.damage = 25
            base_speed = 38 + wave * 1.6
        elif len(self.en_display) >= 8:
            self.kind = "hard"
            self.sprite_file = "enemy_hard.png"
            self.color = NEON_RED
            self.radius = 24
            self.damage = 18
            base_speed = 46 + wave * 2.0
        elif len(self.en_display) >= 5:
            self.kind = "med"
            self.sprite_file = "enemy_med.png"
            self.color = NEON_ORANGE
            self.radius = 22
            self.damage = 14
            base_speed = 54 + wave * 2.2
        else:
            self.kind = "easy"
            self.sprite_file = "enemy_easy.png"
            self.color = NEON_GREEN
            self.radius = 20
            self.damage = 10
            base_speed = 62 + wave * 2.5

        self.speed = base_speed * diff_mult
        sz = self.radius * 2 + 12
        self.sprite = get_icon(self.vn_meaning, sz) or load_sprite(self.sprite_file, (sz, sz))

    def points(self, full):
        """Điểm thưởng giảm dần theo số chữ đã gợi ý; hiện hết chữ thì 0 điểm."""
        if not self.hidden_start:
            return int(full)
        hidden = sum(c.isalpha() for c in self.en_display) - len(self.revealed)
        return int(full * hidden / self.hidden_start)

    def reveal_letter(self):
        """Mở thêm 1 chữ cái, ưu tiên chữ khác các chữ đã hiện."""
        word = self.en_display
        hidden = [i for i, c in enumerate(word) if c.isalpha() and i not in self.revealed]
        if not hidden:
            return None
        shown = {word[i].lower() for i in self.revealed}
        i = random.choice([j for j in hidden if word[j].lower() not in shown] or hidden)
        self.revealed.add(i)
        self.new_letter, self.flash = i, 1.5
        return word[i]

    def _draw_monster(self, surface, y, color):
        x, r, t = int(self.x), self.radius, self.bob_phase
        for i in range(1, 4):  # vệt đuôi
            pygame.draw.circle(surface, color, (x + r + i * 11, int(y + math.sin(t * 2 + i) * 4)), 6 - i)
        for s in (-1, 1):  # sừng / râu
            tip = (x + s * r, int(y - r - 6 + math.sin(t * 2 + s) * 3))
            pygame.draw.line(surface, color, (x + s * r // 2, int(y - r // 2)), tip, 4)
            pygame.draw.circle(surface, WHITE, tip, 3)
        body = pygame.Rect(0, 0, r * 2 + int(math.sin(t * 2) * 3), r * 2 - int(math.sin(t * 2) * 3))
        body.center = (x, int(y))
        pygame.draw.ellipse(surface, color, body)
        pygame.draw.ellipse(surface, WHITE, body, 2)
        for s in (-1, 1):
            eye = (x + s * r // 3 - 2, int(y) - r // 5)
            pygame.draw.circle(surface, WHITE, eye, r // 4 + 1)
            pygame.draw.circle(surface, INK, (eye[0] - 2, eye[1] + 1), r // 7 + 1)
            pygame.draw.line(surface, INK, (eye[0] + s * 7, eye[1] - 10), (eye[0] - s * 5, eye[1] - 5), 3)
        mouth = pygame.Rect(x - r // 2, int(y) + r // 4, r, r // 3)
        pygame.draw.rect(surface, INK, mouth, border_radius=6)
        for tx in range(mouth.x + 3, mouth.right - 5, 8):
            pygame.draw.polygon(surface, WHITE, [(tx, mouth.y), (tx + 6, mouth.y), (tx + 3, mouth.y + 5)])

    def contains_point(self, pos):
        dx = pos[0] - self.x
        dy = pos[1] - self.y
        return dx * dx + dy * dy <= (self.radius + 14) ** 2

    def update(self, dt, target_x, target_y, frozen=False):
        spd = self.speed * (0.2 if frozen else 1.0)
        self.x -= spd * dt
        self.bob_phase += dt * 4.5
        self.age += dt
        self.flash = max(0.0, self.flash - dt)
        return self.x <= target_x + 48

    def draw(self, surface, font, is_target=False, frozen=False):
        bob_y = self.y + math.sin(self.bob_phase) * 3.0
        draw_color = NEON_CYAN if frozen else self.color

        draw_glow(surface, (self.x, bob_y), self.radius * 2 + 8, draw_color, 120 if is_target else 80)
        if self.age < 0.5:  # vòng xuất hiện
            pygame.draw.circle(surface, draw_color, (int(self.x), int(bob_y)), int(70 - self.age * 90), 2)
        if is_target:
            box = pygame.Rect(0, 0, self.radius * 2 + 30, self.radius * 2 + 30)
            box.center = (int(self.x), int(bob_y))
            for k in range(4):
                a = self.age * 3 + k * math.pi / 2
                pygame.draw.arc(surface, NEON_PURPLE, box.inflate(8, 8), a, a + 0.6, 3)
        # Vòng khóa mục tiêu (vector)
        if is_target:
            pygame.draw.circle(surface, NEON_YELLOW, (int(self.x), int(bob_y)), self.radius + 10, 2)
            for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                cx = int(self.x + dx * (self.radius + 11))
                cy = int(bob_y + dy * (self.radius + 11))
                pygame.draw.circle(surface, NEON_YELLOW, (cx, cy), 3)

        if self.sprite:
            surface.blit(
                self.sprite,
                (int(self.x) - self.sprite.get_width() // 2, int(bob_y) - self.sprite.get_height() // 2),
            )
            if frozen:
                ice = pygame.Surface(self.sprite.get_size(), pygame.SRCALPHA)
                ice.fill((0, 220, 255, 70))
                surface.blit(
                    ice,
                    (int(self.x) - ice.get_width() // 2, int(bob_y) - ice.get_height() // 2),
                )
        else:
            self._draw_monster(surface, bob_y, draw_color)

        border_col = NEON_YELLOW if is_target else draw_color

        # Bong bóng chữ tiếng Việt phía trên quái
        lbl = font.render(self.vn_meaning, True, INK)
        bw = lbl.get_width() + 18
        bh = lbl.get_height() + 8
        bx = int(self.x - bw // 2)
        by = int(bob_y - self.radius - bh - 12)
        draw_glass_panel(surface, (bx, by, bw, bh), (255, 255, 255, 245), border_col, 3, radius=8)
        surface.blit(lbl, (bx + 9, by + 4))

        # Ô chữ cái phía dưới quái
        word = self.en_display
        left = int(self.x) - len(word) * 21 // 2
        top = int(bob_y + self.radius + 12)
        for i, ch in enumerate(word):
            if ch == " ":
                continue
            cell = pygame.Rect(left + i * 21, top, 19, 26)
            new = i == self.new_letter and self.flash > 0
            if new:
                draw_glow(surface, cell.center, 28, NEON_YELLOW, 200)
            pygame.draw.rect(surface, (255, 220, 60) if new else (255, 255, 255), cell, border_radius=5)
            pygame.draw.rect(surface, border_col, cell, 2, border_radius=5)
            if i in self.revealed or not ch.isalpha():
                t = font.render(ch, True, INK)
                surface.blit(t, t.get_rect(center=cell.center))


class LaserBeam:
    """Tia laser bắn từ Cyber Core tới quái (vector phát sáng)."""

    def __init__(self, start, end, color=NEON_CYAN, duration=0.18):
        self.start = start
        self.end = end
        self.color = color
        self.life = duration
        self.max_life = duration

    def update(self, dt):
        self.life -= dt
        return self.life > 0

    def draw(self, surface):
        ratio = max(0.0, self.life / self.max_life)
        w = max(2, int(7 * ratio))
        draw_glow(surface, self.end, 60, self.color, 200)
        draw_glow(surface, self.start, 36, self.color, 180)
        pygame.draw.line(surface, self.color, self.start, self.end, w + 4)
        pygame.draw.line(surface, WHITE, self.start, self.end, max(1, w // 2))


class Particle:
    """Hạt nổ neon khi tiêu diệt quái."""

    def __init__(self, x, y, color):
        ang = random.uniform(0, math.pi * 2)
        spd = random.uniform(60, 240)
        self.x = float(x)
        self.y = float(y)
        self.vx = math.cos(ang) * spd
        self.vy = math.sin(ang) * spd
        self.color = color
        self.life = random.uniform(0.25, 0.55)
        self.max_life = self.life
        self.size = random.randint(2, 5)

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vx *= 0.94
        self.vy *= 0.94
        self.life -= dt
        return self.life > 0

    def draw(self, surface):
        r = max(1, int(self.size * (self.life / self.max_life)))
        draw_glow(surface, (self.x, self.y), r * 4, self.color, 150)
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), r)
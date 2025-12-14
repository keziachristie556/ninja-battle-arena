import pygame
import random
import math

pygame.init()

WIDTH, HEIGHT = 1280, 720
FPS = 60

# Warna
BLACK = (10, 10, 20)
WHITE = (255, 255, 255)
DARK_BLUE = (30, 40, 80)
GOLD = (255, 215, 0)
RED = (255, 69, 58)
GREEN = (52, 199, 89)
BLUE = (10, 132, 255)
PURPLE = (191, 90, 242)
ORANGE = (255, 159, 10)
CYAN = (50, 173, 230)
YELLOW = (255, 214, 10)
GRAY = (100, 100, 100)
SKIN = (255, 220, 177)

class Ninja:
    """Base class - Encapsulation & Inheritance"""
    def __init__(self, x, y, color, name):
        # Atribut posisi dan visual
        self.x = x
        self.y = y
        self.color = color
        self.name = name
        
        # Atribut stats (encapsulated)
        self.hp = 100
        self.max_hp = 100
        self.chakra = 100
        self.max_chakra = 100
        self.attack = 10
        self.speed = 5
        
        # Atribut state
        self.dir = 1
        self.attacking = False
        self.atk_frame = 0
        self.jump_vel = 0
        self.jumping = False
        self.ground = y
        
    def move(self, dx):
        self.x += dx * self.speed
        if dx > 0:
            self.dir = 1
        elif dx < 0:
            self.dir = -1
        self.x = max(50, min(WIDTH - 50, self.x))
    
    def jump(self):
        if not self.jumping:
            self.jumping = True
            self.jump_vel = -15
    
    def update(self):
        if self.jumping:
            self.y += self.jump_vel
            self.jump_vel += 0.8
            if self.y >= self.ground:
                self.y = self.ground
                self.jumping = False
                self.jump_vel = 0
        
        if self.attacking:
            self.atk_frame += 1
            if self.atk_frame > 15:
                self.attacking = False
                self.atk_frame = 0
    
    def do_attack(self):
        self.attacking = True
        self.atk_frame = 0
        if self.chakra >= 10:
            self.chakra -= 10
            return self.attack
        return 0
    
    def special(self):
        """Polymorphism"""
        if self.chakra >= 30:
            self.chakra -= 30
            self.attacking = True
            return self.attack * 2
        return 0
    
    def restore(self):
        self.chakra = min(self.max_chakra, self.chakra + 20)
    
    def heal(self):
        self.hp = min(self.max_hp, self.hp + 30)
    
    def draw(self, screen):
        x, y = int(self.x), int(self.y)
        
        # Shadow
        pygame.draw.ellipse(screen, (0, 0, 0, 100), (x - 25, y + 50, 50, 15))
        
        # Body
        pygame.draw.circle(screen, self.color, (x, y), 30)
        pygame.draw.rect(screen, self.color, (x - 25, y, 50, 40))
        
        # Head
        pygame.draw.circle(screen, self.color, (x, y - 35), 25)
        pygame.draw.ellipse(screen, SKIN, (x - 15, y - 40, 30, 25))
        
        # Eyes
        pygame.draw.ellipse(screen, BLACK, (x - 12, y - 35, 8, 6))
        pygame.draw.ellipse(screen, BLACK, (x + 4, y - 35, 8, 6))
        
        # Headband
        pygame.draw.rect(screen, self.color, (x - 25, y - 50, 50, 8))
        
        # Arms
        if self.attacking:
            if self.dir == 1:
                pygame.draw.circle(screen, self.color, (x + 35, y + 5), 10)
            else:
                pygame.draw.circle(screen, self.color, (x - 35, y + 5), 10)
        else:
            pygame.draw.circle(screen, self.color, (x - 25, y + 10), 10)
            pygame.draw.circle(screen, self.color, (x + 25, y + 10), 10)
        
        # Legs
        leg = abs(int(math.sin(pygame.time.get_ticks() / 150) * 5))
        pygame.draw.rect(screen, self.color, (x - 15, y + 35, 12, 20 + leg))
        pygame.draw.rect(screen, self.color, (x + 3, y + 35, 12, 20 - leg))
        
        # Feet
        pygame.draw.ellipse(screen, BLACK, (x - 18, y + 50 + leg, 15, 8))
        pygame.draw.ellipse(screen, BLACK, (x + 3, y + 50 - leg, 15, 8))
        
        # Weapon saat menyerang
        if self.attacking:
            wx = x + (40 * self.dir)
            wy = y + 5
            pygame.draw.rect(screen, GRAY, (wx - 5, wy - 15, 4, 25))
            pygame.draw.rect(screen, (139, 69, 19), (wx - 6, wy + 8, 6, 10))

class FireNinja(Ninja):
    def __init__(self, x, y):
        super().__init__(x, y, RED, "🔥 Ninja Api")
        self.attack = 15
        self.max_hp = 120
        self.hp = 120
    
    def special(self):
        if self.chakra >= 30:
            self.chakra -= 30
            self.attacking = True
            return int(self.attack * 2.5)
        return 0

class LightningNinja(Ninja):
    def __init__(self, x, y):
        super().__init__(x, y, YELLOW, "⚡ Ninja Petir")
        self.attack = 12
        self.speed = 7
    
    def restore(self):
        self.chakra = min(self.max_chakra, self.chakra + 30)

class WaterNinja(Ninja):
    def __init__(self, x, y):
        super().__init__(x, y, CYAN, "💧 Ninja Air")
    
    def special(self):
        if self.chakra >= 30:
            self.chakra -= 30
            self.hp = min(self.max_hp, self.hp + 15)
            self.attacking = True
            return self.attack * 2
        return 0

class Enemy(Ninja):
    def __init__(self, x, y, level):
        colors = [PURPLE, (150, 0, 0), (80, 80, 80)]
        color = colors[min(level - 1, 2)]
        super().__init__(x, y, color, f"👹 Musuh Lv.{level}")
        self.level = level
        self.hp = 50 + (level * 30)
        self.max_hp = self.hp
        self.attack = 8 + (level * 3)
        self.ai_timer = 0
    
    def ai_move(self, target_x):
        self.ai_timer += 1
        
        if self.ai_timer % 60 == 0:
            if random.random() < 0.3:
                self.jump()
        
        if abs(self.x - target_x) > 100:
            if self.x < target_x:
                self.move(1)
            else:
                self.move(-1)
        elif random.random() < 0.02:
            self.do_attack()

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("🥷 Ninja Battle Arena")
        self.clock = pygame.time.Clock()
        self.font_l = pygame.font.Font(None, 64)
        self.font_m = pygame.font.Font(None, 42)
        self.font_s = pygame.font.Font(None, 32)
        
        self.gold = 500
        self.ninjas = []
        self.selected = None
        self.player = None
        self.enemy = None
        self.mode = "menu"
        self.log = []
        self.blog = []
        self.show_help = False
        self.missions = [
            {"name": "Misi 1", "desc": "Kalahkan Bandit", "gold": 100, "level": 1, "done": False},
            {"name": "Misi 2", "desc": "Kalahkan Shadow", "gold": 200, "level": 2, "done": False},
            {"name": "Misi 3", "desc": "Kalahkan Boss", "gold": 350, "level": 3, "done": False},
        ]
    
    def add_log(self, msg, c=WHITE):
        self.log.insert(0, (msg, c))
        if len(self.log) > 6:
            self.log.pop()
    
    def add_blog(self, msg, c=WHITE):
        self.blog.insert(0, (msg, c))
        if len(self.blog) > 4:
            self.blog.pop()
    
    def btn(self, x, y, w, h, txt, c):
        r = pygame.Rect(x, y, w, h)
        pygame.draw.rect(self.screen, c, r, border_radius=10)
        pygame.draw.rect(self.screen, WHITE, r, 3, border_radius=10)
        t = self.font_m.render(txt, True, WHITE)
        self.screen.blit(t, (x + w//2 - t.get_width()//2, y + h//2 - t.get_height()//2))
        return r
    
    def bar(self, x, y, w, cur, mx, c, lbl):
        pygame.draw.rect(self.screen, (50,50,50), (x, y, w, 25), border_radius=5)
        if mx > 0:
            bw = int(w * (cur / mx))
            pygame.draw.rect(self.screen, c, (x, y, bw, 25), border_radius=5)
        pygame.draw.rect(self.screen, WHITE, (x, y, w, 25), 2, border_radius=5)
        t = self.font_s.render(f"{lbl}: {cur}/{mx}", True, WHITE)
        self.screen.blit(t, (x + 5, y + 2))
    
    def draw_menu(self):
        for i in range(HEIGHT):
            s = int(30 + (i / HEIGHT) * 50)
            pygame.draw.line(self.screen, (s//2, s//3, s), (0, i), (WIDTH, i))
        
        t = self.font_l.render("🥷 NINJA BATTLE ARENA 🥷", True, GOLD)
        self.screen.blit(t, (WIDTH//2 - 380, 100))
        
        s = self.font_m.render("Karakter Bergerak & Battle!", True, CYAN)
        self.screen.blit(s, (WIDTH//2 - 230, 180))
        
        self.b_start = self.btn(WIDTH//2-200, 300, 400, 70, "🎮 MULAI", GREEN)
        self.b_help = self.btn(WIDTH//2-200, 390, 400, 70, "📖 KONTROL", BLUE)
        self.b_exit = self.btn(WIDTH//2-200, 480, 400, 70, "❌ KELUAR", RED)
    
    def draw_help(self):
        o = pygame.Surface((WIDTH, HEIGHT))
        o.fill(DARK_BLUE)
        o.set_alpha(250)
        self.screen.blit(o, (0, 0))
        
        t = self.font_l.render("🎮 KONTROL GAME", True, GOLD)
        self.screen.blit(t, (WIDTH//2-220, 50))
        
        help_txt = [
            "",
            "⌨️ KEYBOARD BATTLE:",
            "  • A/D atau ◀/▶ = Gerak kiri/kanan",
            "  • W atau SPACE = Lompat",
            "  • J = Serang Normal (10 chakra)",
            "  • K = Serang Special (30 chakra)",
            "  • L = Restore Chakra",
            "  • H = Heal HP ($50)",
            "  • ESC = Lari dari battle",
            "",
            "🎯 CARA MAIN:",
            "  1. Beli ninja di SHOP ($300)",
            "  2. Pilih ninja yang dibeli",
            "  3. Ambil misi dan kalahkan musuh!",
            "",
            "[SPACE = Tutup]"
        ]
        
        y = 160
        for line in help_txt:
            if line.startswith("  •") or line.startswith("  1"):
                col = CYAN
            elif line.startswith("⌨️") or line.startswith("🎯"):
                col = YELLOW
            elif line.startswith("["):
                col = GREEN
            else:
                col = WHITE
            
            tx = self.font_s.render(line, True, col)
            self.screen.blit(tx, (100, y))
            y += 35
    
    def draw_select(self):
        self.screen.fill(DARK_BLUE)
        
        t = self.font_l.render("🏠 NINJA ACADEMY", True, GOLD)
        self.screen.blit(t, (50, 20))
        
        g = self.font_m.render(f"💰 ${self.gold}", True, YELLOW)
        self.screen.blit(g, (WIDTH-200, 30))
        
        if self.ninjas:
            x = 80
            self.n_btns = []
            for n in self.ninjas:
                sel = (n == self.selected)
                r = pygame.Rect(x, 120, 280, 320)
                
                if sel:
                    pygame.draw.rect(self.screen, GOLD, r, 5, border_radius=15)
                
                pygame.draw.rect(self.screen, DARK_BLUE, r, border_radius=15)
                pygame.draw.rect(self.screen, n.color, r, 3, border_radius=15)
                
                tmp = type(n)(x + 140, 200)
                tmp.draw(self.screen)
                
                nm = self.font_s.render(n.name, True, GOLD)
                self.screen.blit(nm, (x+20, 270))
                
                self.bar(x+20, 310, 240, n.hp, n.max_hp, RED, "❤️")
                self.bar(x+20, 350, 240, n.chakra, n.max_chakra, BLUE, "🔵")
                
                bc = GREEN if not sel else GRAY
                bt = "PILIH" if not sel else "✓ AKTIF"
                b = self.btn(x+60, 390, 160, 40, bt, bc)
                self.n_btns.append((b, n))
                
                x += 320
        else:
            no = self.font_m.render("Belum punya ninja! Beli di SHOP", True, RED)
            self.screen.blit(no, (WIDTH//2-300, HEIGHT//2))
        
        self.b_mission = self.btn(50, 550, 200, 60, "⚔️ MISI", ORANGE)
        self.b_shop = self.btn(270, 550, 200, 60, "🏪 SHOP", BLUE)
        self.b_menu = self.btn(490, 550, 200, 60, "🏠 MENU", GRAY)
        
        y = 120
        for msg, col in self.log:
            tx = self.font_s.render(msg, True, col)
            self.screen.blit(tx, (WIDTH-450, y))
            y += 35
    
    def draw_mission(self):
        self.screen.fill(DARK_BLUE)
        
        t = self.font_l.render("⚔️ DAFTAR MISI", True, GOLD)
        self.screen.blit(t, (50, 20))
        
        if not self.selected:
            w = self.font_m.render("⚠️ Pilih ninja dulu!", True, RED)
            self.screen.blit(w, (WIDTH//2-200, HEIGHT//2))
        else:
            y = 120
            self.m_btns = []
            
            for m in self.missions:
                r = pygame.Rect(100, y, WIDTH-200, 100)
                
                c = GRAY if m["done"] else DARK_BLUE
                sc = GREEN if m["done"] else YELLOW
                st = "✅ SELESAI" if m["done"] else "📍 TERSEDIA"
                
                pygame.draw.rect(self.screen, c, r, border_radius=10)
                pygame.draw.rect(self.screen, ORANGE, r, 3, border_radius=10)
                
                nm = self.font_m.render(m["name"], True, GOLD)
                self.screen.blit(nm, (120, y+15))
                
                ds = self.font_s.render(m["desc"], True, WHITE)
                self.screen.blit(ds, (120, y+55))
                
                rw = self.font_s.render(f"💰 ${m['gold']}  😈 Lv.{m['level']}", True, CYAN)
                self.screen.blit(rw, (WIDTH-400, y+35))
                
                sts = self.font_s.render(st, True, sc)
                self.screen.blit(sts, (WIDTH-220, y+35))
                
                if not m["done"]:
                    b = self.btn(WIDTH-180, y+20, 120, 60, "START", RED)
                    self.m_btns.append((b, m))
                
                y += 120
        
        self.b_back = self.btn(50, HEIGHT-80, 150, 60, "◀ BACK", GRAY)
    
    def draw_battle(self):
        # BG
        for i in range(HEIGHT):
            s = int(40 + (i / HEIGHT) * 30)
            pygame.draw.line(self.screen, (s//3, s//2, s), (0, i), (WIDTH, i))
        
        # Ground
        pygame.draw.rect(self.screen, (60, 40, 20), (0, 550, WIDTH, 170))
        pygame.draw.rect(self.screen, (80, 60, 30), (0, 550, WIDTH, 10))
        
        if not self.enemy or not self.player:
            return
        
        # Update
        self.player.update()
        self.enemy.update()
        self.enemy.ai_move(self.player.x)
        
        # Check hit
        dist = abs(self.player.x - self.enemy.x)
        if self.player.attacking and dist < 80:
            if self.player.atk_frame == 5:
                d = self.player.attack
                self.enemy.hp = max(0, self.enemy.hp - d)
                self.add_blog(f"👊 Hit! DMG: {d}", GREEN)
        
        if self.enemy.attacking and dist < 80:
            if self.enemy.atk_frame == 5:
                d = self.enemy.attack
                self.player.hp = max(0, self.player.hp - d)
                self.add_blog(f"👹 Kena! DMG: {d}", RED)
        
        # Draw
        self.player.draw(self.screen)
        self.enemy.draw(self.screen)
        
        # UI
        t = self.font_l.render("⚔️ BATTLE ⚔️", True, GOLD)
        self.screen.blit(t, (WIDTH//2-150, 20))
        
        self.bar(20, 80, 300, self.player.hp, self.player.max_hp, RED, self.player.name)
        self.bar(20, 115, 300, self.player.chakra, self.player.max_chakra, BLUE, "🔵")
        
        self.bar(WIDTH-320, 80, 300, self.enemy.hp, self.enemy.max_hp, RED, self.enemy.name)
        
        # Log
        ly = HEIGHT - 180
        for msg, col in self.blog:
            tx = self.font_s.render(msg, True, col)
            sh = self.font_s.render(msg, True, BLACK)
            self.screen.blit(sh, (22, ly + 2))
            self.screen.blit(tx, (20, ly))
            ly += 35
        
        # Hint
        h = "A/D:Gerak | W:Lompat | J:ATK | K:SPECIAL | L:Chakra | H:Heal | ESC:Lari"
        ht = self.font_s.render(h, True, YELLOW)
        self.screen.blit(ht, (WIDTH//2 - 520, HEIGHT - 35))
        
        # Win/Lose
        if self.enemy.hp <= 0:
            wt = self.font_l.render("🎉 MENANG! 🎉", True, GOLD)
            self.screen.blit(wt, (WIDTH//2-180, HEIGHT//2-50))
            rt = self.font_m.render(f"+${self.cur_mission['gold']}", True, GREEN)
            self.screen.blit(rt, (WIDTH//2-80, HEIGHT//2+20))
        
        if self.player.hp <= 0:
            lt = self.font_l.render("💀 KALAH! 💀", True, RED)
            self.screen.blit(lt, (WIDTH//2-150, HEIGHT//2-50))
    
    def draw_shop(self):
        self.screen.fill(DARK_BLUE)
        
        t = self.font_l.render("🏪 NINJA SHOP", True, GOLD)
        self.screen.blit(t, (50, 20))
        
        g = self.font_m.render(f"💰 ${self.gold}", True, YELLOW)
        self.screen.blit(g, (WIDTH-200, 30))
        
        ninjas = [
            ("fire", RED, "NINJA API", 300),
            ("lightning", YELLOW, "NINJA PETIR", 300),
            ("water", CYAN, "NINJA AIR", 300)
        ]
        
        x = 220
        self.s_btns = []
        
        for ntype, col, name, price in ninjas:
            r = pygame.Rect(x, 130, 280, 420)
            pygame.draw.rect(self.screen, DARK_BLUE, r, border_radius=15)
            pygame.draw.rect(self.screen, col, r, 3, border_radius=15)
            
            if ntype == "fire":
                p = FireNinja(x + 140, 240)
            elif ntype == "lightning":
                p = LightningNinja(x + 140, 240)
            else:
                p = WaterNinja(x + 140, 240)
            p.draw(self.screen)
            
            nr = pygame.Rect(x+10, 320, 260, 50)
            pygame.draw.rect(self.screen, col, nr, border_radius=8)
            nt = self.font_m.render(name, True, WHITE)
            self.screen.blit(nt, (x+40, 333))
            
            pt = self.font_m.render(f"💰 ${price}", True, GOLD)
            self.screen.blit(pt, (x+70, 410))
            
            b = self.btn(x+40, 470, 200, 50, "🛒 BELI", GREEN)
            self.s_btns.append((b, ntype))
            
            x += 340
        
        self.b_back = self.btn(50, HEIGHT-80, 150, 60, "◀ BACK", GRAY)
    
    def start_mission(self, m):
        if not self.selected:
            return
        
        self.cur_mission = m
        
        if isinstance(self.selected, FireNinja):
            self.player = FireNinja(200, 500)
        elif isinstance(self.selected, LightningNinja):
            self.player = LightningNinja(200, 500)
        else:
            self.player = WaterNinja(200, 500)
        
        self.player.hp = self.selected.hp
        self.player.chakra = self.selected.chakra
        
        self.enemy = Enemy(WIDTH - 200, 500, m['level'])
        self.mode = "battle"
        self.blog = []
        self.add_blog(f"⚔️ Battle Start!", YELLOW)
    
    def buy_ninja(self, ntype):
        if self.gold >= 300:
            if ntype == "fire":
                n = FireNinja(0, 0)
            elif ntype == "lightning":
                n = LightningNinja(0, 0)
            else:
                n = WaterNinja(0, 0)
            
            self.gold -= 300
            self.ninjas.append(n)
            self.add_log(f"✅ Beli {n.name}!", GREEN)
        else:
            self.add_log("❌ Gold kurang!", RED)
    
    def handle_battle_keys(self):
        keys = pygame.key.get_pressed()
        
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            self.player.move(-1)
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            self.player.move(1)
        if keys[pygame.K_w] or keys[pygame.K_SPACE]:
            self.player.jump()
    
    def run(self):
        running = True
        
        while running:
            self.clock.tick(FPS)
            
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    running = False
                
                if e.type == pygame.KEYDOWN:
                    if e.key == pygame.K_SPACE and self.show_help:
                        self.show_help = False
                    
                    if self.mode == "battle" and self.player:
                        if e.key == pygame.K_j:
                            dmg = self.player.do_attack()
                            if dmg > 0:
                                self.add_blog(f"👊 Serang! Chakra-10", CYAN)
                        elif e.key == pygame.K_k:
                            dmg = self.player.special()
                            if dmg > 0:
                                self.add_blog(f"💥 SPECIAL! Chakra-30", ORANGE)
                        elif e.key == pygame.K_l:
                            self.player.restore()
                            self.add_blog(f"🔵 Restore Chakra!", BLUE)
                        elif e.key == pygame.K_h:
                            if self.gold >= 50:
                                self.gold -= 50
                                self.player.heal()
                                self.add_blog(f"❤️ Heal +30!", GREEN)
                        elif e.key == pygame.K_ESCAPE:
                            self.mode = "select"
                            self.enemy = None
                            self.player = None
                
                if e.type == pygame.MOUSEBUTTONDOWN:
                    pos = pygame.mouse.get_pos()
                    
                    if self.mode == "menu":
                        if hasattr(self, 'b_start') and self.b_start.collidepoint(pos):
                            self.mode = "select"
                        elif hasattr(self, 'b_help') and self.b_help.collidepoint(pos):
                            self.show_help = True
                        elif hasattr(self, 'b_exit') and self.b_exit.collidepoint(pos):
                            running = False
                    
                    elif self.mode == "select":
                        if hasattr(self, 'n_btns'):
                            for btn, n in self.n_btns:
                                if btn.collidepoint(pos):
                                    self.selected = n
                                    self.add_log(f"✅ {n.name}", GREEN)
                        
                        if hasattr(self, 'b_mission') and self.b_mission.collidepoint(pos):
                            self.mode = "mission"
                        elif hasattr(self, 'b_shop') and self.b_shop.collidepoint(pos):
                            self.mode = "shop"
                        elif hasattr(self, 'b_menu') and self.b_menu.collidepoint(pos):
                            self.mode = "menu"
                    
                    elif self.mode == "mission":
                        if hasattr(self, 'm_btns'):
                            for btn, m in self.m_btns:
                                if btn.collidepoint(pos):
                                    self.start_mission(m)
                        
                        if hasattr(self, 'b_back') and self.b_back.collidepoint(pos):
                            self.mode = "select"
                    
                    elif self.mode == "shop":
                        if hasattr(self, 's_btns'):
                            for btn, ntype in self.s_btns:
                                if btn.collidepoint(pos):
                                    self.buy_ninja(ntype)
                        
                        if hasattr(self, 'b_back') and self.b_back.collidepoint(pos):
                            self.mode = "select"
            
            # Battle movement
            if self.mode == "battle" and self.player:
                self.handle_battle_keys()
                
                # Check win
                if self.enemy and self.enemy.hp <= 0:
                    pygame.time.wait(1500)
                    self.gold += self.cur_mission['gold']
                    self.cur_mission['done'] = True
                    self.selected.hp = self.player.hp
                    self.selected.chakra = self.player.chakra
                    self.add_log(f"✅ Menang! +${self.cur_mission['gold']}", GOLD)
                    self.mode = "select"
                    self.enemy = None
                    self.player = None
                
                # Check lose
                if self.player and self.player.hp <= 0:
                    pygame.time.wait(1500)
                    self.selected.hp = self.selected.max_hp // 2
                    self.selected.chakra = self.selected.max_chakra
                    self.mode = "select"
                    self.enemy = None
                    self.player = None
            
            # Draw
            if self.show_help:
                self.draw_help()
            elif self.mode == "menu":
                self.draw_menu()
            elif self.mode == "select":
                self.draw_select()
            elif self.mode == "mission":
                self.draw_mission()
            elif self.mode == "battle":
                self.draw_battle()
            elif self.mode == "shop":
                self.draw_shop()
            
            pygame.display.flip()
        
        pygame.quit()

if __name__ == "__main__":
    game = Game()
    game.run()
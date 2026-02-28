import pygame
import random
import math
import time

# --- 設定 ---
SCREEN_WIDTH, SCREEN_HEIGHT = 1280, 720
FPS = 60

# カラー
SKY_BLUE = (173, 216, 230)
PINK = (255, 182, 193)
SOFT_YELLOW = (255, 253, 208)
WHITE = (255, 255, 255)
BISCUIT_COLOR = (245, 222, 179)
BISCUIT_SHADOW = (210, 180, 140)
GOLD = (255, 215, 0)
CARD_BG = (250, 240, 230)
PROGRESS_BG = (100, 100, 100)
LOCK_COLOR = (80, 80, 80)

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("ビスケット・ペット・ローグライク Ver.0.8")
        self.clock = pygame.time.Clock()
        
        font_names = ["meiryo", "yugothic", "msui-gothic", "arial"]
        self.font_main = pygame.font.SysFont(font_names, 42, bold=True)
        self.font_sub = pygame.font.SysFont(font_names, 20)
        self.font_card = pygame.font.SysFont(font_names, 28, bold=True)
        self.font_pop = pygame.font.SysFont(font_names, 26, bold=True)
        
        # --- ゲームステータス ---
        self.biscuits = 0.0
        self.total_biscuits = 0.0
        self.click_power = 1
        self.auto_pps = 0.0
        self.last_digit_count = 0
        self.current_tab = "MAIN" 
        
        # --- 育成ステータス ---
        self.pet_exp = 0
        self.pet_level = 1
        self.pet_state = "EGG" 
        self.pet_bonus = 1.0 
        
        # 施設設定 [名前, コスト, 生産量, 所持数, アンロック済みか]
        self.upgrades = [
            {"name": "おじいちゃん", "cost": 15, "pps": 1, "count": 0, "locked": False},
            {"name": "ビスケット工場", "cost": 100, "pps": 8, "count": 0, "locked": False},
            {"name": "ビスケット鉱山", "cost": 1100, "pps": 47, "count": 0, "locked": False},
            {"name": "宇宙船", "cost": 12000, "pps": 260, "count": 0, "locked": False},
            {"name": "錬金術", "cost": 130000, "pps": 1400, "count": 0, "locked": False},
            {"name": "タイムマシン", "cost": 1400000, "pps": 7800, "count": 0, "locked": False},
            # 予告施設
            {"name": "？？？", "cost": 50000000, "pps": 50000, "count": 0, "locked": True},
            {"name": "？？？", "cost": 999999999, "pps": 999999, "count": 0, "locked": True}
        ]
        
        self.popups = [] 
        self.inventory = [] 
        self.show_cards = False
        self.card_spawn_time = 0
        self.cards = []
        self.cookie_scale = 1.0

    def get_random_cards(self):
        options = [
            {"text": "黄金の指", "desc": "クリック力 +10", "effect": lambda: (setattr(self, 'click_power', self.click_power + 10), self.inventory.append("黄金の指"))},
            {"text": "倍速キッチン", "desc": "生産力 2倍", "effect": lambda: (setattr(self, 'auto_pps', self.auto_pps * 2), self.inventory.append("倍速キッチン"))},
            {"text": "職人魂", "desc": "クリック力 2倍", "effect": lambda: (setattr(self, 'click_power', self.click_power * 2), self.inventory.append("職人魂"))},
            {"text": "おやつタイム", "desc": "1000枚獲得", "effect": lambda: (setattr(self, 'biscuits', self.biscuits + 1000), self.inventory.append("おやつタイム"))},
        ]
        return random.sample(options, 3)

    def update(self):
        if not self.show_cards:
            inc = (self.auto_pps * self.pet_bonus) / FPS
            self.biscuits += inc
            self.total_biscuits += inc
        
        self.cookie_scale += (1.0 - self.cookie_scale) * 0.2
        for p in self.popups[:]:
            p["y"] -= 2
            p["timer"] -= 1
            if p["timer"] <= 0: self.popups.remove(p)

        current_digit = len(str(int(self.total_biscuits)))
        if current_digit > self.last_digit_count and self.total_biscuits >= 10:
            self.last_digit_count = current_digit
            self.cards = self.get_random_cards()
            self.show_cards = True
            self.card_spawn_time = time.time()

    def draw_common_ui(self):
        # タブボタン (ARCHIVE追加)
        tabs = ["MAIN", "PET", "ARCHIVE"]
        for i, name in enumerate(tabs):
            color = WHITE if self.current_tab == name else (180, 180, 180)
            pygame.draw.rect(self.screen, color, (i * 160, 0, 160, 50), border_bottom_right_radius=10)
            txt = self.font_sub.render(name, True, (0,0,0))
            self.screen.blit(txt, (i * 160 + 80 - txt.get_width()//2, 15))

        # 進捗バー
        target = 10**(self.last_digit_count + 1)
        prev = 10**self.last_digit_count
        progress = (self.total_biscuits - prev) / (target - prev)
        bar_w = 400
        pygame.draw.rect(self.screen, PROGRESS_BG, (600 - bar_w//2, 15, bar_w, 20), border_radius=10)
        pygame.draw.rect(self.screen, GOLD, (600 - bar_w//2, 15, int(bar_w * min(progress, 1)), 20), border_radius=10)

    def draw_main_view(self):
        bx, by = 400, 360
        bw, bh = int(300 * self.cookie_scale), int(220 * self.cookie_scale)
        b_rect = pygame.Rect(bx - bw//2, by - bh//2, bw, bh)
        pygame.draw.rect(self.screen, BISCUIT_SHADOW, (b_rect.x+8, b_rect.y+8, bw, bh), border_radius=20)
        pygame.draw.rect(self.screen, BISCUIT_COLOR, b_rect, border_radius=20)
        
        txt_b = self.font_main.render(f"{int(self.biscuits)} 枚", True, (50,50,50))
        txt_pps = self.font_sub.render(f"生産力: {self.auto_pps * self.pet_bonus:.1f} 枚/秒", True, (80,80,80))
        self.screen.blit(txt_b, (bx - txt_b.get_width()//2, 100))
        self.screen.blit(txt_pps, (bx - txt_pps.get_width()//2, 160))

        # ショップ（右側）
        pygame.draw.rect(self.screen, (255, 255, 255, 120), (850, 0, 430, SCREEN_HEIGHT))
        for i, upg in enumerate(self.upgrades):
            y = 60 + i * 80  # 少し間隔を詰めた
            if upg["locked"]:
                color, name_str = LOCK_COLOR, "？？？"
            else:
                color = WHITE if self.biscuits >= upg["cost"] else (220, 220, 220)
                name_str = f"{upg['name']} (Lv.{upg['count']})"
            
            pygame.draw.rect(self.screen, color, (870, y, 390, 70), border_radius=10)
            self.screen.blit(self.font_sub.render(name_str, True, (0,0,0)), (885, y + 10))
            if not upg["locked"]:
                self.screen.blit(self.font_sub.render(f"コスト: {upg['cost']}", True, (100,0,0)), (885, y + 35))

    def draw_pet_view(self):
        cx, cy = 640, 360
        pygame.draw.rect(self.screen, SOFT_YELLOW, (240, 100, 800, 500), border_radius=40)
        
        # 所持数と生産力
        txt_b = self.font_main.render(f"{int(self.biscuits)} 枚", True, (50,50,50))
        self.screen.blit(txt_b, (cx - txt_b.get_width()//2, 110))

        if self.pet_state == "EGG":
            pygame.draw.ellipse(self.screen, WHITE, (cx-60, cy-40, 120, 160))
            msg = "たまご：もっとビスケットがほしいな"
        elif self.pet_state == "BABY":
            pygame.draw.circle(self.screen, PINK, (cx, cy+40), 100)
            pygame.draw.circle(self.screen, (0,0,0), (cx-35, cy+25), 8)
            pygame.draw.circle(self.screen, (0,0,0), (cx+35, cy+25), 8)
            msg = "あかちゃん：全生産力 1.2倍！"
        else:
            pygame.draw.circle(self.screen, (200, 100, 255), (cx, cy+40), 130)
            msg = "成体：全生産力 1.5倍！"

        # 予告ゲージ「ご機嫌」
        pygame.draw.rect(self.screen, (200, 200, 200), (cx-100, 320, 200, 10), border_radius=5)
        self.screen.blit(self.font_sub.render("ご機嫌（近日実装）", True, (150, 150, 150)), (cx-100, 300))

        t_n = self.font_sub.render(f"ペット Lv.{self.pet_level} ({self.pet_exp}/5)", True, (100, 50, 50))
        self.screen.blit(t_n, (cx - t_n.get_width()//2, 270))
        self.screen.blit(self.font_sub.render(msg, True, (80, 80, 80)), (cx - 180, 540))

        cost = self.pet_level * 50
        btn_c = PINK if self.biscuits >= cost else (200, 200, 200)
        pygame.draw.rect(self.screen, btn_c, (cx - 125, 430, 250, 70), border_radius=20)
        b_t = self.font_card.render(f"エサやり ({cost})", True, WHITE)
        self.screen.blit(b_t, (cx - b_t.get_width()//2, 445))

    def draw_archive_view(self):
        # 予告タブ画面
        cx, cy = 640, 360
        pygame.draw.rect(self.screen, (50, 50, 50), (240, 100, 800, 500), border_radius=40)
        msg = self.font_main.render("ARCHIVE - Coming Soon", True, WHITE)
        self.screen.blit(msg, (cx - msg.get_width()//2, cy - 20))
        sub_msg = self.font_sub.render("図鑑機能、実績、カード履歴などが追加予定！", True, (200, 200, 200))
        self.screen.blit(sub_msg, (cx - sub_msg.get_width()//2, cy + 50))

    def run(self):
        while True:
            mx, my = pygame.mouse.get_pos()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); return
                
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if self.show_cards:
                        if time.time() - self.card_spawn_time > 0.5:
                            for i in range(len(self.cards)):
                                if pygame.Rect(240 + i * 300, 200, 250, 380).collidepoint(mx, my):
                                    self.cards[i]["effect"]()
                                    self.show_cards = False
                        continue
                    
                    if my < 50:
                        if mx < 160: self.current_tab = "MAIN"
                        elif mx < 320: self.current_tab = "PET"
                        elif mx < 480: self.current_tab = "ARCHIVE"
                        continue
                    
                    if self.current_tab == "MAIN":
                        if pygame.Rect(400-150, 360-110, 300, 220).collidepoint(mx, my):
                            self.biscuits += self.click_power
                            self.total_biscuits += self.click_power
                            self.cookie_scale = 0.9
                            self.popups.append({"x": mx, "y": my, "text": f"+{self.click_power}", "timer": 30})
                        for i, upg in enumerate(self.upgrades):
                            if not upg["locked"] and pygame.Rect(870, 60 + i * 80, 390, 70).collidepoint(mx, my):
                                if self.biscuits >= upg["cost"]:
                                    self.biscuits -= upg["cost"]
                                    self.auto_pps += upg["pps"]
                                    upg["count"] += 1
                                    upg["cost"] = int(upg["cost"] * 1.2)
                    elif self.current_tab == "PET":
                        if pygame.Rect(640 - 125, 430, 250, 70).collidepoint(mx, my):
                            cost = self.pet_level * 50
                            if self.biscuits >= cost:
                                self.biscuits -= cost
                                self.pet_exp += 1
                                if self.pet_exp >= 5:
                                    self.pet_level += 1
                                    self.pet_exp = 0
                                    if self.pet_level == 3: self.pet_state, self.pet_bonus = "BABY", 1.2
                                    if self.pet_level == 10: self.pet_state, self.pet_bonus = "ADULT", 1.5

            self.update()
            self.screen.fill(SKY_BLUE)
            self.draw_common_ui()
            if self.current_tab == "MAIN": self.draw_main_view()
            elif self.current_tab == "PET": self.draw_pet_view()
            else: self.draw_archive_view()
            
            if self.show_cards:
                overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 200))
                self.screen.blit(overlay, (0,0))
                for i, card in enumerate(self.cards):
                    r = pygame.Rect(240 + i * 300, 200, 250, 380)
                    pygame.draw.rect(self.screen, CARD_BG, r, border_radius=15)
                    self.screen.blit(self.font_card.render(card["text"], True, (50,20,0)), (r.x+20, r.y+50))
                    self.screen.blit(self.font_sub.render(card["desc"], True, (80,80,80)), (r.x+20, r.y+150))
            
            for p in self.popups:
                self.screen.blit(self.font_pop.render(p["text"], True, WHITE), (p["x"], p["y"]))
            
            pygame.display.flip()
            self.clock.tick(FPS)

if __name__ == "__main__":
    Game().run()
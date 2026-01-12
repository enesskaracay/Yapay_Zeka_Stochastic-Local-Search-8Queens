import pygame
import random
import copy
import sys
import time

# ==========================================
# AYARLAR (SETTINGS)
# ==========================================
SCREEN_WIDTH = 600
SCREEN_HEIGHT = 700 # Alt panel (bilgi ekranı) için fazladan yer
BOARD_SIZE = 8      # 8x8 Satranç tahtası
SQUARE_SIZE = SCREEN_WIDTH // BOARD_SIZE

# Renk Tanımları
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (128, 128, 128)
CREAM = (240, 217, 181) # Satranç tahtası açık kare rengi
BROWN = (181, 136, 99)  # Satranç tahtası koyu kare rengi
RED = (200, 0, 0)       # Çatışan (birbirini yiyen) vezirler için kırmızı
BLUE = (0, 0, 255)      # Normal vezir rengi
GREEN = (0, 200, 0)     # ÇÖZÜM BULUNDUĞUNDA KULLANILACAK YEŞİL RENK
TEXT_COLOR = (255, 255, 255)
PANEL_COLOR = (50, 50, 50) # Alt panel arkaplanı

FPS = 60 # Saniyedeki kare hızı

# ==========================================
# MANTIK SINIFI (LOGIC CLASS)
# ==========================================

class NQueensLogic:
    def __init__(self):
        # TAHTA TEMSİLİ (ÖNEMLİ):
        # 2 Boyutlu matris yerine 1 boyutlu dizi kullanıyoruz.
        # İndeks = Sütun Numarası, Değer = Satır Numarası
        # Örnek: board[0] = 5 -> 0. Sütundaki vezir 5. Satırda demektir.
        # Bu sayede her sütunda sadece 1 vezir olmasını garantileriz.
        self.board = self.generate_random_board()
        
    def generate_random_board(self):
        """Her sütuna rastgele bir satır numarası vererek tahta oluşturur."""
        return [random.randint(0, BOARD_SIZE - 1) for _ in range(BOARD_SIZE)]

    def calculate_heuristic(self, current_board):
        """
        HEURISTIC (SEZGİSEL) FONKSİYONU: h(n)
        Bu fonksiyon, tahtadaki 'kötü durumu' ölçer.
        h = Birbirini tehdit eden (yiyebilen) vezir çifti sayısı.
        AMACIMIZ: h = 0 yapmaktır.
        """
        conflicts = 0
        for i in range(BOARD_SIZE):
            for j in range(i + 1, BOARD_SIZE):
                # i ve j sütun numaralarıdır.
                
                # 1. YATAY KONTROL:
                # Eğer iki vezirin satır değerleri eşitse, birbirini yerler.
                if current_board[i] == current_board[j]:
                    conflicts += 1
                
                # 2. ÇAPRAZ (DIAGONAL) KONTROL:
                # Matematiksel kural: |x1 - x2| == |y1 - y2| ise çaprazdalar demektir.
                offset = j - i # Sütun farkı
                if abs(current_board[i] - current_board[j]) == offset: # Satır farkı sütun farkına eşit mi?
                    conflicts += 1
        return conflicts

    def get_neighbors(self, current_board):
        """
        KOMŞU ÜRETME:
        Mevcut tahtadan tek bir hamle ile gidilebilecek tüm durumları oluşturur.
        Bir veziri bulunduğu sütunda aşağı veya yukarı kaydırmak bir 'komşu' durumdur.
        """
        neighbors = []
        for col in range(BOARD_SIZE):
            for row in range(BOARD_SIZE):
                if current_board[col] == row:
                    continue # Vezir zaten buradaysa atla, değişiklik yok.
                
                # Mevcut tahtanın kopyasını al ve tek bir vezirin yerini değiştir
                new_board = list(current_board)
                new_board[col] = row
                neighbors.append(new_board)
        return neighbors

    # ---------------------------------------------------------
    # 1. STEEPEST ASCENT HILL CLIMBING (En Dik Tırmanış)
    # ---------------------------------------------------------
    def steepest_ascent(self, start_board):
        """
        MANTIK:
        1. Mevcut durumun TÜM komşularına bak.
        2. Aralarından h değeri en düşük (en iyi) olanı seç.
        3. Eğer o komşu mevcut durumdan daha iyiyse oraya git.
        4. Değilse DUR (Local Maximum'a yakalandın demektir).
        """
        current = start_board
        path = [current] # Animasyon için adımları kaydediyoruz
        
        while True:
            current_h = self.calculate_heuristic(current)
            
            # Eğer h=0 ise hedefteyiz, döngüyü kır.
            if current_h == 0:
                break 

            # Tüm olası hamleleri (komşuları) oluştur
            neighbors = self.get_neighbors(current)
            
            # KOMŞULAR ARASINDAN EN İYİSİNİ SEÇ (Greedy / Açgözlü Yaklaşım)
            best_neighbor = min(neighbors, key=lambda x: self.calculate_heuristic(x))
            best_neighbor_h = self.calculate_heuristic(best_neighbor)
            
            # KRİTİK NOKTA: LOCAL MAXIMUM KONTROLÜ
            # Eğer en iyi komşunun hatası (h), şimdikinden bile yüksek veya eşitse;
            # daha iyiye gidecek yer kalmamış demektir. Algoritma tıkanır.
            if best_neighbor_h >= current_h:
                print(f"Steepest Ascent: Local Max'a takildi. Mevcut h={current_h}")
                break
            
            # Daha iyi bir durum bulduysak, vezirleri oraya taşı.
            current = best_neighbor
            path.append(current)
            
        return path, self.calculate_heuristic(current)

    # ---------------------------------------------------------
    # 2. FIRST-CHOICE HILL CLIMBING (İlk Seçim)
    # ---------------------------------------------------------
    def first_choice(self, start_board, max_steps=1000):
        """
        MANTIK:
        1. Tüm komşulara bakmak maliyetlidir.
        2. Bunun yerine RASTGELE bir komşu (hamle) üret.
        3. Eğer bu rastgele hamle mevcut durumdan daha iyiyse HEMEN kabul et.
        4. Değilse, yeni bir rastgele hamle dene.
        """
        current = start_board
        path = [current]
        
        for _ in range(max_steps): # Sonsuz döngü olmasın diye limit koyuyoruz
            current_h = self.calculate_heuristic(current)
            if current_h == 0:
                break
            
            # Rastgele bir sütun ve o sütunda rastgele bir satır seç
            col = random.randint(0, BOARD_SIZE - 1)
            row = random.randint(0, BOARD_SIZE - 1)
            
            # Aynı yerde olmasın, mutlaka bir hareket olsun
            while row == current[col]: 
                row = random.randint(0, BOARD_SIZE - 1)
            
            # Komşuyu oluştur
            neighbor = list(current)
            neighbor[col] = row
            neighbor_h = self.calculate_heuristic(neighbor)
            
            # KARAR MEKANİZMASI:
            # Bulduğum bu rastgele durum, şimdikinden daha mı iyi? (h daha mı düşük?)
            # Evetse, hiç düşünme direkt oraya git. (En iyisi olup olmadığına bakmaz)
            if neighbor_h < current_h:
                current = neighbor
                path.append(current)
            
        return path, self.calculate_heuristic(current)

    # ---------------------------------------------------------
    # 3. RANDOM RESTART HILL CLIMBING (Rastgele Yeniden Başlatma)
    # ---------------------------------------------------------
    def random_restart(self):
        """
        MANTIK:
        Hill Climbing algoritmaları 'Local Maximum' (Yerel Tepe) denilen tuzağa düşer.
        Yani çözüm zanneder ama aslında çözüm değildir.
        
        Bu algoritma şunu yapar:
        1. Steepest Ascent ile tırman.
        2. Eğer tıkanırsa (h > 0), PES ETME.
        3. Tahtayı komple dağıt (RESET/RESTART).
        4. Tekrar tırmanmaya başla.
        5. Bunu h=0 olana kadar tekrar et. (Kesin çözüm garantisi).
        """
        full_path = []
        restart_count = 0
        
        # İlk rastgele durumla başla
        current = self.generate_random_board()
        full_path.append(current)
        
        while True:
            # Steepest Ascent algoritmasını çağır ve sonucuna bak
            path_segment, final_h = self.steepest_ascent(current)
            full_path.extend(path_segment) # Görselleştirme için adımları ekle
            
            # Eğer h=0 ise, GERÇEK ZİRVEYE (Global Maximum) ulaştık demektir.
            if final_h == 0:
                print(f"Random Restart: Cozum bulundu! Toplam Restart: {restart_count}")
                return full_path, 0
            
            # Eğer h > 0 ise, LOCAL MAXIMUM'a takıldık demektir.
            restart_count += 1
            print(f"Random Restart: Tikanildi (h={final_h}). Tahta sifirlaniyor ({restart_count})...")
            
            # RESTART: Tahtayı tamamen rastgele yeniden oluştur
            current = self.generate_random_board()
            full_path.append(current)

# ==========================================
# GÖRSELLEŞTİRME SINIFI (GUI - ARAYÜZ)
# ==========================================

class Visualizer:
    def __init__(self):
        pygame.init()
        # Pencereyi oluştur
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("8-Queens Problem: Hill Climbing Variants")
        self.clock = pygame.time.Clock()
        
        # Yazı tipleri (Fontlar)
        self.font = pygame.font.SysFont("Arial", 20)
        self.big_font = pygame.font.SysFont("Arial", 36, bold=True)
        
        self.logic = NQueensLogic()
        self.current_board = self.logic.board
        
        # Animasyon kontrol değişkenleri
        self.animation_path = [] # Vezirlerin hareket adımlarını tutar
        self.animating = False   # Şu an animasyon oynuyor mu?
        self.animation_speed = 5 # Animasyon hızı
        self.status_msg = "SECIM: [1] Steepest [2] First-Choice [3] Random-Restart"

    def draw_board(self, board):
        """Satranç tahtasını ve vezirleri çizen fonksiyon."""
        
        # 1. Kareleri Çiz
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                # Siyah-Beyaz (Kahverengi-Krem) dama deseni
                color = CREAM if (row + col) % 2 == 0 else BROWN
                rect = pygame.Rect(col * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE)
                pygame.draw.rect(self.screen, color, rect)

        # 2. Çatışan Vezirleri Tespit Et (Kırmızı yapmak için)
        conflicts_indices = set()
        for i in range(BOARD_SIZE):
            for j in range(i + 1, BOARD_SIZE):
                if board[i] == board[j] or abs(board[i] - board[j]) == abs(j - i):
                    conflicts_indices.add(i)
                    conflicts_indices.add(j)

        # 3. Vezirleri Yerleştir
        for col, row in enumerate(board):
            center_x = col * SQUARE_SIZE + SQUARE_SIZE // 2
            center_y = row * SQUARE_SIZE + SQUARE_SIZE // 2
            
            # Eğer vezir tehdit altındaysa KIRMIZI, güvendeyse SİYAH çiz
            q_color = RED if col in conflicts_indices else BLACK
            
            # Veziri temsil eden daire ve "Q" harfi
            pygame.draw.circle(self.screen, q_color, (center_x, center_y), SQUARE_SIZE // 3)
            pygame.draw.circle(self.screen, WHITE, (center_x, center_y), SQUARE_SIZE // 3, 2) # Beyaz çerçeve
            
            text = self.big_font.render("Q", True, WHITE)
            text_rect = text.get_rect(center= (center_x, center_y))
            self.screen.blit(text, text_rect)

    def draw_ui(self, heuristic_val):
        """Alt taraftaki bilgi panelini çizer."""
        pygame.draw.rect(self.screen, PANEL_COLOR, (0, 600, SCREEN_WIDTH, 100))
        
        h_text = f"Heuristic (Saldiri): {heuristic_val}"
        
        # Eğer h=0 ise yazı YEŞİL olsun, değilse KIRMIZI
        color = GREEN if heuristic_val == 0 else RED
        
        text_surf = self.font.render(self.status_msg, True, WHITE)
        h_surf = self.font.render(h_text, True, color)
        
        self.screen.blit(text_surf, (10, 610))
        self.screen.blit(h_surf, (10, 640))
        
        if heuristic_val == 0:
            success_surf = self.font.render("COZUM BULUNDU!", True, GREEN)
            self.screen.blit(success_surf, (300, 640))

    def run_algorithm(self, algo_type):
        """Kullanıcı tuşa bastığında seçilen algoritmayı başlatır."""
        self.animating = True
        self.status_msg = f"Calisiyor: {algo_type}..."
        
        # Her algoritma çalışmadan önce rastgele bir tahta ile başlar
        start_board = self.logic.generate_random_board()
        
        if algo_type == "Steepest Ascent":
            self.animation_path, _ = self.logic.steepest_ascent(start_board)
        elif algo_type == "First Choice":
            self.animation_path, _ = self.logic.first_choice(start_board)
        elif algo_type == "Random Restart":
            self.animation_path, _ = self.logic.random_restart()

    def run(self):
        """Oyunun ana döngüsü."""
        running = True
        frame_count = 0
        
        while running:
            # Olayları Dinle (Klavye, Kapatma vs.)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                
                if event.type == pygame.KEYDOWN:
                    # Animasyon oynarken başka tuşa basılmasını engelle
                    if not self.animating:
                        if event.key == pygame.K_1:
                            self.run_algorithm("Steepest Ascent")
                        elif event.key == pygame.K_2:
                            self.run_algorithm("First Choice")
                        elif event.key == pygame.K_3:
                            self.run_algorithm("Random Restart")
                        elif event.key == pygame.K_r:
                            # Tahtayı manuel resetle
                            self.current_board = self.logic.generate_random_board()
                            self.status_msg = "Tahta Resetlendi. Secim yapiniz."

            # Animasyon Oynatma Mantığı
            if self.animating and self.animation_path:
                frame_count += 1
                # Hızı kontrol et (her 5 karede bir adım ilerle)
                if frame_count % self.animation_speed == 0:
                    self.current_board = self.animation_path.pop(0)
                    
                    # Animasyon bittiyse sonucu kontrol et
                    if not self.animation_path:
                        self.animating = False
                        h_val = self.logic.calculate_heuristic(self.current_board)
                        if h_val == 0:
                            self.status_msg = "Bitti: Cozum Bulundu!"
                        else:
                            self.status_msg = "Bitti: Local Max (Cozulemedi)."
            
            # Çizim İşlemleri
            self.screen.fill(BLACK)
            self.draw_board(self.current_board)
            self.draw_ui(self.logic.calculate_heuristic(self.current_board))
            
            pygame.display.flip()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    app = Visualizer()
    app.run()
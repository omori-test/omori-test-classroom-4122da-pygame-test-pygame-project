from pygame import *
from settings import *

# === 初期化 ===
# 設定
init()
screen = display.set_mode((WIDTH, HEIGHT))
clock  = time.Clock()

# 定義
class Player(sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = Surface((40, 40))
        self.image.fill(BLUE)
        self.rect = self.image.get_rect(topleft=(100, HEIGHT - 150))
        self.start_pos = self.rect.topleft
        self.dx = 0
        self.dy = 0  
        self.on_ground = False
        self.on_platform_dx = 0

    def update(self):
        keys = key.get_pressed()
        
        # 横移動 
        self.dx = 0
        if keys[K_LEFT]:
            self.dx = -5
        if keys[K_RIGHT]:
            self.dx = 5
        self.rect.x += self.dx
        
        # 横衝突
        for block in blocks:
            if self.rect.colliderect(block.rect):
                if self.dx > 0:
                    self.rect.right = block.rect.left
                elif self.dx < 0:
                    self.rect.left = block.rect.right
         
        # 縦移動
        if keys[K_SPACE] and self.on_ground:
            self.dy -= 15 
            self.on_ground = False

        self.dy += 1
        self.rect.y += self.dy
        self.rect.clamp_ip(screen.get_rect())
        
        # 縦衝突
        self.on_platform_dx = 0  # ← リセット
        self.on_ground = False
        
        for block in blocks:
            if self.rect.colliderect(block.rect):
                if self.dy > 0:  # 落下中
                    self.rect.bottom = block.rect.top
                    self.dy = 0
                    self.on_ground = True
                    if hasattr(block, "dx"):
                        self.on_platform_dx = block.dx
                elif self.dy < 0:  # 上昇中
                    self.rect.top = block.rect.bottom
                    self.dy = 0
        
        # プラットホーム移動
        if self.on_ground:
            self.rect.x += self.on_platform_dx
            
        # Rキーでリスポーン
        if keys[K_r]:
            self.respawn()

            
    def respawn(self):
        self.rect.topleft = self.start_pos
        self.dy = 0
        self.on_ground = False
        self.on_platform_dx = 0


class Block(sprite.Sprite):
    def __init__(self, x, y, w, h):
        super().__init__()
        self.image = Surface((w, h))
        self.image.fill(GREEN)
        self.rect = self.image.get_rect(topleft=(x, y))

class MovingPlatform(Block):
    def __init__(self, x, y, w, h, dx=2, range_x=100):
        super().__init__(x, y, w, h)
        self.start_x = x
        self.dx = dx
        self.range = range_x

    def update(self):
        self.rect.x += self.dx
        
        if player and self.rect.colliderect(player.rect):
            if self.dx > 0:
                player.rect.left = self.rect.right
            else:
                player.rect.right = self.rect.left
                
        if abs(self.rect.x - self.start_x) >= self.range:
            self.dx = -self.dx
            
class Goal(sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = Surface((30, 30))
        self.image.fill(YELLOW) 
        self.rect = self.image.get_rect(topleft=(x, y))
        
def map1():
    blocks = sprite.Group()
    ground = Block(0, HEIGHT - 50, WIDTH, 50)
    p1 = Block(200, HEIGHT - 150, 100, 20)
    p2 = Block(400, HEIGHT - 250, 100, 250)
    blocks.add(ground, p1, p2)
    goal = Goal(600, HEIGHT - 400)
    return blocks, goal

def map2():
    blocks = sprite.Group()
    ground = Block(0, HEIGHT - 50, WIDTH, 50)
    p1 = MovingPlatform(250, HEIGHT - 150, 100, 150, dx=2, range_x=100)
    p2 = Block(500, HEIGHT - 250, 200, 200)
    blocks.add(ground, p1, p2)
    goal = Goal(600, HEIGHT - 400)
    return blocks, goal

# マップ読み込み関数（allsの中身入れ替えのみ担当）
def load_map(alls, blocks, player, goal):
    alls.empty()
    alls.add(blocks, player, goal)

# 生成
alls = sprite.Group()
maps = [map1, map2]
stage = 0

blocks, goal = maps[stage]()     
player = Player()          
load_map(alls, blocks, player, goal)

run = True
# === メインループ ===
while run:
    # イベント
    for e in event.get():
        if e.type == QUIT:
            run = False

    # 更新
    alls.update()

    # 判定
    if player.rect.colliderect(goal.rect):
        print("ステージクリア！")
        stage += 1
        if stage >= len(maps):
            print("ゲームクリア！")
            run = False
        else:
            blocks, goal = maps[stage]()       # 新ステージの構造取得
            player = Player()            # 新ステージに合わせてplayer再生成
            load_map(alls, blocks, player, goal)

    # 描画
    screen.fill(WHITE) 
    alls.draw(screen)
    display.flip()

    clock.tick(FPS)

quit()





import pygame, sys, random
from pygame.locals import *

# ---------------------- 游戏配置参数 ----------------------
# 窗口大小
winwidth = 600
winheight = 600
# 颜色定义（优化梯度，更易区分数字）
snow = (245, 245, 245)  # 背景色
framecolor = (189, 189, 189)  # 边框色
black = (0, 0, 0)  # 文字色
# 方块配置
blocksize = 90  # 单个方块大小
boardsize = 4  # 4x4棋盘（2048/2480标准棋盘）
# 边距计算（让棋盘居中）
margin_x = int((winwidth - blocksize * boardsize) / 2)
margin_y = int((winheight - blocksize * boardsize) / 2)
# 字体配置
pygame.init()
numfontsize = 50  # 数字字体大小
numfont = pygame.font.Font(None, numfontsize)
bigfontsize = 60  # 大文字（游戏结束）字体大小
bigfont = pygame.font.Font(None, bigfontsize)
# 帧率
fps = 30
fpsclock = pygame.time.Clock()

# ---------------------- 全局变量 ----------------------
direction = 0  # 移动方向（1=上，2=下，3=左，4=右）
highestscore = 0  # 最高分
active = True  # 游戏是否激活
score = 0  # 当前分数
board = []  # 棋盘数据（4x4列表，0表示空方块）


# ---------------------- 核心函数 ----------------------
def get_newboard():
    """创建新棋盘（4x4，初始全为0）"""
    newboard = []
    for y in range(boardsize):
        newboard.append([0] * boardsize)  # 简化列表生成
    return newboard


def get_block_color(num):
    """根据数字返回方块颜色（梯度区分，数字越大颜色越深）"""
    color_map = {
        2: (238, 228, 218),
        4: (237, 224, 200),
        8: (242, 177, 121),
        16: (245, 149, 99),
        32: (246, 124, 95),
        64: (246, 94, 59),
        128: (237, 207, 114),
        256: (237, 204, 97),
        512: (237, 200, 80),
        1024: (237, 197, 63),
        2048: (237, 194, 46),
        2480: (204, 102, 0)  # 2480专属颜色（深橙色）
    }
    # 超过2480的数字默认用深灰色
    return color_map.get(num, (128, 128, 128))


def draw_block(x, y):
    """绘制单个方块（含数字）"""
    # 计算方块位置（+1/-2是为了留边框间隙）
    blockrect = pygame.Rect(
        margin_x + x * blocksize + 1,
        margin_y + y * blocksize + 1,
        blocksize - 2,
        blocksize - 2
    )
    # 绘制方块背景（根据数字取色）
    block_color = get_block_color(board[y][x])
    pygame.draw.rect(screen, block_color, blockrect)
    # 绘制数字（数字为0时不显示）
    if board[y][x] != 0:
        num_surface = numfont.render(str(board[y][x]), True, black)
        num_rect = num_surface.get_rect()
        num_rect.center = blockrect.center  # 数字居中
        screen.blit(num_surface, num_rect)


def draw_board():
    """绘制整个棋盘（边框+所有方块）"""
    # 绘制棋盘边框（比内部方块大6px，突出边框）
    board_frame_rect = pygame.Rect(
        margin_x - 3,
        margin_y - 3,
        blocksize * boardsize + 6,
        blocksize * boardsize + 6
    )
    pygame.draw.rect(screen, framecolor, board_frame_rect, 3)  # 3是边框宽度
    # 绘制所有非空方块
    for y in range(boardsize):
        for x in range(boardsize):
            if board[y][x] != 0:
                draw_block(x, y)


def add_newnum(direction):
    """移动后在空位置生成新数字（2或4，概率1:1）"""
    randnum = random.randint(1, 2) * 2  # 生成2或4
    empty_positions = []  # 收集所有空位置（y, x）

    # 根据移动方向，优先在「新空出的区域」生成数字（更符合2048逻辑）
    if direction == 1:  # 上移：空位置优先在最下方
        for x in range(boardsize):
            for y in range(boardsize - 1, -1, -1):
                if board[y][x] == 0:
                    empty_positions.append((y, x))
    elif direction == 2:  # 下移：空位置优先在最上方
        for x in range(boardsize):
            for y in range(boardsize):
                if board[y][x] == 0:
                    empty_positions.append((y, x))
    elif direction == 3:  # 左移：空位置优先在最右侧
        for y in range(boardsize):
            for x in range(boardsize - 1, -1, -1):
                if board[y][x] == 0:
                    empty_positions.append((y, x))
    elif direction == 4:  # 右移：空位置优先在最左侧
        for y in range(boardsize):
            for x in range(boardsize):
                if board[y][x] == 0:
                    empty_positions.append((y, x))

    # 从空位置中随机选一个生成新数字
    if empty_positions:
        y, x = random.choice(empty_positions)
        board[y][x] = randnum


def move_allnum(direction):
    """核心：根据方向移动所有数字，并合并相同数字（计算分数）"""
    global score, highestscore
    moved = False  # 标记是否有数字移动（有移动才生成新数字）

    if direction == 1:  # 上移（列优先，从下往上处理）
        for x in range(boardsize):
            added = False  # 标记当前列是否已合并过（避免连续合并）
            for y in range(1, boardsize):  # 从第2行（索引1）开始向上移动
                if board[y][x] != 0:
                    current_y = y
                    # 1. 先移动到最上方空位置
                    while current_y > 0 and board[current_y - 1][x] == 0:
                        board[current_y - 1][x] = board[current_y][x]
                        board[current_y][x] = 0
                        current_y -= 1
                        moved = True
                    # 2. 尝试合并上方相同数字（仅合并一次）
                    if current_y > 0 and board[current_y - 1][x] == board[current_y][x] and not added:
                        # 合并：上方数字翻倍，当前位置清空
                        board[current_y - 1][x] *= 2
                        board[current_y][x] = 0
                        # 累加分数
                        score += board[current_y - 1][x]
                        if score > highestscore:
                            highestscore = score
                        moved = True
                        added = True  # 标记已合并，避免同一列连续合并

    elif direction == 2:  # 下移（列优先，从上往下处理）
        for x in range(boardsize):
            added = False
            for y in range(boardsize - 2, -1, -1):  # 从倒数第2行（索引2）开始向下移动
                if board[y][x] != 0:
                    current_y = y
                    # 1. 移动到最下方空位置
                    while current_y < boardsize - 1 and board[current_y + 1][x] == 0:
                        board[current_y + 1][x] = board[current_y][x]
                        board[current_y][x] = 0
                        current_y += 1
                        moved = True
                    # 2. 合并下方相同数字
                    if current_y < boardsize - 1 and board[current_y + 1][x] == board[current_y][x] and not added:
                        board[current_y + 1][x] *= 2
                        board[current_y][x] = 0
                        score += board[current_y + 1][x]
                        if score > highestscore:
                            highestscore = score
                        moved = True
                        added = True

    elif direction == 3:  # 左移（行优先，从右往左处理）
        for y in range(boardsize):
            added = False
            for x in range(1, boardsize):  # 从第2列（索引1）开始向左移动
                if board[y][x] != 0:
                    current_x = x
                    # 1. 移动到最左侧空位置
                    while current_x > 0 and board[y][current_x - 1] == 0:
                        board[y][current_x - 1] = board[y][current_x]
                        board[y][current_x] = 0
                        current_x -= 1
                        moved = True
                    # 2. 合并左侧相同数字
                    if current_x > 0 and board[y][current_x - 1] == board[y][current_x] and not added:
                        board[y][current_x - 1] *= 2
                        board[y][current_x] = 0
                        score += board[y][current_x - 1]
                        if score > highestscore:
                            highestscore = score
                        moved = True
                        added = True

    elif direction == 4:  # 右移（行优先，从左往右处理）
        for y in range(boardsize):
            added = False
            for x in range(boardsize - 2, -1, -1):  # 从倒数第2列（索引2）开始向右移动
                if board[y][x] != 0:
                    current_x = x
                    # 1. 移动到最右侧空位置
                    while current_x < boardsize - 1 and board[y][current_x + 1] == 0:
                        board[y][current_x + 1] = board[y][current_x]
                        board[y][current_x] = 0
                        current_x += 1
                        moved = True
                    # 2. 合并右侧相同数字
                    if current_x < boardsize - 1 and board[y][current_x + 1] == board[y][current_x] and not added:
                        board[y][current_x + 1] *= 2
                        board[y][current_x] = 0
                        score += board[y][current_x + 1]
                        if score > highestscore:
                            highestscore = score
                        moved = True
                        added = True

    return moved


def draw_text(text, font, right, top):
    """绘制右上角文字（分数、最高分）"""
    text_surface = font.render(text, True, black)
    text_rect = text_surface.get_rect()
    text_rect.topright = (right, top)  # 右上角对齐
    screen.blit(text_surface, text_rect)


def draw_big_text(text, font, centerx, centery):
    """绘制居中大文字（游戏结束提示）"""
    text_surface = font.render(text, True, black)
    text_rect = text_surface.get_rect()
    text_rect.center = (centerx, centery)  # 完全居中
    screen.blit(text_surface, text_rect)


def is_gameover():
    """判断游戏是否结束（无空位置且无法合并）"""
    # 1. 先检查是否有空位置（有空则未结束）
    for y in range(boardsize):
        for x in range(boardsize):
            if board[y][x] == 0:
                return False
    # 2. 检查是否有相邻相同数字（可合并则未结束）
    for y in range(boardsize):
        for x in range(boardsize):
            current = board[y][x]
            # 检查右侧
            if x < boardsize - 1 and board[y][x + 1] == current:
                return False
            # 检查下方
            if y < boardsize - 1 and board[y + 1][x] == current:
                return False
    # 无空位置且无法合并 → 游戏结束
    return True


# ---------------------- 游戏主循环 ----------------------
if __name__ == "__main__":
    pygame.init()  # 初始化Pygame
    screen = pygame.display.set_mode((winwidth, winheight))  # 创建窗口
    pygame.display.set_caption('2480 Game')  # 窗口标题

    while active:
        # 初始化一局游戏（重置分数和棋盘）
        score = 0
        board = get_newboard()
        # 初始生成2个数字（2或4）
        for _ in range(2):
            add_newnum(random.choice([1, 2, 3, 4]))  # 随机方向生成（初始无移动，方向不影响）

        # 一局游戏的循环（处理输入、更新画面）
        while True:
            # 1. 处理事件（关闭、键盘输入）
            for event in pygame.event.get():
                if event.type == QUIT:  # 点击窗口关闭
                    pygame.quit()
                    sys.exit()
                if event.type == KEYUP:
                    if event.key == K_ESCAPE:  # 按ESC退出游戏
                        pygame.quit()
                        sys.exit()
                if event.type == KEYDOWN:
                    # 方向键/WASD控制移动
                    if event.key in (K_UP, K_w):
                        direction = 1
                    elif event.key in (K_DOWN, K_s):
                        direction = 2
                    elif event.key in (K_LEFT, K_a):
                        direction = 3
                    elif event.key in (K_RIGHT, K_d):
                        direction = 4
                    else:
                        continue  # 非方向键不处理
                    # 移动数字：若有移动则生成新数字
                    if move_allnum(direction):
                        add_newnum(direction)

            # 2. 检查游戏是否结束
            if is_gameover():
                active = False  # 标记结束，进入重新开始循环
                break

            # 3. 绘制画面（背景→棋盘→分数）
            screen.fill(snow)  # 填充背景色
            draw_board()  # 绘制棋盘和方块
            draw_text(f"Score: {score}", numfont, winwidth - 10, 10)  # 当前分数
            draw_text(f"Highest: {highestscore}", numfont, winwidth - 10, 60)  # 最高分
            pygame.display.update()  # 更新画面

            # 4. 控制帧率（避免画面过快）
            fpsclock.tick(fps)

        # 游戏结束后：等待玩家按任意键重新开始（ESC退出）
        while not active:
            for event in pygame.event.get():
                if event.type == QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == KEYDOWN:
                    if event.key == K_ESCAPE:  # ESC退出
                        pygame.quit()
                        sys.exit()
                    else:  # 任意其他键重新开始
                        active = True
            # 绘制游戏结束提示
            screen.fill(snow)
            draw_big_text("Game Over!", bigfont, winwidth // 2, winheight // 2 - 50)
            draw_big_text("Press any key to restart", bigfont, winwidth // 2, winheight // 2 + 50)
            pygame.display.update()
            fpsclock.tick(fps)
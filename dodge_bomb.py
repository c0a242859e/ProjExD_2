import os
import random
import sys
import pygame as pg


WIDTH, HEIGHT = 1100, 650
DELTA = {
    pg.K_UP:(0, -5), 
    pg.K_DOWN:(0, +5),
    pg.K_LEFT:(-5, 0), 
    pg.K_RIGHT:(+5, 0),
}  # 1

# 演習課題2で追加したリスト（爆弾の大きさと速さ）
r_bb_list = [10, 15, 20, 25, 30, 35, 40, 45, 50, 55]  # 大きさ（半径）
s_bb_list = [1,  2,  3,  4,  5,  6,  7,  8,  9, 10]  # 速さ（倍率）

os.chdir(os.path.dirname(os.path.abspath(__file__)))


# 演習課題1
def gameover(screen: pg.Surface) -> None:
    """
    Game Overを表示する関数
    引数：screen:メイン画面のSurface
    戻り値：なし
    """
    # 黒い画面
    go_img = pg.Surface((WIDTH, HEIGHT))
    go_img.fill((0, 0, 0))
    go_img.set_alpha(200)

    # Game Overの文字
    font = pg.font.Font(None, 120)
    txt_sfc = font.render("Game Over", True, (255, 255, 255))
    txt_rct = txt_sfc.get_rect(center=(WIDTH//2, HEIGHT//2))

    # 泣きこうかとん
    cry_img = pg.image.load("fig/8.png")
    cry_img = pg.transform.rotozoom(cry_img, 0, 0.8)

    # 左右に置くためのrect
    left_rct = cry_img.get_rect()
    right_rct = cry_img.get_rect()

    # 文字の「左横」「右横」に配置する
    gap = 60  # 文字との距離
    left_rct.centery = txt_rct.centery
    right_rct.centery = txt_rct.centery

    left_rct.right = txt_rct.left - gap
    right_rct.left = txt_rct.right + gap

    # 描画
    screen.blit(go_img, (0, 0))
    screen.blit(txt_sfc, txt_rct)
    screen.blit(cry_img, left_rct)
    screen.blit(cry_img, right_rct)
    pg.display.update()

    pg.time.wait(5000)


# 演習課題2
def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]:
    """
    爆弾の大きさごとのSurfaceリストと、加速度リストを返す
    """
    bb_imgs: list[pg.Surface] = []

    for r in r_bb_list:  # r は半径
        # 直径が 2*r の Surface を作る
        bb_img = pg.Surface((2*r, 2*r))
        bb_img.set_colorkey((0, 0, 0))  # 黒を透過
        pg.draw.circle(bb_img, (255, 0, 0), (r, r), r)  # 中心(r,r)、半径rの赤い円
        bb_imgs.append(bb_img)

    # s_bb_list は段階ごとの速さ（倍率）としてそのまま返す
    return bb_imgs, s_bb_list


def check_bound(rct: pg.Rect) -> tuple[bool, bool]:
    """
    引数：こうかとんRectまたは爆弾rect
    戻り値：判定結果タプル（よこ、たて）
    画面内ならTrue、画面外ならFalse
    """
    yoko, tate = True, True
    if rct.left < 0 or WIDTH < rct.right:  # よこはみ出しチェック
        yoko = False
    if rct.top < 0 or HEIGHT < rct.bottom:  # たてはみ出しチェック
        tate = False
    return yoko, tate


def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")    

    # こうかとんの初期化
    kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200

    # 爆弾（演習課題2対応：拡大＆加速）
    bb_imgs, bb_accs = init_bb_imgs()  # 大きさごとの画像と加速度リスト
    idx = 0  # 爆弾の段階（0〜9）
    bb_img = bb_imgs[idx]
    bb_rct = bb_img.get_rect()
    bb_rct.center = random.randint(0, WIDTH), random.randint(0, HEIGHT)
    vx, vy = 5, 5  # 基本速度

    clock = pg.time.Clock()
    tmr = 0

    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT: 
                return
            
        # 演習課題1：こうかとんと爆弾がぶつかったらGame Over画面を表示
        if kk_rct.colliderect(bb_rct):
            gameover(screen)
            return

        # 背景の描画
        screen.blit(bg_img, [0, 0]) 

        # こうかとんの移動
        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]
        # if key_lst[pg.K_UP]:
        #     sum_mv[1] -= 5
        # if key_lst[pg.K_DOWN]:
        #     sum_mv[1] += 5
        # if key_lst[pg.K_LEFT]:
        #     sum_mv[0] -= 5
        # if key_lst[pg.K_RIGHT]:
        #     sum_mv[0] += 5
        for key, mv in DELTA.items():  # 1
            if key_lst[key]:
                sum_mv[0] += mv[0]  # よこの移動量
                sum_mv[1] += mv[1]  # たての移動量

        kk_rct.move_ip(sum_mv)
        if check_bound(kk_rct) != (True, True):  # 画面外なら
            kk_rct.move_ip(-sum_mv[0], -sum_mv[1])  # 画面外にでない
        screen.blit(kk_img, kk_rct)

        # 演習課題2：爆弾の拡大＆加速 =====

        # 段階 idx（0〜9）を更新：500フレームごとに1段階アップ
        idx = min(tmr // 250, len(r_bb_list) - 1)

        # 段階に応じて爆弾の大きさを変更
        center = bb_rct.center
        bb_img = bb_imgs[idx]
        bb_rct = bb_img.get_rect(center=center)

        # 段階に応じた速度の倍率（加速）
        acc = bb_accs[idx]

        yoko, tate = check_bound(bb_rct)
        if not yoko:  # 横にはみでたら
            vx *= -1
        if not tate:  # 縦にはみでたら
            vy *= -1

        # 加速込みで爆弾を移動させる
        bb_rct.move_ip(vx * acc, vy * acc)
        screen.blit(bb_img, bb_rct)


        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()

import pgzrun
import sys

TILE = 64
WIDTH = 1024
HEIGHT = 768
TITLE = "Alien Adventure"

GRAVITY = 1
JUMP = -19

hero = Actor("alien", (100, 300))
hero.vx = 0
hero.vy = 0
hero.on_ground = False
hero_health = 2
is_invincible = False
invincibility_timer = 0

hero.images_walk = ["alien", "alien_walk"] 
hero.images_idle = ["alien"]
hero.current_images = hero.images_idle
hero.index = 0
hero.anim_timer = 0

platforms = []
gems = []
enemies = []
score = 0

game_state = "MENU"
music_on = False

mouse_pos = (0, 0)

def load_level():
    global platforms
    platforms.clear()
    
    platforms.append(Rect((0, HEIGHT - TILE), (WIDTH, TILE)))


    platforms.append(Rect((100, 600), (200, 20))) 
    platforms.append(Rect((400, 500), (200, 20))) 
    platforms.append(Rect((700, 400), (200, 20)))
    platforms.append(Rect((250, 300), (200, 20)))
    platforms.append(Rect((600, 200), (200, 20)))

    platforms.append(Rect((50, 450), (150, 20)))
    platforms.append(Rect((500, 350), (150, 20)))
    platforms.append(Rect((850, 550), (150, 20)))
    

def init_game():
    global hero, gems, enemies, score, hero_health, is_invincible, invincibility_timer
    hero.pos = (100, HEIGHT - TILE - hero.height / 2)
    hero.vx, hero.vy = 0, 0
    hero.on_ground = False
    hero_health = 2
    is_invincible = False
    invincibility_timer = 0
    score = 0
    
    gems.clear()

    gems.extend([
        Actor("gem", (500, 480)), 
        Actor("gem", (350, 280)), 
        Actor("gem", (700, 180)), 
    ])

    enemies.clear()
    enemy_actor = Actor("enemy")
    
    enemies.extend([
        {"actor": Actor("enemy", (200, 609 - enemy_actor.height/2)), "images":["enemy", "enemy_moving"], "index":0, "timer":0}, 
        {"actor": Actor("enemy", (800, 409 - enemy_actor.height/2)), "images":["enemy", "enemy_moving"], "index":0, "timer":0}, 
    ])
    
    if music_on:
        music.play("anothersong")
        music.set_volume(0.5)

def update():
    if game_state == "PLAYING":
        update_game()

def update_game():
    global score, hero_health, game_state, is_invincible, invincibility_timer
    
    hero.vx = 0
    if keyboard.left:
        hero.vx = -5
        hero.flip_x = True
        hero.current_images = hero.images_walk
    if keyboard.right:
        hero.vx = 5
        hero.flip_x = False
        hero.current_images = hero.images_walk
    if not keyboard.left and not keyboard.right:
        hero.current_images = hero.images_idle 
    
    if hero.on_ground and (keyboard.left or keyboard.right):
        hero.anim_timer += 1
        if hero.anim_timer > 8:
            hero.anim_timer = 0
            hero.index = (hero.index + 1) % len(hero.current_images)
            hero.image = hero.current_images[hero.index]
    else:
        hero.image = hero.current_images[0]

    if keyboard.up and hero.on_ground:
        hero.vy = JUMP
        hero.on_ground = False

    hero.vy += GRAVITY
    hero.x += hero.vx
    hero.y += hero.vy
    hero.on_ground = False

    for p in platforms:
        if hero.colliderect(p) and hero.vy >= 0:
            hero.bottom = p.top
            hero.vy = 0
            hero.on_ground = True
        elif hero.colliderect(p) and hero.vy < 0:
            hero.top = p.bottom
            hero.vy = 0

    gems_to_remove = []
    for g in gems:
        if hero.colliderect(g):
            g.collected = True
            score += 1
            if score >= 3:
                game_state = "WIN"
            gems_to_remove.append(g)
            
    for g in gems_to_remove:
        gems.remove(g)

   
    for e in enemies:
        if hero.colliderect(e["actor"]) and not is_invincible:
            hero_health -= 1
            is_invincible = True
            invincibility_timer = 60 
            if hero_health <= 0:
                game_state = "GAME_OVER"
    
    if is_invincible:
        invincibility_timer -= 1
        if invincibility_timer <= 0:
            is_invincible = False

    # Animação dos inimigos
    for e in enemies:
        e["timer"] += 1
        if e["timer"] > 15:
            e["index"] = (e["index"] + 1) % len(e["images"])
            e["actor"].image = e["images"][e["index"]]
            e["timer"] = 0

# --- Draw ---
def draw():
    screen.fill((120, 180, 255))
    if game_state == "MENU":
        draw_menu()
    elif game_state == "PLAYING":
        draw_game()
    elif game_state == "WIN":
        draw_win()
    elif game_state == "GAME_OVER":
        draw_game_over()

def draw_menu():
    screen.draw.text("Platformer Simples", (WIDTH / 2, 150), center=(WIDTH / 2, 150), fontsize=70, color="white")
    
    rect_start = Rect((WIDTH / 2 - 100, 300), (200, 50))
    rect_exit = Rect((WIDTH / 2 - 100, 400), (200, 50))
    rect_music = Rect((WIDTH / 2 - 100, 500), (200, 50))

    start_color = (0, 200, 0) if not rect_start.collidepoint(mouse_pos) else (0, 255, 0)
    screen.draw.filled_rect(rect_start, start_color)
    screen.draw.text("Iniciar Jogo", rect_start.center, center=rect_start.center, fontsize=40, color="white")

    exit_color = (200, 0, 0) if not rect_exit.collidepoint(mouse_pos) else (255, 0, 0)
    screen.draw.filled_rect(rect_exit, exit_color)
    screen.draw.text("Sair do Jogo", rect_exit.center, center=rect_exit.center, fontsize=40, color="white")
    
    music_text = "Ligar Musica" if not music_on else "Desligar Musica"
    music_color = (0, 0, 200) if not rect_music.collidepoint(mouse_pos) else (0, 0, 255)
    screen.draw.filled_rect(rect_music, music_color)
    screen.draw.text(music_text, rect_music.center, center=rect_music.center, fontsize=40, color="white")

def draw_game():
    for p in platforms:
        screen.draw.filled_rect(p, (100, 50, 0)) 

    for g in gems:
        g.draw()

    for e in enemies:
        e["actor"].draw()

    if not is_invincible or (invincibility_timer % 10 < 5):
        hero.draw()

    screen.draw.text(f"Gems: {score}", (10, 10), fontsize=40, color="black")

    if hero_health == 2:
        screen.blit("heart_full", (WIDTH - 100, 10))
    elif hero_health == 1:
        screen.blit("heart_half", (WIDTH - 100, 10))
    else:
        screen.blit("heart_empty", (WIDTH - 100, 10))

def draw_win():
    screen.fill((0, 200, 0))
    screen.draw.text("VOCE VENCEU!", (WIDTH / 2, HEIGHT / 2), center=(WIDTH / 2, HEIGHT / 2), fontsize=70, color="white")
    screen.draw.text("Pressione ENTER para voltar ao menu", (WIDTH / 2, HEIGHT / 2 + 60), center=(WIDTH / 2, HEIGHT / 2 + 60), fontsize=30, color="white")

def draw_game_over():
    screen.fill((200, 0, 0))
    screen.draw.text("FIM DE JOGO!", (WIDTH / 2, HEIGHT / 2), center=(WIDTH / 2, HEIGHT / 2), fontsize=70, color="white")
    screen.draw.text("Pressione ENTER para voltar ao menu", (WIDTH / 2, HEIGHT / 2 + 60), center=(WIDTH / 2, HEIGHT / 2 + 60), fontsize=30, color="white")



def handle_menu_action(pos):
    global game_state, music_on
    
    rect_start = Rect((WIDTH / 2 - 100, 300), (200, 50))
    rect_exit = Rect((WIDTH / 2 - 100, 400), (200, 50))
    rect_music = Rect((WIDTH / 2 - 100, 500), (200, 50))
    
    if game_state == "MENU":
        if rect_start.collidepoint(pos):
            game_state = "PLAYING"
            init_game()
        elif rect_exit.collidepoint(pos):
            sys.exit()
        elif rect_music.collidepoint(pos):
            music_on = not music_on
            if music_on:
                music.unpause()
            else:
                music.pause()
    elif game_state in ["WIN", "GAME_OVER"]:
        game_state = "MENU"

def on_mouse_move(pos):
    global mouse_pos
    mouse_pos = pos

def on_mouse_down(pos):
    handle_menu_action(pos)

def on_key_down(key):
    if key == keys.RETURN:
        handle_menu_action(mouse_pos)

load_level()
pgzrun.go()
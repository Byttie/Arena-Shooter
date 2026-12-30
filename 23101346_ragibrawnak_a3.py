import math
import random
from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
from OpenGL.GLUT.fonts import GLUT_BITMAP_HELVETICA_18

camera_pos = (0, 500, 500)
fovY = 60
GRID_LENGTH = 600

player_x = 0.0
player_z = 0.0
player_angle = 0.0
gun_angle = 0.0
player_life = 5
game_score = 0
bullets_missed = 0
game_over = False
player_lying = False

camera_x = 0.0
camera_y = 200.0
camera_z = 200.0
camera_angle = 0.0
camera_height = 300.0
first_person_mode = False

cheat_mode = False
cheat_rotation_angle = 0.0 #cheat rotation angle (C mode)
auto_gun_follow = False #auto gun follow (V mode)
cheat_fire_cooldown = 0

enemies = []
NUM_ENEMIES = 5
enemy_collision_cooldown = {}

bullets = []
BULLET_SPEED = 9.0
MAX_BULLET_DISTANCE = 1500.0

GRID_SIZE = 20
GRID_SPACING = 30.0
BOUNDARY_HEIGHT = 60.0

MOVE_SPEED = 3.0
ROTATION_SPEED = 2.0

def draw_text(x, y, text):
    glColor3f(1, 1, 1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(ch))
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def init_enemies():
    global enemies, enemy_collision_cooldown
    enemies = []
    enemy_collision_cooldown = {}
    for i in range(NUM_ENEMIES):
        angle = random.uniform(0, 2 * math.pi)
        distance = random.uniform(240, 450)
        x = math.cos(angle) * distance
        z = math.sin(angle) * distance
        enemies.append({
            'x': x,
            'z': z,
            'y': -0.6,
            'scale': 1.0,
            'scale_direction': 1
        })

def draw_sphere(radius, slices=20, stacks=20):
    quadric = gluNewQuadric()
    gluSphere(quadric, radius, slices, stacks)
    gluDeleteQuadric(quadric)

def draw_cube(size):
    s = size / 2.0
    glBegin(GL_QUADS)
    glVertex3f(-s, -s, s)
    glVertex3f(s, -s, s)
    glVertex3f(s, s, s)
    glVertex3f(-s, s, s)
    glVertex3f(-s, -s, -s)
    glVertex3f(-s, s, -s)
    glVertex3f(s, s, -s)
    glVertex3f(s, -s, -s)
    glVertex3f(-s, s, -s)
    glVertex3f(-s, s, s)
    glVertex3f(s, s, s)
    glVertex3f(s, s, -s)
    glVertex3f(-s, -s, -s)
    glVertex3f(s, -s, -s)
    glVertex3f(s, -s, s)
    glVertex3f(-s, -s, s)
    glVertex3f(s, -s, -s)
    glVertex3f(s, s, -s)
    glVertex3f(s, s, s)
    glVertex3f(s, -s, s)
    glVertex3f(-s, -s, -s)
    glVertex3f(-s, -s, s)
    glVertex3f(-s, s, s)
    glVertex3f(-s, s, -s)
    glEnd()

def draw_player():
    global gun_angle, player_angle, player_lying
    glPushMatrix()
    if game_over and player_lying:
        glRotatef(90, 1, 0, 0)
        glTranslatef(0, 0, -9)
    
    if not first_person_mode or (first_person_mode and cheat_mode and auto_gun_follow):
        glPushMatrix()
        glColor3f(0.0, 0.0, 0.0)
        glTranslatef(0, 23.4, 0)
        draw_sphere(5)
        glPopMatrix()
    
    if not first_person_mode or (first_person_mode and cheat_mode and auto_gun_follow):
        glPushMatrix()
        glColor3f(0.0, 0.5, 0.5)
        glTranslatef(0, 12.9, 0)
        glScalef(10.8, 10.8, 6.3)
        draw_cube(1.0) 
        glPopMatrix()
    
    aim_offset = gun_angle - player_angle
    glPushMatrix()
    glRotatef(aim_offset, 0, 1, 0)

    glPushMatrix() #left hand
    glColor3f(0.8, 0.7, 0.6)
    glTranslatef(6.3, 15.0, 0.0)
    quadric = gluNewQuadric()
    gluCylinder(quadric, 2.1, 1.0, 10.8, 20, 1) 
    gluDeleteQuadric(quadric)
    glPopMatrix()
    
    glPushMatrix() #right hand
    glColor3f(0.8, 0.7, 0.6)
    glTranslatef(-6.3, 15.0, 0.0)
    quadric = gluNewQuadric()
    gluCylinder(quadric, 2.1, 1.0, 10.8, 20, 1) 
    gluDeleteQuadric(quadric)
    glPopMatrix()

    glPushMatrix() #gun
    glColor3f(0.75, 0.75, 0.75)
    glTranslatef(0.0, 15.0, 0.0)
    quadric = gluNewQuadric()
    gluCylinder(quadric, 1.5, 0.0, 18.0, 20, 1)
    gluDeleteQuadric(quadric)
    glPopMatrix()

    glPopMatrix()
    
    if not first_person_mode or (first_person_mode and cheat_mode and auto_gun_follow): #legs
        glPushMatrix()
        glColor3f(0.0, 0.0, 1.0)
        glTranslatef(-4.2, 7.5, 0) 
        glRotatef(90, 1, 0, 0) 
        quadric = gluNewQuadric()
        gluCylinder(quadric, 2.55, 1.2, 7.5, 20, 1)
        gluDeleteQuadric(quadric)
        glPopMatrix()
        
        glPushMatrix()
        glColor3f(0.0, 0.0, 1.0)
        glTranslatef(4.2, 7.5, 0) 
        glRotatef(90, 1, 0, 0)
        quadric = gluNewQuadric()
        gluCylinder(quadric, 2.55, 1.2, 7.5, 20, 1) 
        gluDeleteQuadric(quadric)
        glPopMatrix()
    
    glPopMatrix()

def draw_enemy(x, y, z, scale):
    glPushMatrix()
    glTranslatef(x, y, z)
    glScalef(scale, scale, scale)
    
    glPushMatrix()
    glColor3f(1.0, 0.0, 0.0)
    glTranslatef(0, 9, 0)
    draw_sphere(9)
    glPopMatrix()
    
    glPushMatrix()
    glColor3f(0.0, 0.0, 0.0)
    glTranslatef(0, 21, 0)
    draw_sphere(7.5)
    glPopMatrix()
    
    glPopMatrix()

def draw_grid():
    glPushMatrix()
    glBegin(GL_QUADS)
    for i in range(-GRID_SIZE, GRID_SIZE):
        for j in range(-GRID_SIZE, GRID_SIZE):
            if (i + j) % 2 == 0: #even tile white
                glColor3f(1, 1, 1)
            else:
                glColor3f(0.7, 0.6, 1)
            
            x1 = i * GRID_SPACING
            z1 = j * GRID_SPACING
            x2 = (i + 1) * GRID_SPACING
            z2 = (j + 1) * GRID_SPACING
            
            glVertex3f(x1, 0, z1)
            glVertex3f(x2, 0, z1)
            glVertex3f(x2, 0, z2)
            glVertex3f(x1, 0, z2)
    glEnd()
    
    glPopMatrix()
    
    boundary_pos = GRID_SIZE * GRID_SPACING
    
    glPushMatrix()
    glColor3f(0.0, 0.8, 1.0)
    glTranslatef(0, BOUNDARY_HEIGHT / 2, boundary_pos)
    glScalef(GRID_SIZE * 2 * GRID_SPACING, BOUNDARY_HEIGHT, 3.0)
    draw_cube(1.0)
    glPopMatrix()
    
    glPushMatrix()
    glColor3f(0.2, 0.2, 0.2)
    glTranslatef(0, BOUNDARY_HEIGHT / 2, -boundary_pos)
    glScalef(GRID_SIZE * 2 * GRID_SPACING, BOUNDARY_HEIGHT, 3.0)
    draw_cube(1.0)
    glPopMatrix()
    
    glPushMatrix()
    glColor3f(0.0, 0.8, 0.0)
    glTranslatef(boundary_pos, BOUNDARY_HEIGHT / 2, 0)
    glScalef(3.0, BOUNDARY_HEIGHT, GRID_SIZE * 2 * GRID_SPACING)
    draw_cube(1.0)
    glPopMatrix()
    
    glPushMatrix()
    glColor3f(0.0, 0.0, 1.0)
    glTranslatef(-boundary_pos, BOUNDARY_HEIGHT / 2, 0)
    glScalef(3.0, BOUNDARY_HEIGHT, GRID_SIZE * 2 * GRID_SPACING)
    draw_cube(1.0)
    glPopMatrix()

def draw_bullet(x, y, z):
    glPushMatrix()
    glTranslatef(x, y, z)
    glColor3f(1.0, 1.0, 0.0)
    glScalef(3.0, 3.0, 3.0)
    draw_cube(1.0)
    glPopMatrix()

def check_collision_bullet_enemy(bullet, enemy):
    distance = math.sqrt((bullet['x'] - enemy['x'])**2 + #3d distance between bullet and enemy
                        (bullet['y'] - enemy['y'])**2 + 
                        (bullet['z'] - enemy['z'])**2)
    return distance < 21.0

def check_collision_player_enemy(enemy):
    distance = math.sqrt((player_x - enemy['x'])**2 + #2d distance between player and enemy
                        (player_z - enemy['z'])**2)
    return distance < 24.0

def update_enemies():
    global enemies, player_life, game_over, enemy_collision_cooldown, player_lying
    
    if game_over:
        return
    
    for i, enemy in enumerate(enemies):
        dx = player_x - enemy['x']
        dz = player_z - enemy['z']
        distance = math.sqrt(dx*dx + dz*dz)
        
        if distance > 0.3:
            move_speed = 0.06
            enemy['x'] += (dx / distance) * move_speed
            enemy['z'] += (dz / distance) * move_speed
        
        enemy['scale'] += 0.005 * enemy['scale_direction']
        if enemy['scale'] > 1.2:
            enemy['scale_direction'] = -1
        elif enemy['scale'] < 0.8:
            enemy['scale_direction'] = 1
        
        if i in enemy_collision_cooldown: #if hit then put enemy in a cooldown for 60 frames
            enemy_collision_cooldown[i] -= 1
            if enemy_collision_cooldown[i] <= 0:
                del enemy_collision_cooldown[i]
        
        if check_collision_player_enemy(enemy) and i not in enemy_collision_cooldown:
            player_life -= 1
            print(f"Player hit! Remaining life: {player_life}")
            if player_life <= 0:
                game_over = True
                player_lying = True
            enemy_collision_cooldown[i] = 60
            angle = random.uniform(0, 2 * math.pi) #respawn enemy at a random angle and distance
            distance = random.uniform(240, 450)
            enemy['x'] = math.cos(angle) * distance
            enemy['z'] = math.sin(angle) * distance
            enemy['y'] = -0.6

def fire_bullet():
    global bullets
    
    if game_over:
        return
    
    angle_rad = math.radians(gun_angle)
    bullet = {
        'x': player_x + math.sin(angle_rad) * 15.0, #spawn bullet at the player's position + the angle of the gun
        'y': 9.0,
        'z': player_z + math.cos(angle_rad) * 15.0, #spawn bullet at the player's position + the angle of the gun
        'dx': math.sin(angle_rad) * BULLET_SPEED,
        'dz': math.cos(angle_rad) * BULLET_SPEED,
        'distance': 0.0
    }
    bullets.append(bullet)
    print("Bullet fired!") #boom

def update_bullets():
    global bullets, game_score, bullets_missed, game_over, player_lying
    
    if game_over:
        return
    
    bullets_to_remove = []
    
    for i, bullet in enumerate(bullets):
        bullet['x'] += bullet['dx']
        bullet['z'] += bullet['dz']
        bullet['distance'] += BULLET_SPEED
        
        hit = False
        for enemy in enemies:
            if check_collision_bullet_enemy(bullet, enemy):
                angle = random.uniform(0, 2 * math.pi) #respawn enemy at a random angle and distance
                distance = random.uniform(240, 450)
                enemy['x'] = math.cos(angle) * distance
                enemy['z'] = math.sin(angle) * distance
                enemy['y'] = -0.6
                enemy['scale'] = 1.0
                enemy['scale_direction'] = 1
                
                game_score += 1
                hit = True
                bullets_to_remove.append(i)
                break
        
        arena_limit = GRID_SIZE * GRID_SPACING
        if abs(bullet['x']) > arena_limit or abs(bullet['z']) > arena_limit:
            bullets_missed += 1
            print(f"Bullet missed! Total missed: {bullets_missed}")
            if bullets_missed >= 10:
                game_over = True
                player_lying = True
            bullets_to_remove.append(i)
    
    for i in sorted(bullets_to_remove, reverse=True): #removes bullets correctly from the list
        bullets.pop(i)

def check_enemy_in_sight():
    angle_rad = math.radians(gun_angle)

    origin_x = player_x
    origin_z = player_z
    dir_x = math.sin(angle_rad) #x_direction of the gun
    dir_z = math.cos(angle_rad) #z_direction of the gun

    max_range = GRID_SIZE * GRID_SPACING * 2.0
    base_radius = 10.5

    for enemy in enemies:
        vx = enemy['x'] - origin_x
        vz = enemy['z'] - origin_z

        t = vx * dir_x + vz * dir_z #how far the line of sight is from the enemy
        if t <= 0 or t > max_range:
            continue

        perp_sq = (vx - t * dir_x) ** 2 + (vz - t * dir_z) ** 2 #if line of sight is within the radius of the enemy
        radius = base_radius * enemy.get('scale', 1.0)
        if perp_sq <= radius * radius: #perp_sq distance is less than the radius of the enemy
            return True

    return False

def update_cheat_mode():
    global cheat_rotation_angle, player_angle, cheat_fire_cooldown, gun_angle, first_person_mode, auto_gun_follow
    
    if not cheat_mode or game_over:
        return
    
    cheat_rotation_angle += 2.0
    if cheat_rotation_angle >= 360:
        cheat_rotation_angle = 0
    
    gun_angle = cheat_rotation_angle
    if first_person_mode and not auto_gun_follow:
        player_angle = cheat_rotation_angle

    if cheat_fire_cooldown > 0:
        cheat_fire_cooldown -= 1
    
    if check_enemy_in_sight() and cheat_fire_cooldown == 0:
        fire_bullet()
        cheat_fire_cooldown = 10

def setupCamera():
    global camera_pos, camera_x, camera_y, camera_z, camera_angle, camera_height, first_person_mode, cheat_mode, auto_gun_follow, player_x, player_z, player_angle, gun_angle
    
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(fovY, 1.25, 0.1, 2000)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    
    if first_person_mode:
        if cheat_mode and auto_gun_follow:
            fixed_angle = 0.0
            angle_rad = math.radians(fixed_angle)
            back_distance = 90.0
            cam_height_v = 60.0
            camera_x = player_x - math.sin(angle_rad) * back_distance
            camera_z = player_z - math.cos(angle_rad) * back_distance
            camera_y = cam_height_v
            look_x = player_x #look at the player
            look_z = player_z
            look_y = 12.0
            gluLookAt(camera_x, camera_y, camera_z, look_x, look_y, look_z, 0.0, 1.0, 0.0)
        else:
            view_angle = gun_angle if cheat_mode else player_angle
            angle_rad = math.radians(view_angle)
            head_y = 23.4
            back = -9.0
            up_offset = -1.5
            camera_x = player_x + math.sin(angle_rad) * back
            camera_z = player_z + math.cos(angle_rad) * back
            camera_y = head_y + up_offset
            look_x = player_x + math.sin(angle_rad) * 150
            look_z = player_z + math.cos(angle_rad) * 150
            gluLookAt(camera_x, camera_y, camera_z, look_x, camera_y, look_z, 0.0, 1.0, 0.0)
    else:
        angle_rad = math.radians(camera_angle)
        arena_size = GRID_SIZE * GRID_SPACING
        orbit_radius = arena_size * 1.2 #visibilty of arena
        min_height = 100.0
        max_height = arena_size * 2.0
        cam_y = max(min(camera_height, max_height), min_height)
        camera_x = math.sin(angle_rad) * orbit_radius
        camera_z = math.cos(angle_rad) * orbit_radius
        gluLookAt(camera_x, cam_y, camera_z, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0)
    
    camera_pos = (camera_x, camera_y, camera_z)

def keyboardListener(key, x, y):
    global player_x, player_z, player_angle, cheat_mode, auto_gun_follow, gun_angle
    global camera_height, camera_angle, game_over, player_life, game_score
    global bullets_missed, player_lying, bullets, enemies
    
    key = key.decode('utf-8').lower()
    
    if game_over:
        if key == 'r':
            player_x = 0.0
            player_z = 0.0
            player_angle = 0.0
            player_life = 5
            game_score = 0
            bullets_missed = 0
            game_over = False
            player_lying = False
            bullets = []
            cheat_mode = False
            auto_gun_follow = False
            cheat_rotation_angle = 0.0
            init_enemies()
        return
    
    if key == 'w':
        angle_rad = math.radians(player_angle)
        player_x += math.sin(angle_rad) * MOVE_SPEED
        player_z += math.cos(angle_rad) * MOVE_SPEED
        max_pos = (GRID_SIZE - 1) * GRID_SPACING
        player_x = max(-max_pos, min(max_pos, player_x))
        player_z = max(-max_pos, min(max_pos, player_z))
    elif key == 's':
        angle_rad = math.radians(player_angle)
        player_x -= math.sin(angle_rad) * MOVE_SPEED
        player_z -= math.cos(angle_rad) * MOVE_SPEED
        max_pos = (GRID_SIZE - 1) * GRID_SPACING
        player_x = max(-max_pos, min(max_pos, player_x))
        player_z = max(-max_pos, min(max_pos, player_z))
    elif key == 'a':
        if cheat_mode and first_person_mode:
            return
        player_angle += ROTATION_SPEED
        if player_angle >= 360:
            player_angle -= 360
        if not cheat_mode:
            gun_angle = player_angle
    elif key == 'd':
        if cheat_mode and first_person_mode:
            return
        player_angle -= ROTATION_SPEED
        if player_angle < 0:
            player_angle += 360
        if not cheat_mode:
            gun_angle = player_angle
    elif key == 'c':
        cheat_mode = not cheat_mode
        if cheat_mode:
            cheat_rotation_angle = player_angle
            player_lying = False
            gun_angle = player_angle
        else:
            gun_angle = player_angle
            auto_gun_follow = False
    elif key == 'v':
        if cheat_mode:
            auto_gun_follow = not auto_gun_follow

def specialKeyListener(key, x, y):
    global camera_height, camera_angle
    max_height = GRID_SIZE * GRID_SPACING * 2.0
    min_height = 100.0
    
    if key == GLUT_KEY_UP:
        camera_height += 15.0
        if camera_height > max_height:
            camera_height = max_height
    elif key == GLUT_KEY_DOWN:
        camera_height -= 15.0
        if camera_height < min_height:
            camera_height = min_height
    elif key == GLUT_KEY_LEFT:
        camera_angle -= 5.0
        if camera_angle < 0:
            camera_angle += 360
    elif key == GLUT_KEY_RIGHT:
        camera_angle += 5.0
        if camera_angle >= 360:
            camera_angle -= 360

def mouseListener(button, state, x, y):
    global first_person_mode
    
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        fire_bullet()
    elif button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
        first_person_mode = not first_person_mode

def idle():
    update_enemies()
    update_bullets()
    update_cheat_mode()
    glutPostRedisplay()

def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, 1000, 800)
    
    setupCamera()
    
    draw_grid()
    
    glPushMatrix()
    glTranslatef(player_x, 0, player_z)
    glRotatef(player_angle, 0, 1, 0)
    draw_player()
    glPopMatrix()
    
    for enemy in enemies:
        draw_enemy(enemy['x'], enemy['y'], enemy['z'], enemy['scale'])
    
    for bullet in bullets:
        draw_bullet(bullet['x'], bullet['y'], bullet['z'])
    
    draw_text(10, 770, f"Player Life Remaining: {player_life}")
    draw_text(10, 740, f"Game Score: {game_score}")
    draw_text(10, 710, f"Player Bullet Missed: {bullets_missed}")
    
    if game_over:
        draw_text(400, 400, "GAME OVER!")
        draw_text(380, 370, "Press R to Restart")
    
    if cheat_mode:
        draw_text(10, 30, "CHEAT MODE: ON")
    
    glutSwapBuffers()

def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(1000, 800)
    glutInitWindowPosition(0, 0)
    glutCreateWindow(b"Bullet Frenzy - 3D Game")
    
    glClearColor(0.0, 0.0, 0.0, 1.0)
    glEnable(GL_DEPTH_TEST)
    
    init_enemies()
    
    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)
    
    glutMainLoop()

if __name__ == "__main__":
    main()

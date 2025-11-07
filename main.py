"""main page"""
from random import randint, uniform, choice
from time import time

from enemy import Enemy
from boss import Boss
from squad import SquadManager
from high_scores_screen import screen_scores
from register import (BESTSCORE, NAMEID, PLAYING, SCORE, height, pickle,
                      scores, screen, width)
from variables import (BESTSCOREBEATEN, BESTSCOREPATH, DAMAGE, DAMAGEPATH,
                       DUCKSTATE, HEALING, HEALINGPATH, JUMPING, JUMPPATH,
                       LOST, LOSTPATH, SCORE1000PATH, SCOREPATH,
                       SONICSTANDINGSTATE, SONICSTATE, TIMEJUMP,
                       best_score_rect, best_score_surface, best_score_time,
                       cloud_2_rect, cloud_rect, effect_time, end_font,
                       end_rect, end_surface, end_time, enemies,
                       enemy_bird_surface, enemy_spike_surface, game_over_rect,
                       game_over_surface, grass_2_rect, grass_3_rect,
                       grass_rect, grass_surface, heart_rect, heart_surface,
                       last_score_rect, last_score_surface, palm_2_rect,
                       palm_rect, pseudo_rect, pseudo_surface, restart_rect,
                       restart_surface, rock_surface, score_font,
                       score_live_font, scores_screen_rect,
                       scores_screen_surface, sonic_1_rect, sonic_jump_rect,
                       sonic_jump_surface, sonic_rect, start_jump, states_duck,
                       states_sonic, time_gif, time_gif_duck, time_score_sound,
                       time_spawn, timer, DifficultyCoefficient, ppm_timer,
                       current_PPM, last_5s_score, last_5s_damage, last_5s_dodges,
                       previous_score, previous_damage, previous_dodges, wave_timer, wave_interval,
                       current_music_volume, music_volume_target, current_fog_density, fog_density_target,
                       current_tint_color, tint_color_target, environment_transition_timer)

# Définition des types d'ennemis et leurs attributs de base
enemy_types = {
    "littleMob": {
        "surface": rock_surface,
        "position": (width, height - 200),
        "base_speed": 800,
        "base_health": 1,
        "spawn_weight": 4  # Poids de spawn (plus élevé = plus probable)
    },
    "mediumMob": {
        "surface": states_duck[DUCKSTATE],
        "position": (width, height - 200),
        "base_speed": 850,
        "base_health": 2,
        "spawn_weight": 3
    },
    "bigMob": {
        "surface": enemy_spike_surface,
        "position": (width, height - 200),
        "base_speed": 750,
        "base_health": 3,
        "spawn_weight": 2
    },
    "flyingMob": {
        "surface": enemy_bird_surface,
        "position": (width, 300),
        "base_speed": 900,
        "base_health": 1,
        "spawn_weight": 2
    },
    "eliteMob": {
        "surface": enemy_spike_surface,  # Utiliser une surface différente pour les élites si disponible
        "position": (width, height - 200),
        "base_speed": 950,
        "base_health": 5,
        "spawn_weight": 0  # Débloqué seulement à partir de DifficultyCoefficient >= 2.0
    }
}

# Fonction de génération de vague programmatique
def generate_wave(difficulty_coefficient):
    """Génère une vague d'ennemis basée sur le coefficient de difficulté"""
    # Calcul du nombre d'ennemis dans la vague
    base_enemy_count = 1
    enemy_count = int(base_enemy_count * difficulty_coefficient)
    enemy_count = max(1, min(enemy_count, 5))  # Limiter entre 1 et 5 ennemis par vague
    
    # Ajuster les poids de spawn en fonction de la difficulté
    adjusted_enemy_types = enemy_types.copy()
    
    # Débloquer les ennemis élites à partir de difficulté >= 2.0
    if difficulty_coefficient >= 2.0:
        adjusted_enemy_types["eliteMob"]["spawn_weight"] = 1 + int(difficulty_coefficient - 2.0)
    
    # Ajuster les poids en fonction de la difficulté
    for enemy_type in adjusted_enemy_types.values():
        enemy_type["spawn_weight"] = max(0, enemy_type["spawn_weight"])
    
    # Créer une liste pondérée des types d'ennemis
    weighted_enemy_list = []
    for enemy_type, attributes in adjusted_enemy_types.items():
        weighted_enemy_list.extend([enemy_type] * attributes["spawn_weight"])
    
    # Si la liste est vide, utiliser les ennemis de base
    if not weighted_enemy_list:
        weighted_enemy_list = ["littleMob", "mediumMob", "bigMob", "flyingMob"]
    
    # Générer les ennemis
    generated_enemies = []
    for _ in range(enemy_count):
        # Choisir un type d'ennemi aléatoirement selon les poids
        enemy_type = choice(weighted_enemy_list)
        attributes = adjusted_enemy_types[enemy_type]
        
        # Calculer les attributs ajustés en fonction de la difficulté
        speed_multiplier = 1 + (difficulty_coefficient / 10)
        adjusted_speed = attributes["base_speed"] * speed_multiplier
        adjusted_health = attributes["base_health"] * difficulty_coefficient
        
        # Créer l'ennemi
        enemy = Enemy(
            attributes["surface"].get_rect(topleft=attributes["position"]),
            attributes["surface"],
            enemy_type
        )
        
        # Ajouter les attributs ajustés à l'ennemi
        enemy.health = adjusted_health
        enemy.base_speed = adjusted_speed
        
        generated_enemies.append(enemy)
    
    return generated_enemies

# Fonction pour calculer les cibles environnementales en fonction de la difficulté
def calculate_environment_targets(difficulty_coefficient):
    """Calcule les cibles pour les transitions environnementales basées sur la difficulté"""
    global music_volume_target, fog_density_target, tint_color_target
    
    # Ajuster le volume de la musique
    # Plus la difficulté est élevée, plus la musique est forte
    music_volume_target = 0.18 + (difficulty_coefficient - 1.0) * 0.04
    music_volume_target = min(0.3, music_volume_target)  # Limiter à 0.3
    
    # Ajuster la densité du brouillard
    # Plus la difficulté est élevée, plus le brouillard est dense
    fog_density_target = 0.0 + (difficulty_coefficient - 1.0) * 0.05
    fog_density_target = min(0.2, fog_density_target)  # Limiter à 0.2
    
    # Ajuster la teinte de l'écran
    # Plus la difficulté est élevée, plus l'écran devient rougeâtre
    red_tint = int((difficulty_coefficient - 1.0) * 30)
    red_tint = min(100, red_tint)  # Limiter à 100
    tint_color_target = (red_tint, 0, 0)

# Fonction pour appliquer les transitions environnementales de manière smooth
def apply_environment_transitions():
    """Applique les transitions environnementales de manière smooth"""
    global current_music_volume, current_fog_density, current_tint_color
    
    # Transition smooth pour le volume de la musique
    if abs(current_music_volume - music_volume_target) > 0.01:
        current_music_volume += (music_volume_target - current_music_volume) * 0.1
        pygame.mixer.music.set_volume(current_music_volume)
    
    # Transition smooth pour la densité du brouillard
    if abs(current_fog_density - fog_density_target) > 0.005:
        current_fog_density += (fog_density_target - current_fog_density) * 0.1
    
    # Transition smooth pour la teinte
    if current_tint_color != tint_color_target:
        r = int(current_tint_color[0] + (tint_color_target[0] - current_tint_color[0]) * 0.1)
        g = int(current_tint_color[1] + (tint_color_target[1] - current_tint_color[1]) * 0.1)
        b = int(current_tint_color[2] + (tint_color_target[2] - current_tint_color[2]) * 0.1)
        current_tint_color = (r, g, b)

try:
    import pygame
except ModuleNotFoundError:
    print("""Vous n'avez pas téléchargé le module pygame ! 
        Téléchargez le avec la commande ci-contre : pip install pygame""")
from functions import animate_gif, play_sound

# Initialisation de pygame
pygame.init()
pygame.mixer.init()

# Chargement des musiques
pygame.mixer.music.load("assets/musics/sonic_theme.mp3")
pygame.mixer.music.set_volume(0.18)
pygame.mixer.music.play(-1)  # -1 pour jouer en boucle

# Initialiser les cibles environnementales en fonction du coefficient de difficulté initial
calculate_environment_targets(DifficultyCoefficient)

# Initialisation du gestionnaire de squads
squad_manager = SquadManager()

# Variables pour le système de boss
boss_spawned = False
boss_spawn_score = 5000  # Score à partir duquel le boss apparaît
current_boss = None

while PLAYING:
    # Calcul du PPM toutes les 5 secondes
    current_time = time()
    if current_time - ppm_timer >= 5.0:
        # Calcul du score des dernières 5 secondes
        last_5s_score = SCORE - previous_score
        # Calcul des dégâts des dernières 5 secondes
        last_5s_damage = sonic_1_rect.damage_count - previous_damage
        # Calcul des esquives des dernières 5 secondes
        last_5s_dodges = sonic_1_rect.dodge_count - previous_dodges
        
        # Calcul du PPM
        current_PPM = (last_5s_score * 1.5) + (last_5s_damage * -2.0) + (last_5s_dodges * 1.0)
        
        # Ajustement du coefficient de difficulté
        # Utilisation d'une interpolation linéaire pour un ajustement smooth
        target_difficulty = DifficultyCoefficient
        
        if current_PPM > 0:
            # Augmenter la difficulté
            target_difficulty += current_PPM * 0.01
        else:
            # Diminuer la difficulté
            target_difficulty += current_PPM * 0.02
        
        # Limiter la difficulté entre 1.0 et 5.0
        target_difficulty = max(1.0, min(5.0, target_difficulty))
        
        # Ajustement smooth (interpolation linéaire)
        DifficultyCoefficient += (target_difficulty - DifficultyCoefficient) * 0.1
        
        # Mise à jour des variables précédentes
        previous_score = SCORE
        previous_damage = sonic_1_rect.damage_count
        previous_dodges = sonic_1_rect.dodge_count
        
        # Réinitialiser le timer
        ppm_timer = current_time
        
        # Mettre à jour les cibles environnementales en fonction de la nouvelle difficulté
        calculate_environment_targets(DifficultyCoefficient)
        
        # Affichage des logs pour le test
        print(f"PPM: {current_PPM}, DifficultyCoefficient changed to: {DifficultyCoefficient}")
    
    # Calcul de l'accélération basée sur la difficulté
    ACCELERATION = SCORE / 2 + (DifficultyCoefficient - 1.0) * 100
    ACCELERATION = min(ACCELERATION, 666)
    #####################
    #ACTIONS DES TOUCHES#
    #####################
    for event in pygame.event.get():
        state_game = LOST and time() - end_time > 3
        if event.type == 256:
            PLAYING = False
        elif event.type == 1024:
            width_restrict = end_rect.left < event.pos[0] < end_rect.right
            height_restrict = end_rect.top < event.pos[1] < end_rect.bottom
            score_w_restrict = scores_screen_rect.left < event.pos[0] < scores_screen_rect.right
            score_h_restrict = scores_screen_rect.top < event.pos[1] < scores_screen_rect.bottom
            if width_restrict and height_restrict and state_game:
                end_surface = end_font.render("CLOSE", True, (255, 60, 60))
            else:
                end_surface = end_font.render("CLOSE", True, (0, 0, 0))
            if score_w_restrict and score_h_restrict and state_game:
                scores_screen_surface = end_font.render(
                    "HIGHSCORES", True, (255, 60, 60))
            else:
                scores_screen_surface = end_font.render(
                    "HIGHSCORES", True, (0, 0, 0))
        elif event.type == 1025 and event.button == 1:
            # on presse le bouton close
            if width_restrict and height_restrict and state_game:
                PLAYING = False
            # on presse le bouton highscores
            if score_w_restrict and score_h_restrict and state_game:
                PLAYING = screen_scores(True)
        elif event.type == 768:
            if event.key == 32 and time() - end_time > 3:
                # on peut sauter
                if sonic_jump_rect.on_floor():
                    start_jump = time()
                    JUMPING = True
                    sonic_jump_rect.change_speed(
                        (0, 1300 - ACCELERATION / 2.5))
                    if time() - best_score_time > 0.5:
                        play_sound(JUMPPATH, 0.02)
                if LOST:
                    LOST = False
                    score_timer = time()
                    SCORE = 0
        elif event.type == 769:
            if event.key == 32:
                if ACCELERATION > 500:
                    FALLINGSPEED = 500
                else:
                    FALLINGSPEED = ACCELERATION
                sonic_jump_rect.change_speed((0, -500 - FALLINGSPEED / 1.3))
    ################
    #SYSTEME DE VAGUES#
    ################
    # Génération de vague programmatique
    current_time = time()
    if current_time - wave_timer >= wave_interval and not LOST:
        # Générer une nouvelle vague d'ennemis
        new_enemies = generate_wave(DifficultyCoefficient)
        enemies.extend(new_enemies)
        
        # Ajuster l'intervalle entre les vagues en fonction de la difficulté
        # Plus la difficulté est élevée, plus les vagues sont fréquentes
        wave_interval = max(5.0, 10.0 - (DifficultyCoefficient - 1.0) * 1.0)
        
        # Réinitialiser le timer
        wave_timer = current_time
        
        # Affichage des logs pour le test
        print(f"Nouvelle vague générée ! Difficulté: {DifficultyCoefficient}, Nombre d'ennemis: {len(new_enemies)}")
    
    # Gestion du spawn des coeurs (reste inchangé)
    if time() >= time_spawn + 2.0 + uniform(-0.5, 0.5) and not LOST:
        try:
            CHECKHEART = enemies[len(enemies)-1].category != "heart"
            CHECKHEART2 = enemies[len(enemies)-2].category != "heart"
        except IndexError:
            CHECKHEART = False
        
        # Déterminer la probabilité de spawn d'un coeur en fonction de la santé du joueur
        if sonic_1_rect.health == 1:
            random_heart = randint(1, 25)
        elif sonic_1_rect.health == 2:
            random_heart = randint(1, 55)
        elif sonic_1_rect.health == 3:
            random_heart = randint(1, 100)
        else:
            random_heart = randint(1, 200)
        
        if random_heart == 1 and CHECKHEART and CHECKHEART2:
            enemies.append(Enemy(
                heart_surface.get_rect(topleft=(width, height - randint(200, 700))),
                heart_surface, "heart"))
        
        time_spawn = time()
    
    # Gestion du spawn du boss
    if not boss_spawned and SCORE >= boss_spawn_score and not LOST:
        # Créer le boss avec la difficulté actuelle
        boss_surface = enemy_spike_surface  # Utiliser une surface appropriée pour le boss
        boss_rect = boss_surface.get_rect(topleft=(width + 500, height - 300))
        current_boss = Boss(boss_rect, boss_surface, DifficultyCoefficient)
        boss_spawned = True
        print(f"BOSS spawned at DiffCo: {DifficultyCoefficient}, HP set to: {current_boss.health}")

    # tick de la frame
    tick = timer.tick(200) / 1000
    
    # Appliquer les transitions environnementales
    apply_environment_transitions()
    
    ###################################
    #LES FONDS --> LES DEGATS ET HEALS#
    ###################################
    # on affiche l'effet visuel de dégats(fond rouge)
    # pendant 0.25s, et de HEALING (fond vert) (default : blanc)
    effect_delay = time() - effect_time
    if DAMAGE and effect_delay < 0.25:
        screen.fill((255, 100, 100))
    elif HEALING and effect_delay < 0.25:
        screen.fill((100, 255, 100))
    else:
        screen.fill((135, 206, 235))
        effect_time = time()
        DAMAGE = False
        HEALING = False
    
    ############
    #LES SCORES#
    ############
    # si on a pas perdu on affiche le score actuel, sinon le last score
    if not LOST:
        SCORE = int(round((time() - score_timer) * 10, 0))
        if BESTSCOREBEATEN:
            score_surface = score_live_font.render(f"{SCORE}", True, (255, 195, 36))
        else:
            score_surface = score_live_font.render(f"{SCORE}", True, (0, 0, 0))
    if BESTSCORE < SCORE:
        BESTSCORE = SCORE
        if not BESTSCOREBEATEN:
            play_sound(BESTSCOREPATH, 0.05)
            best_score_time = time()
        BESTSCOREBEATEN = True
    ############
    #ON A PERDU#
    ############
    if sonic_1_rect.health == 0:
        for i in range(len(enemies)):
            enemies.pop(0)
        LOST = True
        BESTSCOREBEATEN = False
        LASTSCORE = SCORE
        last_score_surface = score_font.render(
            f"Last score : {LASTSCORE}", True, (0, 0, 0))
        best_score_surface = score_font.render(
            f"Best score : {BESTSCORE}", True, (0, 0, 0))
        sonic_1_rect.health = 3
        play_sound(LOSTPATH, 0.06)
        end_time = time()
        scores[NAMEID] = BESTSCORE
        with open("best_score.pickle", "wb") as f:
            pickle.dump(scores, f)

    ############
    #LES DECORS#
    ############
    if not LOST:
        grass_rect.animate(mobs_speed, 0, tick, screen)
        grass_2_rect.animate(mobs_speed, 0, tick, screen)
        grass_3_rect.animate(mobs_speed, 0, tick, screen)
        cloud_rect.animate(620, 0, tick, screen)
        cloud_2_rect.animate(550, 0, tick, screen)
        palm_rect.animate(475, 0, tick, screen)
        palm_2_rect.animate(475, 0, tick, screen)
    else:
        cloud_rect.animate(160, 0, tick, screen)
        cloud_2_rect.animate(70, 0, tick, screen)
        palm_rect.position = (width / 4, height - 200)
        palm_2_rect.position = (width / 1.3, height - 200)
        palm_rect.animate(0, 0, tick, screen)
        palm_2_rect.animate(0, 0, tick, screen)

    ##############
    #LES ENNEMIES#
    ##############
    enemies_to_pop = []
    for enemy in enemies:
        if not enemy.moving():
            enemy.run(mobs_speed)
        enemy.change_position(tick)
        # si un coeur touche sonic
        if enemy.rect.colliderect(sonic_jump_rect.rect) and enemy.category == "heart":
            if time() - best_score_time > 0.5:
                play_sound(HEALINGPATH, 0.1)
            if sonic_1_rect.health < 6:
                sonic_1_rect.health += 1
            HEALING = True
            enemies_to_pop.append(enemies.index(enemy))
        # si un ennemie touche sonic ...
        elif enemy.rect.colliderect(sonic_jump_rect.rect):
            if time() - best_score_time > 0.5:
                play_sound(DAMAGEPATH, 0.1)
            DAMAGE = True
            sonic_1_rect.health -= 1
            enemies_to_pop.append(enemies.index(enemy))
        # si un ennemie atteind le mur
        elif enemy.enemy_restriction():
            enemies_to_pop.append(enemies.index(enemy))

        ####################
        #AFFICHAGE DES MOBS#
        ####################
        if enemy.category != "mediumMob":
            enemy.display(screen)
        else:
            screen.blit(states_duck[DUCKSTATE], enemy.rect)
            delay_gif = time() - time_gif_duck
            time_gif_duck, DUCKSTATE = animate_gif(
                0.08, 2, time_gif_duck, DUCKSTATE)
    for i in enemies_to_pop:
        enemies.pop(i)
    
    # Gestion du boss
    if boss_spawned and current_boss and not LOST:
        # Mettre à jour le boss
        game_state = {
            "player": sonic_jump_rect,
            "current_time": time(),
            "delta_time": tick,
            "enemies": enemies
        }
        current_boss.update(game_state)
        
        # Vérifier la collision entre le boss et le joueur
        if current_boss.rect.colliderect(sonic_jump_rect.rect):
            if time() - best_score_time > 0.5:
                play_sound(DAMAGEPATH, 0.1)
            DAMAGE = True
            sonic_1_rect.health -= 1
        
        # Afficher le boss
        current_boss.display(screen)
        
        # Vérifier si le boss est mort
        if current_boss.health <= 0:
            boss_spawned = False
            current_boss = None
            print("BOSS defeated!")

    # Mise à jour du gestionnaire de squads
    squad_manager.update(tick)
    
    #################
    #GESTION DU SAUT#
    #################
    # si on est en cours de saut -> on change la position, sinon on redescend
    if time() - start_jump < TIMEJUMP:
        sonic_jump_rect.change_position(tick)
    else:
        sonic_jump_rect.change_speed((0, -1300 - ACCELERATION))
        start_jump = time()
    ############
    #LES TEXTES#
    ############
    if LOST:
        screen.blit(end_surface, end_rect)
        screen.blit(scores_screen_surface, scores_screen_rect)
        screen.blit(last_score_surface, last_score_rect)
        screen.blit(best_score_surface, best_score_rect)
        screen.blit(pseudo_surface, pseudo_rect)
        # playMusic(mainMusic)
    elif not LOST:
        score_rect = score_surface.get_rect(topright=(width, 10))
        screen.blit(score_surface, score_rect)

    if SCORE % 100 == 0 and SCORE != 0 and SCORE % 1000 != 0 and time() - time_score_sound > 0.2:
        play_sound(SCOREPATH, 0.03)
        time_score_sound = time()
    elif SCORE % 1000 == 0 and SCORE != 0 and time() - time_score_sound > 0.2:
        play_sound(SCORE1000PATH, 0.05)
        time_score_sound = time()

    ########
    #LES PV#
    ########
    # affichage du coeur en fonction des pv de sonic
    if not LOST:
        for i in range(sonic_1_rect.health):
            screen.blit(heart_surface, (heart_rect[0] + i*100, heart_rect[1]))

    ####################
    #AFFICHAGE DU PERSO#
    ####################
    # on restreint les positions de sonic
    sonic_jump_rect.sonic_pos_restriction(sonic_rect)
    # si la speed est passé à 0 -> le saut n'est plus actif
    if sonic_jump_rect.speed[1] == 0:
        JUMPING = False

    if sonic_jump_rect.speed[1] < 0:
        sonic_jump_rect.change_speed((0, -50))

    # si on saute on affiche sonicJump
    if JUMPING and not LOST:
        sonic_jump_rect.change_speed((0, -3))
        screen.blit(sonic_jump_surface, sonic_jump_rect.rect)
    # si on a pas perdu on affiche le gif sonic qui court
    elif not LOST:
        # affichage du gif à la main
        screen.blit(states_sonic[0][SONICSTATE], (100, height - 200 - 144))
        speed_gif = 0.2 - ACCELERATION / 2000 if ACCELERATION < 300 else 0.07
        time_gif, SONICSTATE = animate_gif(speed_gif, 4, time_gif, SONICSTATE)
    # sinon on affiche sonic standing
    else:
        if time() - end_time < 3:
            screen.fill((255, 255, 255))
            screen.blit(game_over_surface, game_over_rect)
        else:
            screen.blit(
                states_sonic[1][SONICSTANDINGSTATE],
                (100, height - 200 - 248)
            )
            screen.blit(restart_surface, restart_rect)
            time_gif, SONICSTANDINGSTATE = animate_gif(
                0.3, 2, time_gif, SONICSTANDINGSTATE)
            screen.blit(grass_surface, grass_surface.get_rect(
                topright=(width, height - 200)))
            screen.blit(grass_surface, grass_surface.get_rect(
            topleft=(0, height - 200)))
    
    # Appliquer l'effet de teinte en fonction de la difficulté
    if current_tint_color != (0, 0, 0):
        tint_surface = pygame.Surface(screen.get_size())
        tint_surface.set_alpha(50)  # Opacité de la teinte
        tint_surface.fill(current_tint_color)
        screen.blit(tint_surface, (0, 0))
    
    # Appliquer l'effet de brouillard en fonction de la difficulté
    if current_fog_density > 0:
        fog_surface = pygame.Surface(screen.get_size())
        fog_color = (200, 200, 200)
        fog_surface.fill(fog_color)
        fog_surface.set_alpha(int(current_fog_density * 255))
        screen.blit(fog_surface, (0, 0))
    pygame.display.flip()
pygame.display.quit()

"""Class Boss"""
import pygame
from random import randint, choice
from entity import Entity
from behavior_tree import *


class Boss(Entity):
    """init a boss"""
    def __init__(self, rect, surface, difficulty_coefficient):
        Entity.__init__(self, rect)
        self.category = "boss"
        self.surface = surface
        self.speed = (0, 0)
        self.position = self.rect.topleft
        
        # Attributs pour le système de difficulté
        self.difficulty_coefficient = difficulty_coefficient
        self.base_health = 100
        self.base_attack = 10
        self.base_speed = 500
        
        # Ajuster les attributs en fonction de la difficulté
        self.max_health = self.base_health * difficulty_coefficient
        self.health = self.max_health
        self.attack = self.base_attack * difficulty_coefficient
        self.base_speed = self.base_speed * (1 + difficulty_coefficient / 10)
        
        # Compteur de dégâts reçus
        self.damage_taken = 0
        
        # Behavior Tree attributes
        self.behavior_tree = None
        self.current_behavior = None
        self.game_state = None
        
        # Boss phase system
        self.current_phase = 1
        self.phase_2_threshold = self.max_health * 0.5
        self.phase_3_threshold = self.max_health * 0.2
        
        # Initialize behavior tree based on current phase
        self._setup_behavior_tree()
        
        # Log for testing
        print(f"BOSS spawned at DiffCo: {self.difficulty_coefficient}, HP set to: {self.health}")

    def enemy_restriction(self):
        """return true if enemy left his rect restriction"""
        height, _ = self.position
        width = self.rect.size[0]
        if height + width < 0:
            return True
        return False

    def display(self, screen):
        """displaying the boss"""
        screen.blit(self.surface, self.rect)
        
        # Afficher la barre de vie du boss
        bar_width = 300
        bar_height = 20
        bar_x = self.rect.centerx - bar_width // 2
        bar_y = self.rect.top - 30
        
        # Barre de fond
        pygame.draw.rect(screen, (100, 100, 100), (bar_x, bar_y, bar_width, bar_height))
        
        # Barre de vie
        health_percentage = self.health / self.max_health
        health_bar_width = int(bar_width * health_percentage)
        pygame.draw.rect(screen, (255, 0, 0), (bar_x, bar_y, health_bar_width, bar_height))

    def moving(self):
        """verif if moving"""
        return self.speed != (0, 0)

    def _setup_behavior_tree(self):
        """Set up the behavior tree based on current phase"""
        if self.current_phase == 1:
            # Phase 1: Basic attacks and movement
            self.behavior_tree = Sequence([
                Sequence([
                    IsPlayerClose(200),
                    BasicAttack()
                ]),
                Patrol((self.position[0] - 300, self.position[1]), 
                      (self.position[0] + 300, self.position[1]))
            ])
        elif self.current_phase == 2:
            # Phase 2: More aggressive attacks and faster movement
            self.behavior_tree = Sequence([
                Selector([
                    Sequence([
                        IsPlayerClose(150),
                        AdvancedAttack()
                    ]),
                    Sequence([
                        IsPlayerFar(150),
                        ChargeAttack()
                    ])
                ]),
                MoveToPlayer()
            ])
        elif self.current_phase == 3:
            # Phase 3: Berserk mode - rapid attacks and high speed
            self.behavior_tree = Sequence([
                Selector([
                    Sequence([
                        IsPlayerClose(100),
                        BerserkAttack()
                    ]),
                    Sequence([
                        IsPlayerFar(100),
                        RapidFireAttack()
                    ])
                ]),
                MoveToPlayer()
            ])

    def run_behavior_tree(self, game_state):
        """Run the behavior tree"""
        if self.behavior_tree:
            self.game_state = game_state
            status = self.behavior_tree.run(self, game_state)
            return status
        return FAILURE

    def update(self, game_state):
        """Update boss state"""
        # Vérifier si la phase doit changer
        self._check_phase()
        
        # Run behavior tree
        self.run_behavior_tree(game_state)
        
        # Update position based on speed
        if self.moving():
            self.position = (self.position[0] + self.speed[0] * game_state["delta_time"],
                           self.position[1] + self.speed[1] * game_state["delta_time"])
            self.rect.topleft = self.position

    def _check_phase(self):
        """Check if the boss should transition to a new phase"""
        if self.current_phase == 1 and self.health <= self.phase_2_threshold:
            self.current_phase = 2
            self._setup_behavior_tree()
            print(f"BOSS entered phase 2! HP: {self.health}/{self.max_health}")
        elif self.current_phase == 2 and self.health <= self.phase_3_threshold:
            self.current_phase = 3
            self._setup_behavior_tree()
            print(f"BOSS entered phase 3 (BERSERK)! HP: {self.health}/{self.max_health}")

    def take_damage(self, damage):
        """Take damage"""
        self.health -= damage
        self.damage_taken += damage
        self.health = max(0, self.health)

    def run(self, speed):
        """animate the boss"""
        # Boss has its own movement logic handled by behavior tree
        pass

# Boss-specific behavior tree nodes

class BasicAttack(Node):
    """Basic attack for phase 1"""
    def run(self, boss, game_state):
        player = game_state["player"]
        enemy_pos = boss.position
        player_pos = player.position
        
        distance = ((player_pos[0] - enemy_pos[0]) ** 2 + (player_pos[1] - enemy_pos[1]) ** 2) ** 0.5
        
        if distance < 150:
            print(f"BOSS {id(boss)} used Basic Attack!")
            return SUCCESS
        
        return FAILURE

class AdvancedAttack(Node):
    """Advanced attack for phase 2"""
    def run(self, boss, game_state):
        player = game_state["player"]
        enemy_pos = boss.position
        player_pos = player.position
        
        distance = ((player_pos[0] - enemy_pos[0]) ** 2 + (player_pos[1] - enemy_pos[1]) ** 2) ** 0.5
        
        if distance < 120:
            print(f"BOSS {id(boss)} used Advanced Attack!")
            return SUCCESS
        
        return FAILURE

class ChargeAttack(Node):
    """Charge attack for phase 2"""
    def run(self, boss, game_state):
        player = game_state["player"]
        enemy_pos = boss.position
        player_pos = player.position
        
        distance = ((player_pos[0] - enemy_pos[0]) ** 2 + (player_pos[1] - enemy_pos[1]) ** 2) ** 0.5
        
        if distance > 150 and distance < 300:
            print(f"BOSS {id(boss)} used Charge Attack!")
            # Move towards player quickly
            dx = player_pos[0] - enemy_pos[0]
            dy = player_pos[1] - enemy_pos[1]
            
            if distance > 0:
                dx /= distance
                dy /= distance
            
            speed = boss.base_speed * 0.02
            boss.change_speed((dx * speed, dy * speed))
            return SUCCESS
        
        return FAILURE

class BerserkAttack(Node):
    """Berserk attack for phase 3"""
    def run(self, boss, game_state):
        player = game_state["player"]
        enemy_pos = boss.position
        player_pos = player.position
        
        distance = ((player_pos[0] - enemy_pos[0]) ** 2 + (player_pos[1] - enemy_pos[1]) ** 2) ** 0.5
        
        if distance < 100:
            print(f"BOSS {id(boss)} used Berserk Attack!")
            return SUCCESS
        
        return FAILURE

class RapidFireAttack(Node):
    """Rapid fire attack for phase 3"""
    def run(self, boss, game_state):
        player = game_state["player"]
        enemy_pos = boss.position
        player_pos = player.position
        
        distance = ((player_pos[0] - enemy_pos[0]) ** 2 + (player_pos[1] - enemy_pos[1]) ** 2) ** 0.5
        
        if distance > 100:
            print(f"BOSS {id(boss)} used Rapid Fire Attack!")
            return SUCCESS
        
        return FAILURE
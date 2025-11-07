"""Class enemy"""
from random import randint, choice
from entity import Entity
from behavior_tree import *
from squad import SquadManager


class Enemy(Entity):
    """init an enemy"""
    def __init__(self, rect, surface, category):
        Entity.__init__(self, rect)
        self.category = category
        self.surface = surface
        self.speed = (0,0)
        self.position = self.rect.topleft
        # Attributs pour le système de difficulté
        self.health = 1
        self.max_health = 1
        self.base_speed = 800
        # Compteur de dégâts reçus
        self.damage_taken = 0
        # Behavior Tree attributes
        self.behavior_tree = None
        self.current_behavior = None
        self.game_state = None
        # Squad system attributes
        self.squad = None
        self.squad_manager = None
        self.message_queue = []
        self.target_formation_pos = None
        # Initialize behavior tree based on enemy type
        self._setup_behavior_tree()

    def enemy_restriction(self):
        """return true if enemy left his rect restriction"""
        height,_ = self.position
        width = self.rect.size[0]
        if self.category == "grass":
            if height + width < 0:
                return True
        else:
            if height + width < 0:
                return True
        return False

    def display(self, screen):
        """displaying the enemy"""
        screen.blit(self.surface, self.rect)

    def moving(self):
        """verif if moving"""
        return self.speed != (0,0)

    def _setup_behavior_tree(self):
        """Set up the behavior tree based on enemy type"""
        if self.category == "eliteMob":
            # Elite enemy behavior tree (leader)
            self.behavior_tree = Sequence([
                IsLeader(),
                Sequence([
                    IsPlayerClose(200),
                    SetSuppressionMode(),
                    SuppressPlayer(),
                    Wait(2.0)
                ]),
                ClearSuppressionMode(),
                Sequence([
                    IsPlayerClose(150),
                    AttackPlayer()
                ]),
                MoveToPlayer()
            ])
        elif self.category == "flyingMob":
            # Flying enemy behavior tree
            self.behavior_tree = Selector([
                Sequence([
                    HasLowHealth(),
                    Flee()
                ]),
                Sequence([
                    IsPlayerClose(150),
                    AttackPlayer()
                ]),
                Patrol((self.position[0] - 200, self.position[1]), 
                      (self.position[0] + 200, self.position[1]))
            ])
        else:
            # Regular enemy behavior tree
            self.behavior_tree = Selector([
                Sequence([
                    HasLowHealth(),
                    Flee()
                ]),
                Sequence([
                    IsSquadSuppressing(),
                    FlankPlayer()
                ]),
                Sequence([
                    FollowLeader(),
                    Wait(0.5)
                ]),
                Sequence([
                    IsPlayerClose(100),
                    AttackPlayer()
                ]),
                Patrol((self.position[0] - 150, self.position[1]), 
                      (self.position[0] + 150, self.position[1]))
            ])

    def run_behavior_tree(self, game_state):
        """Run the behavior tree"""
        if self.behavior_tree:
            self.game_state = game_state
            status = self.behavior_tree.run(self, game_state)
            return status
        return FAILURE

    def receive_message(self, message, sender):
        """Receive a message from another enemy"""
        self.message_queue.append((message, sender))
        # Process message immediately for critical commands
        if message.startswith("tactical_state:"):
            state = message.split(":")[1]
            self.current_behavior = state
            print(f"Enemy {id(self)} received tactical state: {state}")
        elif message.startswith("target_position:"):
            pos = eval(message.split(":")[1])
            self.target_formation_pos = pos
            print(f"Enemy {id(self)} received target position: {pos}")

    def update(self, game_state):
        """Update enemy state"""
        # Process messages
        while self.message_queue:
            message, sender = self.message_queue.pop(0)
            self.receive_message(message, sender)
        
        # Run behavior tree
        self.run_behavior_tree(game_state)
        
        # Update position based on speed
        if self.moving():
            self.position = (self.position[0] + self.speed[0] * game_state["delta_time"],
                           self.position[1] + self.speed[1] * game_state["delta_time"])
            self.rect.topleft = self.position

    def run(self ,speed):
        """animate the mob"""
        if self.category == "flyingMob":
            self.change_speed(
                        (
                        speed + speed*0.05,choice([randint(int(-400+speed * 0.3),
                        int(-300+speed * 0.3)
                        ),
                        randint(
                                int(-120+speed * 0.1),
                                int(100+speed * 0.1))]
                            )
                        )
                    )
        elif self.category == "heart":
            self.change_speed((speed + randint(0,500),0))
        elif self.category == "mediumMob":
            self.change_speed((speed + speed*0.05,0))
        else:
            self.change_speed((speed,0))
    
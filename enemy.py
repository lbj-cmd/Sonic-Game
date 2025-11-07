"""Class enemy"""
from random import randint, choice
from entity import Entity
from behavior_tree import create_basic_enemy_behavior_tree
from machine_learning import PlayerPatternLearner, QLearningAgent, GroupIntelligence
from emotion_system import AIEffectsCombiner
import uuid

# 全局群体智能系统
group_intelligence = GroupIntelligence()

class Enemy(Entity):
    """init an enemy"""
    def __init__(self, rect, surface, category):
        Entity.__init__(self, rect)
        self.category = category
        self.surface = surface
        self.speed = (0,0)
        self.position = self.rect.topleft
        
        # AI系统初始化
        self.enemy_id = str(uuid.uuid4())[:8]  # 唯一ID
        self.behavior_tree = create_basic_enemy_behavior_tree()  # 行为树
        self.pattern_learner = PlayerPatternLearner(self.enemy_id)  # 模式学习
        self.q_learning_agent = QLearningAgent(self.enemy_id)  # Q学习
        self.effects_combiner = AIEffectsCombiner()  # 情绪和难度系统
        
        # AI相关属性
        self.health = 100
        self.max_health = 100
        self.attack_cooldown = 0
        self.patrol_points = []
        self.current_patrol_target = None
        self.role = "basic"
        self.target = None
        self.last_attacked = False
        self.last_damaged = False
        
        # 添加到群体智能系统
        group_intelligence.add_enemy(self)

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
    
    def update_ai(self, player, environment, current_time):
        """更新AI决策和行为"""
        # 更新情绪和难度系统
        self.effects_combiner.update(self, player, environment, current_time)
        
        # 获取组合效果
        ai_effects = self.effects_combiner.get_combined_effects()
        
        # 执行行为树
        bt_result = self.behavior_tree.execute(self, player, environment)
        
        # 机器学习：观察玩家行为
        self.learn_player_patterns(player)
        
        # Q学习更新
        self.update_q_learning(player, environment)
        
        # 应用AI效果
        self.apply_ai_effects(ai_effects)
        
        return bt_result
    
    def learn_player_patterns(self, player):
        """学习玩家行为模式"""
        # 简单的玩家动作检测
        if hasattr(player, 'velocity'):
            if player.velocity[0] > 0:
                action = "right"
            elif player.velocity[0] < 0:
                action = "left"
            elif player.velocity[1] < 0:
                action = "jump"
            else:
                action = "idle"
            
            # 观察玩家动作
            self.pattern_learner.observe_player_action(action)
            
            # 预测玩家下一步动作
            prediction = self.pattern_learner.predict_next_action()
            if prediction:
                response = self.pattern_learner.get_best_response(prediction)
                self.adjust_behavior_based_on_prediction(response)
    
    def adjust_behavior_based_on_prediction(self, response):
        """根据预测调整行为"""
        if response == "move_right":
            self.change_speed((2, 0))
        elif response == "move_left":
            self.change_speed((-2, 0))
        elif response == "prepare_attack":
            self.attack_cooldown = max(0, self.attack_cooldown - 5)
        elif response == "jump_attack":
            self.change_speed((0, -3))
    
    def update_q_learning(self, player, environment):
        """更新Q学习"""
        # 获取当前状态
        current_state = self.q_learning_agent.get_state(self, player, environment)
        
        # 可能的动作
        possible_actions = ["attack", "chase", "patrol", "flee"]
        
        # 选择动作
        action = self.q_learning_agent.choose_action(current_state, possible_actions)
        
        # 执行动作
        self.perform_q_action(action, player, environment)
        
        # 获取奖励
        reward = self.q_learning_agent.get_reward(self, player, environment)
        
        # 获取下一个状态
        next_state = self.q_learning_agent.get_state(self, player, environment)
        
        # 更新Q-table
        self.q_learning_agent.update_q_table(current_state, action, reward, next_state, possible_actions)
    
    def perform_q_action(self, action, player, environment):
        """执行Q学习选择的动作"""
        if action == "attack":
            if self.attack_cooldown <= 0:
                self.attack_player(player)
        elif action == "chase":
            self.chase_player(player)
        elif action == "patrol":
            self.patrol()
        elif action == "flee":
            self.flee_from_player(player)
    
    def attack_player(self, player):
        """攻击玩家"""
        if hasattr(player, 'health'):
            player.health -= 10
            self.last_attacked = True
        self.attack_cooldown = 60
    
    def chase_player(self, player):
        """追击玩家"""
        dx = player.rect.centerx - self.rect.centerx
        dy = player.rect.centery - self.rect.centery
        speed = 3
        
        if dx > 0:
            self.change_speed((speed, 0))
        elif dx < 0:
            self.change_speed((-speed, 0))
        
        if dy > 0:
            self.change_speed((0, speed))
        elif dy < 0:
            self.change_speed((0, -speed))
    
    def patrol(self):
        """巡逻"""
        if not self.patrol_points:
            self.patrol_points = [(randint(100, 700), randint(100, 500)) for _ in range(3)]
        
        if not self.current_patrol_target:
            self.current_patrol_target = self.patrol_points.pop(0)
        
        target_x, target_y = self.current_patrol_target
        dx = target_x - self.rect.centerx
        dy = target_y - self.rect.centery
        
        if abs(dx) < 5 and abs(dy) < 5:
            self.current_patrol_target = None
            return
        
        speed = 2
        if dx > 0:
            self.change_speed((speed, 0))
        elif dx < 0:
            self.change_speed((-speed, 0))
        
        if dy > 0:
            self.change_speed((0, speed))
        elif dy < 0:
            self.change_speed((0, -speed))
    
    def flee_from_player(self, player):
        """逃离玩家"""
        dx = self.rect.centerx - player.rect.centerx
        dy = self.rect.centery - player.rect.centery
        speed = 4
        
        if dx > 0:
            self.change_speed((speed, 0))
        elif dx < 0:
            self.change_speed((-speed, 0))
        
        if dy > 0:
            self.change_speed((0, speed))
        elif dy < 0:
            self.change_speed((0, -speed))
    
    def apply_ai_effects(self, effects):
        """应用AI效果，包括情绪和难度的影响"""
        # 应用速度乘数
        if hasattr(self, 'base_speed'):
            self.speed = (self.base_speed[0] * effects["speed_multiplier"], 
                        self.base_speed[1] * effects["speed_multiplier"])
        else:
            self.base_speed = self.speed
        
        # 应用攻击伤害乘数
        self.attack_damage_multiplier = effects["attack_damage_multiplier"]
        
        # 应用生命值乘数
        if hasattr(self, 'base_max_health'):
            self.max_health = self.base_max_health * effects["enemy_health_multiplier"]
        else:
            self.base_max_health = self.max_health
            self.max_health = self.base_max_health * effects["enemy_health_multiplier"]
        
        # 应用攻击冷却效果
        if "attack_cooldown_multiplier" in effects:
            if hasattr(self, 'base_attack_cooldown'):
                self.attack_cooldown = self.base_attack_cooldown * effects["attack_cooldown_multiplier"]
            else:
                self.base_attack_cooldown = self.attack_cooldown
                self.attack_cooldown = self.base_attack_cooldown * effects["attack_cooldown_multiplier"]
    
    def get_ai_state(self):
        """获取AI状态信息"""
        return {
            "emotion_state": self.effects_combiner.get_current_emotion_state(),
            "difficulty_level": self.effects_combiner.get_difficulty_level(),
            "health": self.health,
            "max_health": self.max_health,
            "attack_cooldown": self.attack_cooldown,
            "role": self.role,
            "target": self.target
        }

# 群体智能相关函数
def get_group_strategy():
    """获取群体策略"""
    return group_intelligence.get_group_strategy()

def coordinate_group_attack(player):
    """协调群体攻击"""
    group_intelligence.coordinate_attack(player)

def assign_enemy_roles():
    """分配敌人角色"""
    group_intelligence.assign_roles()
    
"""Behavior Tree implementation for AI system"""

# 行为树节点类型
class Node:
    """Base class for all behavior tree nodes"""
    def __init__(self):
        self.parent = None
    
    def execute(self, enemy, player, environment):
        """Execute the node's logic"""
        pass

class CompositeNode(Node):
    """Base class for composite nodes (nodes with children)"""
    def __init__(self):
        super().__init__()
        self.children = []
    
    def add_child(self, node):
        """Add a child node"""
        node.parent = self
        self.children.append(node)

class Selector(CompositeNode):
    """Selector node: executes children in order until one succeeds"""
    def execute(self, enemy, player, environment):
        for child in self.children:
            result = child.execute(enemy, player, environment)
            if result == "SUCCESS":
                return "SUCCESS"
        return "FAILURE"

class Sequence(CompositeNode):
    """Sequence node: executes children in order until one fails"""
    def execute(self, enemy, player, environment):
        for child in self.children:
            result = child.execute(enemy, player, environment)
            if result == "FAILURE":
                return "FAILURE"
        return "SUCCESS"

class DecoratorNode(Node):
    """Base class for decorator nodes (nodes with one child)"""
    def __init__(self, child):
        super().__init__()
        self.child = child
        child.parent = self

class Inverter(DecoratorNode):
    """Inverter node: inverts the result of its child"""
    def execute(self, enemy, player, environment):
        result = self.child.execute(enemy, player, environment)
        if result == "SUCCESS":
            return "FAILURE"
        elif result == "FAILURE":
            return "SUCCESS"
        return result

class ConditionNode(Node):
    """Base class for condition nodes"""
    def __init__(self, condition_func):
        super().__init__()
        self.condition_func = condition_func
    
    def execute(self, enemy, player, environment):
        if self.condition_func(enemy, player, environment):
            return "SUCCESS"
        return "FAILURE"

class ActionNode(Node):
    """Base class for action nodes"""
    def __init__(self, action_func):
        super().__init__()
        self.action_func = action_func
    
    def execute(self, enemy, player, environment):
        result = self.action_func(enemy, player, environment)
        return result

# 行为树构建器
class BehaviorTree:
    """Behavior Tree class"""
    def __init__(self, root_node):
        self.root = root_node
    
    def execute(self, enemy, player, environment):
        """Execute the behavior tree"""
        return self.root.execute(enemy, player, environment)

# 条件函数

def is_player_in_range(enemy, player, environment, range_distance):
    """Check if player is within a certain range"""
    distance = ((enemy.rect.centerx - player.rect.centerx) ** 2 + 
                (enemy.rect.centery - player.rect.centery) ** 2) ** 0.5
    return distance <= range_distance

def is_player_visible(enemy, player, environment):
    """Check if player is visible (no obstacles)"""
    # 简单实现：假设没有障碍物
    return True

def is_enemy_healthy(enemy, player, environment):
    """Check if enemy has enough health"""
    return hasattr(enemy, 'health') and enemy.health > 0.5 * enemy.max_health

def is_enemy_low_health(enemy, player, environment):
    """Check if enemy has low health"""
    return hasattr(enemy, 'health') and enemy.health <= 0.3 * enemy.max_health

def is_attack_cooldown_ready(enemy, player, environment):
    """Check if attack cooldown is ready"""
    return hasattr(enemy, 'attack_cooldown') and enemy.attack_cooldown <= 0

def is_in_patrol_area(enemy, player, environment):
    """Check if enemy is within patrol area"""
    if hasattr(enemy, 'patrol_area'):
        return enemy.patrol_area.collidepoint(enemy.rect.center)
    return True

def is_patrol_complete(enemy, player, environment):
    """Check if enemy has completed patrol"""
    return hasattr(enemy, 'patrol_points') and len(enemy.patrol_points) == 0

def should_flee(enemy, player, environment):
    """Check if enemy should flee"""
    if not hasattr(enemy, 'health'):
        return False
    if enemy.health <= 0.2 * enemy.max_health:
        return True
    if hasattr(player, 'score') and player.score > 5000:
        return True
    return False

def should_cooperate(enemy, player, environment):
    """Check if enemy should cooperate with others"""
    # 简单实现：如果附近有其他敌人则合作
    if hasattr(environment, 'enemies'):
        nearby_enemies = [e for e in environment.enemies if e != enemy and 
                        ((e.rect.centerx - enemy.rect.centerx) ** 2 + 
                         (e.rect.centery - enemy.rect.centery) ** 2) ** 0.5 <= 200]
        return len(nearby_enemies) >= 2
    return False

# 动作函数

def patrol_action(enemy, player, environment):
    """Patrol behavior with improved pathing"""
    if not hasattr(enemy, 'patrol_points'):
        enemy.patrol_points = []
    
    if not hasattr(enemy, 'current_patrol_target') or enemy.current_patrol_target is None:
        if not enemy.patrol_points:
            # 随机生成巡逻点并添加回环
            enemy.patrol_points = [(randint(100, 700), randint(100, 500)) for _ in range(3)]
            # 确保巡逻点循环
            enemy.patrol_points.append(enemy.patrol_points[0])
        enemy.current_patrol_target = enemy.patrol_points.pop(0)
    
    # 移动到巡逻点
    target_x, target_y = enemy.current_patrol_target
    dx = target_x - enemy.rect.centerx
    dy = target_y - enemy.rect.centery
    
    if abs(dx) < 5 and abs(dy) < 5:
        # 到达巡逻点
        enemy.current_patrol_target = None
        return "SUCCESS"
    
    # 优化移动：使用归一化向量确保对角线移动速度一致
    distance = (dx**2 + dy**2)**0.5
    if distance > 0:
        norm_dx = dx / distance
        norm_dy = dy / distance
        speed = 2
        enemy.change_speed((norm_dx * speed, norm_dy * speed))
    
    return "RUNNING"

def chase_action(enemy, player, environment):
    """Chase behavior"""
    # 向玩家移动
    dx = player.rect.centerx - enemy.rect.centerx
    dy = player.rect.centery - enemy.rect.centery
    
    speed = 3
    if dx > 0:
        enemy.change_speed((speed, 0))
    elif dx < 0:
        enemy.change_speed((-speed, 0))
    
    if dy > 0:
        enemy.change_speed((0, speed))
    elif dy < 0:
        enemy.change_speed((0, -speed))
    
    return "RUNNING"

def attack_action(enemy, player, environment):
    """Attack behavior with improved targeting"""
    if not hasattr(enemy, 'attack_cooldown'):
        enemy.attack_cooldown = 0
    
    if enemy.attack_cooldown > 0:
        enemy.attack_cooldown -= 1
        return "RUNNING"
    
    # 执行攻击
    print(f"AI decision: Attack, reason: Player is in range and attack cooldown ready")
    if hasattr(player, 'health'):
        # 根据情绪和难度调整攻击伤害
        damage = 10
        if hasattr(enemy, 'attack_damage_multiplier'):
            damage = int(damage * enemy.attack_damage_multiplier)
        player.health -= damage
    
    enemy.attack_cooldown = 60  # 1秒冷却
    return "SUCCESS"

def flee_action(enemy, player, environment):
    """Flee behavior"""
    # 远离玩家
    dx = enemy.rect.centerx - player.rect.centerx
    dy = enemy.rect.centery - player.rect.centery
    
    speed = 4
    if dx > 0:
        enemy.change_speed((speed, 0))
    elif dx < 0:
        enemy.change_speed((-speed, 0))
    
    if dy > 0:
        enemy.change_speed((0, speed))
    elif dy < 0:
        enemy.change_speed((0, -speed))
    
    return "RUNNING"

def cooperate_action(enemy, player, environment):
    """Cooperate behavior"""
    if not hasattr(environment, 'enemies'):
        return "FAILURE"
    
    # 找到最近的其他敌人
    other_enemies = [e for e in environment.enemies if e != enemy]
    if not other_enemies:
        return "FAILURE"
    
    nearest_enemy = min(other_enemies, key=lambda e: 
                       ((e.rect.centerx - enemy.rect.centerx) ** 2 + 
                        (e.rect.centery - enemy.rect.centery) ** 2) ** 0.5)
    
    # 向最近的敌人移动以协同作战
    dx = nearest_enemy.rect.centerx - enemy.rect.centerx
    dy = nearest_enemy.rect.centery - enemy.rect.centery
    
    speed = 2
    if dx > 0:
        enemy.change_speed((speed, 0))
    elif dx < 0:
        enemy.change_speed((-speed, 0))
    
    if dy > 0:
        enemy.change_speed((0, speed))
    elif dy < 0:
        enemy.change_speed((0, -speed))
    
    return "RUNNING"

def wait_action(enemy, player, environment):
    """Wait behavior"""
    if not hasattr(enemy, 'wait_timer'):
        enemy.wait_timer = 0
    
    enemy.wait_timer += 1
    if enemy.wait_timer >= 60:  # 等待1秒
        enemy.wait_timer = 0
        return "SUCCESS"
    
    return "RUNNING"

def dodge_action(enemy, player, environment):
    """Dodge behavior to avoid player attacks"""
    # 预测玩家攻击方向并躲避
    dx = player.rect.centerx - enemy.rect.centerx
    dy = player.rect.centery - enemy.rect.centery
    
    # 向相反方向躲避
    dodge_speed = 5
    if abs(dx) > abs(dy):
        # 水平躲避
        enemy.change_speed((-dodge_speed if dx > 0 else dodge_speed, 0))
    else:
        # 垂直躲避
        enemy.change_speed((0, -dodge_speed if dy > 0 else dodge_speed))
    
    print(f"AI decision: Dodge, reason: Avoiding player attack")
    return "SUCCESS"

# 辅助函数
from random import randint

def should_dodge(enemy, player, environment):
    """Check if enemy should dodge"""
    # 简单实现：如果玩家在攻击范围内且最近有攻击动作
    if hasattr(player, 'last_attacked') and player.last_attacked:
        return True
    if is_player_in_range(enemy, player, environment, 80):
        # 50%概率躲避
        return randint(0, 1) == 0
    return False

def create_basic_enemy_behavior_tree():
    """Create a basic behavior tree for enemies"""
    # 根节点是选择器
    root = Selector()
    
    # 检查是否需要逃跑
    flee_sequence = Sequence()
    flee_sequence.add_child(ConditionNode(should_flee))
    flee_sequence.add_child(ActionNode(flee_action))
    root.add_child(flee_sequence)
    
    # 检查是否需要躲避
    dodge_sequence = Sequence()
    dodge_sequence.add_child(ConditionNode(should_dodge))
    dodge_sequence.add_child(ActionNode(dodge_action))
    root.add_child(dodge_sequence)
    
    # 检查是否需要合作
    cooperate_sequence = Sequence()
    cooperate_sequence.add_child(ConditionNode(should_cooperate))
    cooperate_sequence.add_child(ActionNode(cooperate_action))
    root.add_child(cooperate_sequence)
    
    # 检查是否可以攻击
    attack_sequence = Sequence()
    attack_sequence.add_child(ConditionNode(lambda e, p, env: is_player_in_range(e, p, env, 50)))
    attack_sequence.add_child(ConditionNode(is_attack_cooldown_ready))
    attack_sequence.add_child(ActionNode(attack_action))
    root.add_child(attack_sequence)
    
    # 检查是否可以追击
    chase_sequence = Sequence()
    chase_sequence.add_child(ConditionNode(lambda e, p, env: is_player_in_range(e, p, env, 200)))
    chase_sequence.add_child(ActionNode(chase_action))
    root.add_child(chase_sequence)
    
    # 巡逻行为
    patrol_sequence = Sequence()
    patrol_sequence.add_child(ConditionNode(is_in_patrol_area))
    patrol_sequence.add_child(ActionNode(patrol_action))
    root.add_child(patrol_sequence)
    
    # 默认等待
    root.add_child(ActionNode(wait_action))
    
    return BehaviorTree(root)

# 示例使用
if __name__ == "__main__":
    # 创建一个简单的测试
    class MockEnemy:
        def __init__(self):
            self.rect = type('Rect', (), {'centerx': 100, 'centery': 100, 'bottomleft': (100, 100)})()
            self.speed = (0, 0)
            self.health = 100
            self.max_health = 100
            self.attack_cooldown = 0
            self.patrol_points = []
            self.current_patrol_target = None
        
        def change_speed(self, acceleration):
            self.speed = (self.speed[0] + acceleration[0], self.speed[1] + acceleration[1])
    
    class MockPlayer:
        def __init__(self):
            self.rect = type('Rect', (), {'centerx': 200, 'centery': 200})()
            self.health = 100
            self.score = 0
    
    class MockEnvironment:
        def __init__(self):
            self.enemies = []
    
    # 创建实例
    enemy = MockEnemy()
    player = MockPlayer()
    env = MockEnvironment()
    env.enemies.append(enemy)
    
    # 创建行为树
    bt = create_basic_enemy_behavior_tree()
    
    # 执行行为树
    result = bt.execute(enemy, player, env)
    print(f"Behavior tree execution result: {result}")
    print(f"Enemy speed: {enemy.speed}")
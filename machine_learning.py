"""Machine Learning module for AI system"""

import numpy as np
import pickle
import os

class PlayerPatternLearner:
    """Learn and predict player behavior patterns with improved accuracy"""
    
    def __init__(self, enemy_id):
        self.enemy_id = enemy_id
        self.patterns = {}  # 存储学习到的模式
        self.current_sequence = []  # 当前观察序列
        self.sequence_length = 5  # 模式序列长度
        self.learning_rate = 0.1
        self.discount_factor = 0.9
        self.exploration_rate = 0.1
        self.prediction_accuracy = 0.0
        self.total_predictions = 0
        self.correct_predictions = 0
        self.recent_predictions = []  # 最近的预测记录
        self.prediction_window = 10  # 预测准确率计算窗口
        
        # 加载已学习的模式
        self.load_patterns()
    
    def observe_player_action(self, action):
        """观察玩家动作并更新序列"""
        self.current_sequence.append(action)
        
        # 保持序列长度
        if len(self.current_sequence) > self.sequence_length:
            self.current_sequence.pop(0)
        
        # 如果序列长度足够，学习模式
        if len(self.current_sequence) == self.sequence_length:
            self.learn_pattern()
    
    def learn_pattern(self):
        """学习玩家动作模式"""
        # 将序列转换为字符串键
        sequence_key = tuple(self.current_sequence[:-1])
        next_action = self.current_sequence[-1]
        
        # 初始化模式计数
        if sequence_key not in self.patterns:
            self.patterns[sequence_key] = {}
        
        if next_action not in self.patterns[sequence_key]:
            self.patterns[sequence_key][next_action] = 0
        
        # 更新模式计数
        self.patterns[sequence_key][next_action] += 1
        
        # 计算准确率
        self.update_accuracy()
        
        # 保存模式
        self.save_patterns()
    
    def predict_next_action(self):
        """预测玩家的下一个动作"""
        if len(self.current_sequence) < self.sequence_length - 1:
            return None
        
        sequence_key = tuple(self.current_sequence)
        
        if sequence_key not in self.patterns:
            return None
        
        # 选择最可能的动作
        actions = self.patterns[sequence_key]
        predicted_action = max(actions, key=actions.get)
        
        # 更新预测统计
        self.total_predictions += 1
        
        # 记录最近的预测
        self.recent_predictions.append(predicted_action)
        if len(self.recent_predictions) > self.prediction_window:
            self.recent_predictions.pop(0)
        
        return predicted_action
    
    def update_accuracy(self, correct):
        """更新预测准确率"""
        self.total_predictions += 1
        if correct:
            self.correct_predictions += 1
        
        # 更新最近预测记录
        self.recent_predictions.append(correct)
        if len(self.recent_predictions) > self.prediction_window:
            self.recent_predictions.pop(0)
        
        # 计算准确率
        self.accuracy = self.correct_predictions / self.total_predictions
        self.recent_accuracy = sum(self.recent_predictions) / len(self.recent_predictions)
        
        # 定期记录准确率
        if self.total_predictions % 10 == 0:
            print(f"Learning update: pattern={self.current_sequence}, accuracy={self.accuracy:.2f}")
    
    def get_best_response(self, predicted_action):
        """根据预测的玩家动作选择最佳应对策略"""
        if predicted_action is None:
            return "random"
        
        # 简单的应对策略映射
        response_map = {
            "left": "move_right",
            "right": "move_left", 
            "jump": "prepare_attack",
            "duck": "jump_attack",
            "attack": "defend"
        }
        
        return response_map.get(predicted_action, "random")
    
    def save_patterns(self):
        """保存学习到的模式"""
        filename = f"player_patterns_{self.enemy_id}.pickle"
        try:
            with open(filename, 'wb') as f:
                pickle.dump(self.patterns, f)
        except Exception as e:
            print(f"Error saving patterns: {e}")
    
    def load_patterns(self):
        """加载已学习的模式"""
        filename = f"player_patterns_{self.enemy_id}.pickle"
        if os.path.exists(filename):
            try:
                with open(filename, 'rb') as f:
                    self.patterns = pickle.load(f)
            except Exception as e:
                print(f"Error loading patterns: {e}")

class QLearningAgent:
    """Q-learning agent for enemy AI"""
    
    def __init__(self, enemy_id):
        self.enemy_id = enemy_id
        self.q_table = {}  # Q-table存储状态-动作值
        self.learning_rate = 0.1
        self.discount_factor = 0.9
        self.exploration_rate = 0.1
        self.current_state = None
        self.previous_state = None
        self.previous_action = None
        self.reward = 0
        
        # 加载Q-table
        self.load_q_table()
    
    def get_state(self, enemy, player, environment):
        """获取当前状态"""
        # 简化状态表示：距离玩家的距离和相对位置
        distance_x = player.rect.centerx - enemy.rect.centerx
        distance_y = player.rect.centery - enemy.rect.centery
        
        # 离散化状态
        state = (
            self.discretize(distance_x, -300, 300, 5),
            self.discretize(distance_y, -200, 200, 5),
            player.health > 50,  # 玩家是否健康
            enemy.health > 50   # 敌人是否健康
        )
        
        return state
    
    def discretize(self, value, min_val, max_val, num_bins):
        """离散化连续值"""
        if value < min_val:
            return 0
        if value > max_val:
            return num_bins - 1
        
        bin_size = (max_val - min_val) / num_bins
        return int((value - min_val) / bin_size)
    
    def choose_action(self, state, possible_actions):
        """选择动作（ε-greedy策略）"""
        if np.random.rand() < self.exploration_rate:
            # 探索：随机选择动作
            return np.random.choice(possible_actions)
        else:
            # 利用：选择Q值最高的动作
            if state not in self.q_table:
                self.q_table[state] = {action: 0.0 for action in possible_actions}
            
            return max(self.q_table[state], key=self.q_table[state].get)
    
    def update_q_table(self, state, action, reward, next_state, possible_actions):
        """更新Q-table"""
        if state not in self.q_table:
            self.q_table[state] = {a: 0.0 for a in possible_actions}
        
        if next_state not in self.q_table:
            self.q_table[next_state] = {a: 0.0 for a in possible_actions}
        
        # Q-learning公式
        best_next_action = max(self.q_table[next_state], key=self.q_table[next_state].get)
        td_target = reward + self.discount_factor * self.q_table[next_state][best_next_action]
        td_error = td_target - self.q_table[state][action]
        
        self.q_table[state][action] += self.learning_rate * td_error
        
        # 保存Q-table
        self.save_q_table()
    
    def get_reward(self, enemy, player, environment):
        """计算奖励，改进奖励函数"""
        reward = 0
        
        # 距离玩家越近，奖励越高
        distance = ((player.rect.centerx - enemy.rect.centerx) ** 2 + 
                   (player.rect.centery - enemy.rect.centery) ** 2) ** 0.5
        
        if distance < 50:
            reward += 10  # 接近玩家奖励
        elif distance < 150:
            reward += 5
        
        # 如果攻击到玩家，获得高奖励
        if hasattr(player, 'last_damaged') and player.last_damaged:
            reward += 50
            player.last_damaged = False
        
        # 如果被玩家攻击，获得惩罚
        if hasattr(enemy, 'last_damaged') and enemy.last_damaged:
            reward -= 30
            enemy.last_damaged = False
        
        # 保持在屏幕内
        if enemy.rect.left < 0 or enemy.rect.right > 800 or enemy.rect.top < 0 or enemy.rect.bottom > 600:
            reward -= 10
        
        # 躲避成功奖励
        if hasattr(enemy, 'dodging') and enemy.dodging:
            reward += 3.0
        
        # 群体策略奖励
        if hasattr(enemy, 'group_strategy') and enemy.group_strategy is not None:
            reward += 2.0
        
        return reward
    
    def save_q_table(self):
        """保存Q-table"""
        filename = f"q_table_{self.enemy_id}.pickle"
        try:
            with open(filename, 'wb') as f:
                pickle.dump(self.q_table, f)
        except Exception as e:
            print(f"Error saving Q-table: {e}")
    
    def load_q_table(self):
        """加载Q-table"""
        filename = f"q_table_{self.enemy_id}.pickle"
        if os.path.exists(filename):
            try:
                with open(filename, 'rb') as f:
                    self.q_table = pickle.load(f)
            except Exception as e:
                print(f"Error loading Q-table: {e}")

class GroupIntelligence:
    """群体智能系统，实现敌人协同作战"""
    
    def __init__(self):
        self.enemies = []
        self.community_goals = []
        self.strategy = "flank_attack"  # 默认策略
    
    def add_enemy(self, enemy):
        """添加敌人到群体"""
        self.enemies.append(enemy)
        # 重新分配角色
        self.assign_roles()
    
    def remove_enemy(self, enemy):
        """从群体中移除敌人"""
        if enemy in self.enemies:
            self.enemies.remove(enemy)
        # 重新分配角色
        self.assign_roles()
    
    def assign_roles(self):
        """为敌人分配角色，实现更智能的战术配合"""
        if not self.enemies:
            return
        
        num_enemies = len(self.enemies)
        
        # 根据敌人数量和位置分配角色
        for i, enemy in enumerate(self.enemies):
            if num_enemies == 1:
                enemy.role = "solo_attacker"
            elif i == 0:
                enemy.role = "primary_attacker"  # 主要攻击者
            elif i < num_enemies // 3:
                enemy.role = "flanker"  # 侧翼攻击者
            elif i < num_enemies // 3 * 2:
                enemy.role = "supporter"  # 支援者
            else:
                enemy.role = "ambusher"  # 伏击者
    
    def coordinate_attack(self, player):
        """协调群体攻击，实现战术配合"""
        if not self.enemies:
            return
        
        # 找到距离玩家最近的敌人作为主要攻击者
        closest_enemy = min(self.enemies, key=lambda e: 
                          ((e.rect.centerx - player.rect.centerx) ** 2 + 
                           (e.rect.centery - player.rect.centery) ** 2) ** 0.5)
        
        # 根据策略协调攻击
        self.strategy = self.get_group_strategy()
        
        if self.strategy == "flank_attack":
            self._flank_attack(player, closest_enemy)
        elif self.strategy == "swarm_attack":
            self._swarm_attack(player)
        elif self.strategy == "ambush_attack":
            self._ambush_attack(player)
        else:
            self._solo_attack(player, closest_enemy)
    
    def _flank_attack(self, player, closest_enemy):
        """侧翼攻击策略"""
        angles = [0, np.pi/2, np.pi, 3*np.pi/2]  # 四个方向
        
        for i, enemy in enumerate(self.enemies):
            if enemy == closest_enemy:
                enemy.target = "attack"  # 主要攻击者直接攻击
            else:
                # 其他敌人从不同方向包抄
                angle = angles[i % len(angles)]
                distance = 100
                target_x = player.rect.centerx + distance * np.cos(angle)
                target_y = player.rect.centery + distance * np.sin(angle)
                enemy.target = (target_x, target_y)
    
    def _swarm_attack(self, player):
        """蜂群攻击策略"""
        for enemy in self.enemies:
            enemy.target = "attack"  # 所有敌人一起攻击
    
    def _ambush_attack(self, player):
        """伏击策略"""
        # 部分敌人隐藏，部分敌人吸引注意力
        for i, enemy in enumerate(self.enemies):
            if i % 2 == 0:
                enemy.target = "attack"  # 吸引注意力
            else:
                # 隐藏在玩家后方
                enemy.target = (player.rect.centerx + 150, player.rect.centery)
    
    def _solo_attack(self, player, enemy):
        """单独攻击策略"""
        enemy.target = "attack"
    
    def share_information(self, enemy, information):
        """在群体中共享信息，实现更好的协同"""
        for other_enemy in self.enemies:
            if other_enemy != enemy:
                other_enemy.receive_information(information)
    
    def get_group_strategy(self):
        """根据敌人数量和玩家状态选择最佳策略"""
        if not self.enemies:
            return "none"
        
        num_enemies = len(self.enemies)
        
        if num_enemies == 1:
            return "solo_attack"
        elif num_enemies <= 3:
            return "flank_attack"
        elif num_enemies <= 5:
            return "ambush_attack"
        else:
            return "swarm_attack"

# 示例使用
if __name__ == "__main__":
    # 测试PlayerPatternLearner
    learner = PlayerPatternLearner(1)
    
    # 模拟观察玩家动作
    player_actions = ["left", "left", "jump", "right", "attack", "left", "jump", "right"]
    
    for action in player_actions:
        learner.observe_player_action(action)
        
        # 尝试预测
        prediction = learner.predict_next_action()
        if prediction:
            response = learner.get_best_response(prediction)
            print(f"Predicted: {prediction}, Response: {response}")
    
    # 测试QLearningAgent
    agent = QLearningAgent(1)
    
    # 模拟状态和动作
    class MockEnemy:
        def __init__(self):
            self.rect = type('Rect', (), {'centerx': 100, 'centery': 100, 'left': 80, 'right': 120, 'top': 80, 'bottom': 120})()
            self.health = 100
            self.last_damaged = False
    
    class MockPlayer:
        def __init__(self):
            self.rect = type('Rect', (), {'centerx': 200, 'centery': 200})()
            self.health = 100
            self.last_damaged = False
    
    enemy = MockEnemy()
    player = MockPlayer()
    env = None
    
    state = agent.get_state(enemy, player, env)
    actions = ["attack", "chase", "patrol", "flee"]
    
    action = agent.choose_action(state, actions)
    print(f"Chosen action: {action}")
    
    # 测试GroupIntelligence
    group = GroupIntelligence()
    group.add_enemy(MockEnemy())
    group.add_enemy(MockEnemy())
    group.add_enemy(MockEnemy())
    
    group.assign_roles()
    for enemy in group.enemies:
        print(f"Enemy role: {enemy.role}")
    
    strategy = group.get_group_strategy()
    print(f"Group strategy: {strategy}")
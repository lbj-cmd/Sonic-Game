"""Emotion State Machine and Dynamic Difficulty Adjustment"""

import random

class EmotionStateMachine:
    """情绪状态机"""
    
    # 情绪状态
    CALM = "calm"
    AGGRESSIVE = "aggressive"
    FEARFUL = "fearful"
    CONFIDENT = "confident"
    ANGRY = "angry"
    CURIOUS = "curious"
    
    def __init__(self):
        self.current_state = self.CALM
        self.emotion_levels = {
            "anger": 0.0,
            "fear": 0.0,
            "confidence": 0.5,
            "curiosity": 0.3
        }
        self.state_transitions = {
            self.CALM: [self.AGGRESSIVE, self.FEARFUL, self.CURIOUS],
            self.AGGRESSIVE: [self.ANGRY, self.CALM, self.FEARFUL],
            self.FEARFUL: [self.CALM, self.AGGRESSIVE],
            self.CONFIDENT: [self.AGGRESSIVE, self.CALM],
            self.ANGRY: [self.FEARFUL, self.CALM],
            self.CURIOUS: [self.CALM, self.AGGRESSIVE]
        }
    
    def update_emotions(self, enemy, player, environment):
        """更新情绪状态"""
        # 计算情绪变化
        self._calculate_emotion_changes(enemy, player, environment)
        
        # 检查状态转换
        self._check_state_transitions()
        
        # 限制情绪值在0-1之间
        for emotion in self.emotion_levels:
            self.emotion_levels[emotion] = max(0.0, min(1.0, self.emotion_levels[emotion]))
    
    def _calculate_emotion_changes(self, enemy, player, environment):
        """计算情绪变化"""
        # 距离玩家越近，愤怒和好奇心越高
        distance = ((player.rect.centerx - enemy.rect.centerx) ** 2 + 
                   (player.rect.centery - enemy.rect.centery) ** 2) ** 0.5
        
        if distance < 100:
            self.emotion_levels["anger"] += 0.1
            self.emotion_levels["curiosity"] += 0.05
        elif distance > 300:
            self.emotion_levels["anger"] -= 0.05
            self.emotion_levels["curiosity"] -= 0.02
        
        # 生命值越低，恐惧越高
        if hasattr(enemy, 'health') and hasattr(enemy, 'max_health'):
            health_ratio = enemy.health / enemy.max_health
            self.emotion_levels["fear"] = 1.0 - health_ratio
            self.emotion_levels["confidence"] = health_ratio
        
        # 如果攻击到玩家，信心增加，愤怒减少
        if hasattr(enemy, 'last_attacked') and enemy.last_attacked:
            self.emotion_levels["confidence"] += 0.2
            self.emotion_levels["anger"] -= 0.1
            enemy.last_attacked = False
        
        # 如果被玩家攻击，恐惧和愤怒增加
        if hasattr(enemy, 'last_damaged') and enemy.last_damaged:
            self.emotion_levels["fear"] += 0.15
            self.emotion_levels["anger"] += 0.1
            enemy.last_damaged = False
    
    def _check_state_transitions(self):
        """检查状态转换"""
        # 根据情绪水平决定状态转换
        if self.emotion_levels["anger"] > 0.7:
            self.current_state = self.ANGRY
        elif self.emotion_levels["fear"] > 0.6:
            self.current_state = self.FEARFUL
        elif self.emotion_levels["confidence"] > 0.8:
            self.current_state = self.CONFIDENT
        elif self.emotion_levels["curiosity"] > 0.5:
            self.current_state = self.CURIOUS
        elif self.emotion_levels["anger"] > 0.3:
            self.current_state = self.AGGRESSIVE
        else:
            self.current_state = self.CALM
    
    def get_emotion_effects(self):
        """获取情绪对行为的影响"""
        effects = {}
        
        if self.current_state == self.ANGRY:
            effects["speed_multiplier"] = 1.3
            effects["attack_damage_multiplier"] = 1.5
            effects["aggression_level"] = 1.0
            effects["fear_level"] = 0.0
            effects["attack_cooldown_multiplier"] = 0.8  # 愤怒时攻击冷却更快
        elif self.current_state == self.FEARFUL:
            effects["speed_multiplier"] = 1.2
            effects["attack_damage_multiplier"] = 0.5
            effects["aggression_level"] = 0.0
            effects["fear_level"] = 1.0
            effects["attack_cooldown_multiplier"] = 1.5  # 恐惧时攻击冷却更慢
        elif self.current_state == self.CONFIDENT:
            effects["speed_multiplier"] = 1.1
            effects["attack_damage_multiplier"] = 1.2
            effects["aggression_level"] = 0.7
            effects["fear_level"] = 0.2
            effects["attack_cooldown_multiplier"] = 1.0  # 自信时正常冷却
        elif self.current_state == self.CURIOUS:
            effects["speed_multiplier"] = 0.9
            effects["attack_damage_multiplier"] = 0.8
            effects["aggression_level"] = 0.3
            effects["fear_level"] = 0.3
            effects["attack_cooldown_multiplier"] = 1.2  # 好奇时攻击冷却较慢
        elif self.current_state == self.AGGRESSIVE:
            effects["speed_multiplier"] = 1.1
            effects["attack_damage_multiplier"] = 1.0
            effects["aggression_level"] = 0.8
            effects["fear_level"] = 0.1
            effects["attack_cooldown_multiplier"] = 0.9  # 攻击时冷却更快
        else:  # CALM
            effects["speed_multiplier"] = 1.0
            effects["attack_damage_multiplier"] = 1.0
            effects["aggression_level"] = 0.5
            effects["fear_level"] = 0.5
            effects["attack_cooldown_multiplier"] = 1.0  # 平静时正常冷却
        
        return effects
    
    def get_current_state(self):
        """获取当前情绪状态"""
        return self.current_state

class DynamicDifficultyAdjuster:
    """动态难度调整系统"""
    
    def __init__(self):
        self.difficulty_level = 1.0  # 1.0为基础难度
        self.player_skill_score = 0.0
        self.max_difficulty = 3.0
        self.min_difficulty = 0.5
        self.adjustment_rate = 0.05
        self.last_adjustment_time = 0
        
        # 玩家表现统计
        self.player_stats = {
            "total_kills": 0,
            "total_deaths": 0,
            "total_score": 0,
            "average_damage_per_hit": 0,
            "reaction_time": 0,
            "success_rate": 0.5
        }
    
    def update_player_stats(self, player):
        """更新玩家统计信息"""
        if hasattr(player, 'score'):
            self.player_stats["total_score"] = player.score
        
        if hasattr(player, 'kills'):
            self.player_stats["total_kills"] = player.kills
        
        if hasattr(player, 'deaths'):
            self.player_stats["total_deaths"] = player.deaths
        
        # 计算成功率
        if self.player_stats["total_kills"] + self.player_stats["total_deaths"] > 0:
            self.player_stats["success_rate"] = self.player_stats["total_kills"] / (self.player_stats["total_kills"] + self.player_stats["total_deaths"])
    
    def calculate_player_skill(self):
        """计算玩家技能评分"""
        # 基于玩家表现计算技能评分
        skill = 0.0
        
        # 分数越高，技能越高
        skill += self.player_stats["total_score"] / 10000.0
        
        # 成功率越高，技能越高
        skill += self.player_stats["success_rate"] * 2.0
        
        # 击杀数越多，技能越高
        skill += self.player_stats["total_kills"] / 10.0
        
        # 死亡数越多，技能越低
        skill -= self.player_stats["total_deaths"] / 5.0
        
        # 限制技能评分在0-10之间
        self.player_skill_score = max(0.0, min(10.0, skill))
    
    def adjust_difficulty(self, current_time):
        """调整难度，根据玩家技能水平自动调整"""
        # 每5秒调整一次难度
        if current_time - self.last_adjustment_time < 5000:
            return
        
        self.last_adjustment_time = current_time
        
        # 根据玩家技能调整难度
        self.calculate_player_skill()
        
        # 难度与玩家技能成正比
        target_difficulty = self.min_difficulty + (self.max_difficulty - self.min_difficulty) * (self.player_skill_score / 10.0)
        
        # 平滑调整难度
        self.difficulty_level += (target_difficulty - self.difficulty_level) * self.adjustment_rate
        
        # 限制难度范围
        self.difficulty_level = max(self.min_difficulty, min(self.max_difficulty, self.difficulty_level))
        
        print(f"Dynamic Difficulty Update: Player Skill={self.player_skill_score:.2f}, Difficulty={self.difficulty_level:.2f}")
    
    def get_difficulty_effects(self):
        """获取难度对敌人的影响"""
        effects = {
            "enemy_speed_multiplier": self.difficulty_level,
            "enemy_health_multiplier": self.difficulty_level * 0.8 + 0.2,
            "enemy_attack_damage_multiplier": self.difficulty_level * 0.5 + 0.5,
            "enemy_spawn_rate": self.difficulty_level * 0.5 + 0.5,
            "enemy_aggression": self.difficulty_level * 0.5 + 0.5
        }
        return effects
    
    def get_difficulty_level(self):
        """获取当前难度等级"""
        return self.difficulty_level
    
    def get_player_skill_score(self):
        """获取玩家技能评分"""
        return self.player_skill_score

class AIEffectsCombiner:
    """组合情绪和难度效果"""
    
    def __init__(self):
        self.emotion_system = EmotionStateMachine()
        self.difficulty_system = DynamicDifficultyAdjuster()
    
    def update(self, enemy, player, environment, current_time):
        """更新所有效果"""
        self.emotion_system.update_emotions(enemy, player, environment)
        self.difficulty_system.update_player_stats(player)
        self.difficulty_system.adjust_difficulty(current_time)
    
    def get_combined_effects(self):
        """获取组合效果"""
        emotion_effects = self.emotion_system.get_emotion_effects()
        difficulty_effects = self.difficulty_system.get_difficulty_effects()
        
        # 组合效果
        combined = {
            "speed_multiplier": emotion_effects["speed_multiplier"] * difficulty_effects["enemy_speed_multiplier"],
            "attack_damage_multiplier": emotion_effects["attack_damage_multiplier"] * 
                                        difficulty_effects["enemy_attack_damage_multiplier"],
            "aggression_level": emotion_effects["aggression_level"] * difficulty_effects["enemy_aggression"],
            "fear_level": emotion_effects["fear_level"],
            "enemy_health_multiplier": difficulty_effects["enemy_health_multiplier"],
            "enemy_spawn_rate": difficulty_effects["enemy_spawn_rate"]
        }
        
        return combined
    
    def get_current_emotion_state(self):
        """获取当前情绪状态"""
        return self.emotion_system.get_current_state()
    
    def get_difficulty_level(self):
        """获取当前难度等级"""
        return self.difficulty_system.get_difficulty_level()

# 示例使用
if __name__ == "__main__":
    # 测试情绪状态机
    emotion_machine = EmotionStateMachine()
    
    class MockEnemy:
        def __init__(self):
            self.rect = type('Rect', (), {'centerx': 100, 'centery': 100})()
            self.health = 100
            self.max_health = 100
            self.last_attacked = False
            self.last_damaged = False
    
    class MockPlayer:
        def __init__(self):
            self.rect = type('Rect', (), {'centerx': 200, 'centery': 200})()
            self.health = 100
    
    enemy = MockEnemy()
    player = MockPlayer()
    env = None
    
    # 测试情绪变化
    print("Initial emotion state:", emotion_machine.get_current_state())
    print("Initial emotion levels:", emotion_machine.emotion_levels)
    
    # 模拟被攻击
    enemy.last_damaged = True
    emotion_machine.update_emotions(enemy, player, env)
    print("After being damaged - Emotion state:", emotion_machine.get_current_state())
    print("After being damaged - Emotion levels:", emotion_machine.emotion_levels)
    
    # 测试动态难度调整
    difficulty_adjuster = DynamicDifficultyAdjuster()
    
    # 模拟玩家表现良好
    player.score = 5000
    player.kills = 10
    player.deaths = 2
    
    difficulty_adjuster.update_player_stats(player)
    difficulty_adjuster.adjust_difficulty(10000)
    
    print("Player skill score:", difficulty_adjuster.get_player_skill_score())
    print("Difficulty level:", difficulty_adjuster.get_difficulty_level())
    print("Difficulty effects:", difficulty_adjuster.get_difficulty_effects())
    
    # 测试组合效果
    effects_combiner = AIEffectsCombiner()
    effects_combiner.update(enemy, player, env, 20000)
    combined_effects = effects_combiner.get_combined_effects()
    
    print("Combined effects:", combined_effects)
    print("Current emotion state:", effects_combiner.get_current_emotion_state())
    print("Current difficulty level:", effects_combiner.get_difficulty_level())
"""Behavior Tree implementation for enemy AI"""

# Define constants for node status
SUCCESS = "SUCCESS"
FAILURE = "FAILURE"
RUNNING = "RUNNING"

class Node:
    """Base class for all behavior tree nodes"""
    def __init__(self):
        self.parent = None
        
    def run(self, enemy, game_state):
        """Execute the node's logic"""
        raise NotImplementedError("Subclasses must implement run method")

class CompositeNode(Node):
    """Base class for composite nodes (nodes with children)"""
    def __init__(self, children):
        super().__init__()
        self.children = children
        for child in self.children:
            child.parent = self

class Selector(CompositeNode):
    """Selector node: executes children in order until one succeeds"""
    def run(self, enemy, game_state):
        for child in self.children:
            status = child.run(enemy, game_state)
            if status == SUCCESS:
                return SUCCESS
            if status == RUNNING:
                return RUNNING
        return FAILURE

class Sequence(CompositeNode):
    """Sequence node: executes children in order until one fails"""
    def run(self, enemy, game_state):
        for child in self.children:
            status = child.run(enemy, game_state)
            if status == FAILURE:
                return FAILURE
            if status == RUNNING:
                return RUNNING
        return SUCCESS

class DecoratorNode(Node):
    """Base class for decorator nodes (nodes with a single child)"""
    def __init__(self, child):
        super().__init__()
        self.child = child
        child.parent = self

class Inverter(DecoratorNode):
    """Inverter node: inverts the status of its child"""
    def run(self, enemy, game_state):
        status = self.child.run(enemy, game_state)
        if status == SUCCESS:
            return FAILURE
        elif status == FAILURE:
            return SUCCESS
        return RUNNING

class Repeater(DecoratorNode):
    """Repeater node: repeats its child until it fails"""
    def run(self, enemy, game_state):
        status = self.child.run(enemy, game_state)
        if status == FAILURE:
            return FAILURE
        return RUNNING

class UntilSuccess(DecoratorNode):
    """UntilSuccess node: repeats its child until it succeeds"""
    def run(self, enemy, game_state):
        status = self.child.run(enemy, game_state)
        if status == SUCCESS:
            return SUCCESS
        return RUNNING

# Leaf nodes - these implement specific behaviors

class MoveToPlayer(Node):
    """Move towards the player"""
    def run(self, enemy, game_state):
        player = game_state["player"]
        enemy_pos = enemy.position
        player_pos = player.position
        
        # Calculate direction to player
        dx = player_pos[0] - enemy_pos[0]
        dy = player_pos[1] - enemy_pos[1]
        
        # Normalize direction
        distance = (dx ** 2 + dy ** 2) ** 0.5
        if distance < 50:  # Close enough
            return SUCCESS
            
        if distance > 0:
            dx /= distance
            dy /= distance
        
        # Move towards player
        speed = enemy.base_speed * 0.01  # Adjust speed scale
        enemy.change_speed((dx * speed, dy * speed))
        
        return RUNNING

class AttackPlayer(Node):
    """Attack the player if in range"""
    def run(self, enemy, game_state):
        player = game_state["player"]
        enemy_pos = enemy.position
        player_pos = player.position
        
        # Check if in attack range
        distance = ((player_pos[0] - enemy_pos[0]) ** 2 + (player_pos[1] - enemy_pos[1]) ** 2) ** 0.5
        
        if distance < 100:  # Attack range
            # Implement attack logic here
            print(f"Enemy {id(enemy)} attacking player!")
            return SUCCESS
        
        return FAILURE

class Flee(Node):
    """Flee from the player"""
    def run(self, enemy, game_state):
        player = game_state["player"]
        enemy_pos = enemy.position
        player_pos = player.position
        
        # Calculate direction away from player
        dx = enemy_pos[0] - player_pos[0]
        dy = enemy_pos[1] - player_pos[1]
        
        # Normalize direction
        distance = (dx ** 2 + dy ** 2) ** 0.5
        if distance > 300:  # Far enough
            return SUCCESS
            
        if distance > 0:
            dx /= distance
            dy /= distance
        
        # Move away from player
        speed = enemy.base_speed * 0.015  # Flee faster
        enemy.change_speed((dx * speed, dy * speed))
        
        return RUNNING

class Wait(Node):
    """Wait for a specified time"""
    def __init__(self, duration):
        super().__init__()
        self.duration = duration
        self.start_time = None
        
    def run(self, enemy, game_state):
        if self.start_time is None:
            self.start_time = game_state["current_time"]
            
        elapsed = game_state["current_time"] - self.start_time
        if elapsed >= self.duration:
            self.start_time = None  # Reset for next time
            return SUCCESS
            
        return RUNNING

class Patrol(Node):
    """Patrol between two points"""
    def __init__(self, point1, point2):
        super().__init__()
        self.point1 = point1
        self.point2 = point2
        self.target_point = point1
        
    def run(self, enemy, game_state):
        enemy_pos = enemy.position
        target_pos = self.target_point
        
        # Calculate direction to target
        dx = target_pos[0] - enemy_pos[0]
        dy = target_pos[1] - enemy_pos[1]
        
        # Check if reached target
        distance = (dx ** 2 + dy ** 2) ** 0.5
        if distance < 50:
            # Switch target point
            self.target_point = self.point2 if self.target_point == self.point1 else self.point1
            return SUCCESS
            
        # Normalize direction
        if distance > 0:
            dx /= distance
            dy /= distance
        
        # Move towards target
        speed = enemy.base_speed * 0.008  # Patrol speed
        enemy.change_speed((dx * speed, dy * speed))
        
        return RUNNING

class FlankPlayer(Node):
    """Move to a flanking position around the player"""
    def run(self, enemy, game_state):
        player = game_state["player"]
        player_pos = player.position
        player_direction = player.direction if hasattr(player, 'direction') else 1
        
        # Calculate flanking position (to the side of the player)
        flank_offset = 150
        if player_direction > 0:  # Player moving right, flank left
            target_x = player_pos[0] - flank_offset
        else:  # Player moving left, flank right
            target_x = player_pos[0] + flank_offset
            
        target_y = player_pos[1]
        target_pos = (target_x, target_y)
        
        # Move to flanking position
        enemy_pos = enemy.position
        dx = target_pos[0] - enemy_pos[0]
        dy = target_pos[1] - enemy_pos[1]
        
        distance = (dx ** 2 + dy ** 2) ** 0.5
        if distance < 50:  # Reached flanking position
            return SUCCESS
            
        if distance > 0:
            dx /= distance
            dy /= distance
        
        speed = enemy.base_speed * 0.012  # Flank speed
        enemy.change_speed((dx * speed, dy * speed))
        
        return RUNNING

class SuppressPlayer(Node):
    """Suppress the player with attacks"""
    def run(self, enemy, game_state):
        player = game_state["player"]
        enemy_pos = enemy.position
        player_pos = player.position
        
        # Check if in attack range
        distance = ((player_pos[0] - enemy_pos[0]) ** 2 + (player_pos[1] - enemy_pos[1]) ** 2) ** 0.5
        
        if distance < 200:  # Longer range for suppression
            # Implement suppression attack (e.g., rapid fire)
            print(f"Enemy {id(enemy)} suppressing player!")
            return SUCCESS
        
        return FAILURE

class FollowLeader(Node):
    """Follow the squad leader"""
    def run(self, enemy, game_state):
        if not hasattr(enemy, 'squad') or not enemy.squad.leader:
            return FAILURE
            
        leader = enemy.squad.leader
        leader_pos = leader.position
        enemy_pos = enemy.position
        
        # Calculate distance to leader
        distance = ((leader_pos[0] - enemy_pos[0]) ** 2 + (leader_pos[1] - enemy_pos[1]) ** 2) ** 0.5
        
        if distance < 80:  # Close enough to leader
            return SUCCESS
            
        # Move towards leader
        dx = leader_pos[0] - enemy_pos[0]
        dy = leader_pos[1] - enemy_pos[1]
        
        if distance > 0:
            dx /= distance
            dy /= distance
        
        speed = enemy.base_speed * 0.01  # Follow speed
        enemy.change_speed((dx * speed, dy * speed))
        
        return RUNNING

class IsLeader(Node):
    """Check if this enemy is the squad leader"""
    def run(self, enemy, game_state):
        if hasattr(enemy, 'squad') and enemy.squad.leader == enemy:
            return SUCCESS
        return FAILURE

class IsSquadSuppressing(Node):
    """Check if the squad is in suppression mode"""
    def run(self, enemy, game_state):
        if hasattr(enemy, 'squad') and enemy.squad.is_suppressing:
            return SUCCESS
        return FAILURE

class SetSuppressionMode(Node):
    """Set the squad to suppression mode"""
    def run(self, enemy, game_state):
        if hasattr(enemy, 'squad'):
            enemy.squad.is_suppressing = True
            print(f"Squad {id(enemy.squad)} entered suppression mode!")
            return SUCCESS
        return FAILURE

class ClearSuppressionMode(Node):
    """Clear the squad's suppression mode"""
    def run(self, enemy, game_state):
        if hasattr(enemy, 'squad'):
            enemy.squad.is_suppressing = False
            print(f"Squad {id(enemy.squad)} exited suppression mode!")
            return SUCCESS
        return FAILURE

class HasLowHealth(Node):
    """Check if enemy has low health"""
    def run(self, enemy, game_state):
        return SUCCESS if enemy.health < enemy.max_health * 0.3 else FAILURE

class IsPlayerClose(Node):
    """Check if player is close"""
    def __init__(self, distance_threshold=150):
        super().__init__()
        self.distance_threshold = distance_threshold
        
    def run(self, enemy, game_state):
        player = game_state["player"]
        enemy_pos = enemy.position
        player_pos = player.position
        
        distance = ((player_pos[0] - enemy_pos[0]) ** 2 + (player_pos[1] - enemy_pos[1]) ** 2) ** 0.5
        return SUCCESS if distance < self.distance_threshold else FAILURE

class IsPlayerFar(Node):
    """Check if player is far"""
    def __init__(self, distance_threshold=300):
        super().__init__()
        self.distance_threshold = distance_threshold
        
    def run(self, enemy, game_state):
        player = game_state["player"]
        enemy_pos = enemy.position
        player_pos = player.position
        
        distance = ((player_pos[0] - enemy_pos[0]) ** 2 + (player_pos[1] - enemy_pos[1]) ** 2) ** 0.5
        return SUCCESS if distance > self.distance_threshold else FAILURE

class IsPlayerAbove(Node):
    """Check if player is above"""
    def run(self, enemy, game_state):
        player = game_state["player"]
        return SUCCESS if player.position[1] < enemy.position[1] else FAILURE

class IsPlayerBelow(Node):
    """Check if player is below"""
    def run(self, enemy, game_state):
        player = game_state["player"]
        return SUCCESS if player.position[1] > enemy.position[1] else FAILURE
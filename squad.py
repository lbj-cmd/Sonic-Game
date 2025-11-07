"""Squad system for enemy AI coordination"""
from random import choice

class Squad:
    """Class to manage a squad of enemies"""
    def __init__(self):
        self.members = []
        self.leader = None
        self.is_suppressing = False
        self.tactical_state = "default"  # default, flanking, suppressing, retreating
        self.target_position = None
        
    def add_member(self, enemy):
        """Add an enemy to the squad"""
        self.members.append(enemy)
        enemy.squad = self
        
        # If no leader, set this enemy as leader
        if not self.leader:
            self.leader = enemy
            print(f"Enemy {id(enemy)} is now squad leader")
            
    def remove_member(self, enemy):
        """Remove an enemy from the squad"""
        if enemy in self.members:
            self.members.remove(enemy)
            enemy.squad = None
            
            # If the removed enemy was the leader, select a new one
            if self.leader == enemy:
                self.select_new_leader()
                
    def select_new_leader(self):
        """Select a new leader for the squad"""
        if self.members:
            # Select the strongest enemy as new leader
            strongest = max(self.members, key=lambda e: getattr(e, 'health', 1))
            self.leader = strongest
            print(f"New squad leader: Enemy {id(strongest)}")
        else:
            self.leader = None
            
    def communicate(self, message, sender):
        """Send a message to all squad members"""
        for member in self.members:
            if member != sender:
                member.receive_message(message, sender)
                
    def update_tactical_state(self, new_state):
        """Update the squad's tactical state"""
        self.tactical_state = new_state
        self.communicate(f"tactical_state:{new_state}", self.leader)
        print(f"Squad {id(self)} tactical state: {new_state}")
        
    def set_target_position(self, position):
        """Set a target position for the squad"""
        self.target_position = position
        self.communicate(f"target_position:{position}", self.leader)
        
    def start_suppression(self):
        """Initiate suppression fire"""
        self.is_suppressing = True
        self.update_tactical_state("suppressing")
        
    def stop_suppression(self):
        """Stop suppression fire"""
        self.is_suppressing = False
        self.update_tactical_state("default")
        
    def initiate_flanking(self):
        """Initiate flanking maneuver"""
        self.update_tactical_state("flanking")
        
    def retreat(self):
        """Initiate retreat"""
        self.update_tactical_state("retreating")
        
    def get_formation_positions(self, center_pos, formation="line"):
        """Get formation positions around a center point"""
        positions = []
        num_members = len(self.members)
        
        if formation == "line":
            # Line formation
            spacing = 100
            start_x = center_pos[0] - (num_members - 1) * spacing / 2
            for i in range(num_members):
                positions.append((start_x + i * spacing, center_pos[1]))
                
        elif formation == "wedge":
            # Wedge formation
            spacing = 80
            for i in range(num_members):
                x = center_pos[0] + (i - num_members // 2) * spacing
                y = center_pos[1] - i * 40
                positions.append((x, y))
                
        elif formation == "circle":
            # Circle formation
            radius = 120
            for i in range(num_members):
                angle = (i / num_members) * 360
                import math
                rad = math.radians(angle)
                x = center_pos[0] + radius * math.cos(rad)
                y = center_pos[1] + radius * math.sin(rad)
                positions.append((x, y))
                
        return positions
        
    def assign_formation(self, formation="line"):
        """Assign formation positions to squad members"""
        if not self.leader or not self.members:
            return
            
        center_pos = self.leader.position
        positions = self.get_formation_positions(center_pos, formation)
        
        for i, member in enumerate(self.members):
            if i < len(positions):
                member.target_formation_pos = positions[i]
                print(f"Assigned position {positions[i]} to enemy {id(member)}")
                
    def update(self, game_state):
        """Update squad state"""
        # Remove dead members
        self.members = [member for member in self.members if member.health > 0]
        
        # If leader is dead, select new one
        if self.leader and self.leader.health <= 0:
            self.select_new_leader()
            
        # Update tactical state based on situation
        self.evaluate_situation(game_state)
        
    def evaluate_situation(self, game_state):
        """Evaluate the current situation and adjust tactics"""
        if not self.members or not game_state.get("player"):
            return
            
        player = game_state["player"]
        player_pos = player.position
        
        # Calculate average distance to player
        total_distance = 0
        for member in self.members:
            dx = player_pos[0] - member.position[0]
            dy = player_pos[1] - member.position[1]
            total_distance += (dx ** 2 + dy ** 2) ** 0.5
            
        avg_distance = total_distance / len(self.members) if self.members else 0
        
        # Check if squad is taking heavy damage
        total_health = sum(member.health for member in self.members)
        max_total_health = sum(getattr(member, 'max_health', 1) for member in self.members)
        health_ratio = total_health / max_total_health if max_total_health > 0 else 0
        
        # Adjust tactics based on situation
        if health_ratio < 0.3:
            # Low health - retreat
            if self.tactical_state != "retreating":
                self.retreat()
                
        elif avg_distance < 150:
            # Player is close - suppression
            if self.tactical_state != "suppressing":
                self.start_suppression()
                
        elif avg_distance < 300:
            # Player is medium range - flanking
            if self.tactical_state != "flanking":
                self.initiate_flanking()
                
        else:
            # Player is far - default formation
            if self.tactical_state != "default":
                self.update_tactical_state("default")
                self.assign_formation()
                
class SquadManager:
    """Manager for all squads"""
    def __init__(self):
        self.squads = []
        
    def create_squad(self):
        """Create a new squad"""
        squad = Squad()
        self.squads.append(squad)
        print(f"Created new squad {id(squad)}")
        return squad
        
    def add_enemy_to_squad(self, enemy, squad=None):
        """Add an enemy to a squad (create new squad if none provided)"""
        if not squad:
            squad = self.create_squad()
            
        squad.add_member(enemy)
        return squad
        
    def remove_enemy_from_squad(self, enemy):
        """Remove an enemy from its squad"""
        if hasattr(enemy, 'squad') and enemy.squad:
            enemy.squad.remove_member(enemy)
            
    def update(self, game_state):
        """Update all squads"""
        # Remove empty squads
        self.squads = [squad for squad in self.squads if squad.members]
        
        for squad in self.squads:
            squad.update(game_state)
            
    def get_squad_by_enemy(self, enemy):
        """Get the squad an enemy belongs to"""
        if hasattr(enemy, 'squad'):
            return enemy.squad
        return None
        
    def create_squad_from_enemies(self, enemies):
        """Create a squad from a list of enemies"""
        squad = self.create_squad()
        for enemy in enemies:
            squad.add_member(enemy)
        return squad
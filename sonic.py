"""sonic class"""
from entity import Entity
from register import height
import pybullet as p

class Sonic(Entity):
    """init sonic"""
    def __init__(self, rect):
        # Call parent constructor with appropriate physical properties
        Entity.__init__(self, rect, mass=1.0, friction=0.8, restitution=0.2)
        self.health = 3
        
    def sonic_pos_restriction(self, zone):
        """restriction of sonic"""
        # Get position from PyBullet
        position, orientation = p.getBasePositionAndOrientation(self.rigid_body)
        pos_x, pos_y = position[0], position[2]
        
        idk = self.rect.size[1]
        if pos_y + idk > zone.bottom:
            # Set position directly in PyBullet
            p.resetBasePositionAndOrientation(
                self.rigid_body,
                [pos_x, 0, zone.bottom - idk - self.rect.height/2],
                orientation
            )
            # Reset velocity to stop bouncing
            p.resetBaseVelocity(self.rigid_body, [0, 0, 0])
        if pos_y < zone.top:
            # Set position directly in PyBullet
            p.resetBasePositionAndOrientation(
                self.rigid_body,
                [pos_x, 0, zone.top - self.rect.height/2],
                orientation
            )
            # Reset velocity
            p.resetBaseVelocity(self.rigid_body, [0, 0, 0])

    def on_floor(self):
        """check if sonic is on floor or not"""
        # Get position from PyBullet
        position, _ = p.getBasePositionAndOrientation(self.rigid_body)
        return abs(position[2] - (height - 200 - 144 - self.rect.height/2)) < 0.1

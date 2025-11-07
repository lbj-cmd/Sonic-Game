"""mother class entity"""
import pybullet as p
import pybullet_data
import os

# Initialize PyBullet physics engine (only once)
_pybullet_initialized = False

def _initialize_pybullet():
    global _pybullet_initialized
    if not _pybullet_initialized:
        p.connect(p.DIRECT)  # Use DIRECT mode for non-graphical
        p.setAdditionalSearchPath(pybullet_data.getDataPath())
        p.setGravity(0, 0, -9.81)  # Using z-axis for gravity
        _pybullet_initialized = True

class Entity:
    """init an entity"""
    def __init__(self, rect, mass=1.0, friction=0.5, restitution=0.0):
        # Initialize PyBullet if not already initialized
        _initialize_pybullet()
        
        self.rect = rect
        self.position = self.rect.topleft
        self.mass = mass
        self.friction = friction
        self.restitution = restitution
        
        # Create PyBullet collision shape and rigid body
        self.collision_shape = p.createCollisionShape(
            p.GEOM_BOX, 
            halfExtents=[self.rect.width/2, 1, self.rect.height/2]  # Using y-axis as depth
        )
        
        self.rigid_body = p.createMultiBody(
            baseMass=self.mass,
            baseCollisionShapeIndex=self.collision_shape,
            basePosition=[self.position[0] + self.rect.width/2, 0, self.position[1] + self.rect.height/2]  # Center position
        )
        
        # Set physical properties
        p.changeDynamics(
            self.rigid_body,
            -1,
            lateralFriction=self.friction,
            restitution=self.restitution
        )

    def change_speed(self, acceleration):
        """changing the speed of the entity"""
        # Convert acceleration to PyBullet force (F = ma)
        force = [acceleration[0] * self.mass, 0, acceleration[1] * self.mass]
        p.applyCentralImpulse(self.rigid_body, force)

    def change_position(self, time, wind_force=(0, 0)):
        """changing the position of the entity using PyBullet physics"""
        # Apply wind force
        if wind_force != (0, 0):
            wind_force_pybullet = [wind_force[0], 0, wind_force[1]]
            p.applyCentralImpulse(self.rigid_body, wind_force_pybullet)
        
        # Step the physics simulation
        p.stepSimulation()
        
        # Get the new position and velocity from PyBullet
        position, orientation = p.getBasePositionAndOrientation(self.rigid_body)
        velocity, angular_velocity = p.getBaseVelocity(self.rigid_body)
        
        # Update the entity's position and rect
        self.position = (position[0] - self.rect.width/2, position[2] - self.rect.height/2)
        self.rect.bottomleft = self.position
        
        # Log physics update as per test case 2
        print(f"Physics update: velocity={velocity}, position={position}")

    def check_collision(self, other):
        """Check if this entity collides with another entity"""
        # Check for collision using PyBullet
        collision = p.getContactPoints(self.rigid_body, other.rigid_body)
        if collision:
            # Calculate impact force
            impact_force = 0
            for contact in collision:
                force = contact[9]  # Contact force vector
                impact_force += (force[0]**2 + force[1]**2 + force[2]**2)**0.5
            return True, impact_force
        return False, 0

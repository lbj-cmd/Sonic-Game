import pybullet as p
import pybullet_data
import time

# Connect to PyBullet
p.connect(p.GUI)

# Set up the environment
p.setAdditionalSearchPath(pybullet_data.getDataPath())
p.setGravity(0, 0, -9.81)

# Create a plane
plane_id = p.loadURDF("plane.urdf")

# Create a cube
cube_id = p.loadURDF("cube.urdf", basePosition=[0, 0, 1])

# Run the simulation for a few seconds
for i in range(1000):
    p.stepSimulation()
    time.sleep(1/240)

# Disconnect from PyBullet
p.disconnect()
print("PyBullet test completed successfully!")
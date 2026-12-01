"""
spawn_obstacle.py
-----------------
Utility script to teleport a stationary vehicle directly in front of the ego vehicle.
Used to test the Radar and Ultrasonic sensors.
"""

import carla
import time
import math

def main():
    client = carla.Client('127.0.0.1', 2000)
    client.set_timeout(5.0)
    world = client.get_world()
    
    # Fail-proof way to find the ego vehicle
    ego_vehicle = None
    
    all_vehicles = world.get_actors().filter('vehicle.*')
    all_sensors = world.get_actors().filter('sensor.*')
    print(f"DEBUG: Found {len(all_vehicles)} vehicles in the world.")
    print(f"DEBUG: Found {len(all_sensors)} sensors in the world.")
    
    if len(all_vehicles) == 0:
        print("CRITICAL ERROR: CARLA returned 0 vehicles! This means main.py is NOT running or CARLA is frozen.")
        return
        
    # Method: Just grab the first vehicle that has ANY sensor attached to it
    for sensor in all_sensors:
        if sensor.parent and 'vehicle' in sensor.parent.type_id:
            print(f"DEBUG: Found a sensor ({sensor.type_id}) attached to a vehicle! This is our Ego Vehicle.")
            ego_vehicle = sensor.parent
            break
            
    # Fallback: Just grab the absolute first vehicle in the array.
    if not ego_vehicle:
        print("DEBUG: No sensors attached to any vehicle. Grabbing the first vehicle in the array as a fallback.")
        ego_vehicle = all_vehicles[0]

    if not ego_vehicle:
        print("Error: Ego vehicle not found. Make sure main.py is running.")
        return

    # Get Ego's current location and forward vector
    ego_transform = ego_vehicle.get_transform()
    ego_loc = ego_transform.location
    ego_fwd = ego_transform.get_forward_vector()

    # Calculate a position exactly 4 meters in front of the ego vehicle
    spawn_distance = 4.0
    spawn_loc = carla.Location(
        x=ego_loc.x + (ego_fwd.x * spawn_distance),
        y=ego_loc.y + (ego_fwd.y * spawn_distance),
        z=ego_loc.z + 0.5
    )
    spawn_transform = carla.Transform(spawn_loc, ego_transform.rotation)

    # Spawn a stationary test car
    bp_library = world.get_blueprint_library()
    vehicle_bp = bp_library.find('vehicle.tesla.model3')
    vehicle_bp.set_attribute('color', '255,0,0') # Red car
    
    print(f"Spawning test obstacle 4 meters in front of Ego Vehicle...")
    obstacle = world.try_spawn_actor(vehicle_bp, spawn_transform)

    if obstacle:
        print("Successfully spawned test obstacle!")
        print("Check your dashboard: Radar should read ~4m, Ultrasonic should show PROXIMITY WARNING.")
        print("The obstacle will automatically disappear in 10 seconds.")
        
        # Apply brakes so it doesn't roll
        control = carla.VehicleControl()
        control.brake = 1.0
        obstacle.apply_control(control)
        
        time.sleep(10)
        obstacle.destroy()
        print("Obstacle removed. Ultrasonic should now be CLEAR.")
    else:
        print("Failed to spawn obstacle. There might be a collision at that spot.")

if __name__ == '__main__':
    main()

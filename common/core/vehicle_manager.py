"""
vehicle_manager.py
------------------
Spawns, configures, and destroys the ego vehicle.

Changes from Phase 1:
  - Robust spawn: iterates all spawn points if preferred index is occupied.
  - Autopilot: enables CARLA Traffic Manager autopilot after spawn.
  - Speed: TARGET_SPEED from config applied via Traffic Manager.
  - Fallback: if autopilot fails, applies raw throttle so car still moves.
"""

import random
from typing import Optional

import carla

import config

class VehicleManager:

    def __init__(self, world: carla.World, client: carla.Client) -> None:
        self._world: carla.World             = world
        self._client: carla.Client           = client
        self._vehicle: Optional[carla.Actor] = None
        self._tm                             = None   # Traffic Manager reference
        self._npc_vehicles: list[carla.Actor] = []

    # ------------------------------------------------------------------
    # PUBLIC INTERFACE
    # ------------------------------------------------------------------

    def spawn(self) -> carla.Actor:
        """
        Spawn the ego vehicle.

        Tries VEHICLE_SPAWN_INDEX first. If that point is occupied,
        iterates through every spawn point until one succeeds.
        Raises RuntimeError only if every point fails.
        """
        blueprint_library = self._world.get_blueprint_library()
        vehicle_bp = blueprint_library.find(config.VEHICLE_BLUEPRINT_ID)

        if vehicle_bp is None:
            available = [bp.id for bp in blueprint_library.filter("vehicle.*")]
            raise RuntimeError(
                f"[VehicleManager] Blueprint '{config.VEHICLE_BLUEPRINT_ID}' "
                f"not found. Available: {available}"
            )

        if vehicle_bp.has_attribute("color"):
            color = random.choice(
                vehicle_bp.get_attribute("color").recommended_values
            )
            vehicle_bp.set_attribute("color", color)
            
        if vehicle_bp.has_attribute('role_name'):
            vehicle_bp.set_attribute('role_name', 'hero')

        spawn_points = self._world.get_map().get_spawn_points()
        if not spawn_points:
            raise RuntimeError("[VehicleManager] Map has no spawn points.")

        # Build a priority-ordered list: preferred index first, then the rest.
        preferred = min(config.VEHICLE_SPAWN_INDEX, len(spawn_points) - 1)
        indices = [preferred] + [
            i for i in range(len(spawn_points)) if i != preferred
        ]

        for idx in indices:
            actor = self._world.try_spawn_actor(vehicle_bp, spawn_points[idx])
            if actor is not None:
                self._vehicle = actor
                print(
                    f"[VehicleManager] Spawned '{config.VEHICLE_BLUEPRINT_ID}' "
                    f"at spawn point {idx}  "
                    f"(x={spawn_points[idx].location.x:.1f}, "
                    f"y={spawn_points[idx].location.y:.1f})  "
                    f"Actor ID={actor.id}"
                )
                self._enable_autopilot()
                return self._vehicle

        raise RuntimeError(
            "[VehicleManager] All spawn points are occupied. "
            "Restart CARLA or increase map traffic capacity."
        )

    def spawn_traffic(self, count: int = 20) -> None:
        """
        Spawn NPC vehicles to create realistic background traffic.
        """
        blueprint_library = self._world.get_blueprint_library()
        blueprints = blueprint_library.filter("vehicle.*")
        # Filter out some unmanageable vehicles
        blueprints = [bp for bp in blueprints if int(bp.get_attribute('number_of_wheels')) == 4]
        
        spawn_points = self._world.get_map().get_spawn_points()
        random.shuffle(spawn_points)
        
        spawned = 0
        for sp in spawn_points:
            if spawned >= count:
                break
                
            bp = random.choice(blueprints)
            if bp.has_attribute('color'):
                color = random.choice(bp.get_attribute('color').recommended_values)
                bp.set_attribute('color', color)
                
            bp.set_attribute('role_name', 'autopilot')
            
            npc = self._world.try_spawn_actor(bp, sp)
            if npc is not None:
                npc.set_autopilot(True, config.TM_PORT)
                self._npc_vehicles.append(npc)
                spawned += 1
                
        print(f"[VehicleManager] Spawned {spawned} NPC vehicles for background traffic.")

    def destroy(self) -> None:
        """Destroy the vehicle actor, NPCs, and release CARLA resources."""
        # Destroy NPCs
        if self._npc_vehicles:
            print(f"[VehicleManager] Destroying {len(self._npc_vehicles)} NPC vehicles...")
            self._client.apply_batch([carla.command.DestroyActor(x) for x in self._npc_vehicles])
            self._npc_vehicles.clear()

        # Destroy Ego
        if self._vehicle is not None and self._vehicle.is_alive:
            print(f"[VehicleManager] Destroying ego vehicle (ID={self._vehicle.id}) ...")
            self._vehicle.destroy()
            self._vehicle = None
            print("[VehicleManager] Vehicle destroyed.")

    # ------------------------------------------------------------------
    # PROPERTIES
    # ------------------------------------------------------------------

    @property
    def vehicle(self) -> Optional[carla.Actor]:
        return self._vehicle

    # ------------------------------------------------------------------
    # PRIVATE
    # ------------------------------------------------------------------

    def _enable_autopilot(self) -> None:
        """
        Enable autopilot via Traffic Manager.

        set_synchronous_mode(True) must be called before set_autopilot(True).
        world.tick() advances the TM automatically in sync mode — no
        separate tm.tick() call is needed or available in CARLA 0.9.16.
        """
        if not config.ENABLE_AUTOPILOT:
            print("[VehicleManager] Autopilot disabled in config.")
            return

        if self._vehicle is None:
            return

        try:
            # BUG FIX: Get TM from the exact same client instance ticking the world.
            self._tm = self._client.get_trafficmanager(config.TM_PORT)

            # Must be set before set_autopilot() in synchronous mode.
            self._tm.set_synchronous_mode(config.SYNCHRONOUS_MODE)
            
            # Disable hybrid physics so single-vehicle demo never goes inert 
            # if the TM believes it's outside active radius.
            self._tm.set_hybrid_physics_mode(False)

            # Negative value = drive faster than speed limit.
            # Positive value = drive slower than speed limit.
            reference_speed = 30.0  # km/h (CARLA Town default limit)
            pct_diff = (
                (reference_speed - config.TARGET_SPEED) / reference_speed
            ) * 100.0
            self._tm.vehicle_percentage_speed_difference(self._vehicle, pct_diff)

            # Disable random lane changes to avoid crashes during experiments.
            self._tm.auto_lane_change(self._vehicle, False)

            # Ensure the car doesn't get stuck waiting at red lights, stop signs, or crosswalks forever.
            self._tm.ignore_lights_percentage(self._vehicle, 100)
            self._tm.ignore_signs_percentage(self._vehicle, 100)
            self._tm.ignore_walkers_percentage(self._vehicle, 100)
            
            # RE-ENABLED COLLISION AVOIDANCE FOR VEHICLES (so it stops for traffic)
            self._tm.ignore_vehicles_percentage(self._vehicle, 0)

            self._vehicle.set_autopilot(True, config.TM_PORT)

            print(
                f"[VehicleManager] Autopilot ON  "
                f"(target ~{config.TARGET_SPEED:.0f} km/h, "
                f"TM port {config.TM_PORT})."
            )

        except Exception as exc:
            print(
                f"[VehicleManager] Traffic Manager unavailable ({exc}). "
                f"Applying throttle fallback."
            )
            self._apply_throttle_fallback()

    def _apply_throttle_fallback(self) -> None:
        """Apply fixed throttle so the vehicle moves even without TM."""
        if self._vehicle is None:
            return
        control = carla.VehicleControl()
        control.throttle = 0.5
        control.steer    = 0.0
        control.brake    = 0.0
        self._vehicle.apply_control(control)
        print("[VehicleManager] Throttle fallback applied (throttle=0.5).")

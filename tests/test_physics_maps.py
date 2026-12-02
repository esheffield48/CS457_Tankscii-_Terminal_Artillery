"""Unit tests for Tankscii map presets, terrain collision, and random map default."""

from __future__ import annotations

import unittest

import server
from tankscii.physics import (
    BOARD_WIDTH,
    MAP_PRESETS,
    MAX_TERRAIN_HEIGHT,
    MIN_TERRAIN_HEIGHT,
    PLAYER_1_START_X,
    PLAYER_2_START_X,
    build_board_matrix,
    create_initial_tanks,
    create_initial_terrain,
    simulate_ballistic_shot,
)
from tankscii.renderer import render_battlefield_ascii


class TestMapPresetsAndPhysics(unittest.TestCase):
    """Verify procedural/preset maps, collision fixes, and terrain rendering."""

    def test_all_presets_dimensions_bounds_and_spawn_pads(self) -> None:
        """Every preset produces 80 columns in bounds with level spawn pads."""
        for preset in MAP_PRESETS:
            heights = create_initial_terrain(preset=preset, seed=42)
            self.assertEqual(len(heights), BOARD_WIDTH)
            for height in heights:
                self.assertGreaterEqual(height, MIN_TERRAIN_HEIGHT)
                self.assertLessEqual(height, MAX_TERRAIN_HEIGHT)

            p1_pad = heights[PLAYER_1_START_X - 2 : PLAYER_1_START_X + 3]
            p2_pad = heights[PLAYER_2_START_X - 2 : PLAYER_2_START_X + 3]
            self.assertEqual(len(set(p1_pad)), 1, f"{preset} P1 pad not flat")
            self.assertEqual(len(set(p2_pad)), 1, f"{preset} P2 pad not flat")

    def test_hills_seed_reproducibility(self) -> None:
        """HILLS preset with the same seed is deterministic and non-flat."""
        hills_a = create_initial_terrain(preset="HILLS", seed=1234)
        hills_b = create_initial_terrain(preset="HILLS", seed=1234)
        self.assertEqual(hills_a, hills_b)
        self.assertGreater(len(set(hills_a)), 1)

    def test_invalid_preset_raises_value_error(self) -> None:
        """Unknown map preset names raise ValueError."""
        with self.assertRaises(ValueError):
            create_initial_terrain(preset="VOLCANO")

    def test_canyon_renders_clean_surface_without_craters(self) -> None:
        """Natural valleys below y=6 render as '=' rather than '_' craters."""
        heights = create_initial_terrain(preset="CANYON")
        tanks = create_initial_tanks(heights)
        board = build_board_matrix(heights, tanks, craters=[])
        self.assertEqual(heights[40], 2)
        self.assertEqual(board[2][40], "=")

    def test_render_battlefield_ascii_uses_server_terrain_heights(self) -> None:
        """render_battlefield_ascii renders PEAK mountain and surface tanks."""
        heights = create_initial_terrain(preset="PEAK")
        tanks = create_initial_tanks(heights)
        ascii_board = render_battlefield_ascii(
            tanks=tanks,
            craters=[],
            terrain_heights=heights,
        )
        rows = ascii_board.splitlines()
        self.assertEqual(rows[24 - heights[40]][40 + 1], "=")
        self.assertEqual(rows[24 - heights[10]][10 + 1], "1")

    def test_ascending_shot_impacts_central_mountain(self) -> None:
        """A low-angle shot hits the central PEAK instead of tunneling through."""
        heights = create_initial_terrain(preset="PEAK")
        tanks = create_initial_tanks(heights)
        craters: list[dict[str, int]] = []
        result = simulate_ballistic_shot(
            shooter_id="Player_1",
            angle_degrees=15,
            power_percent=90,
            tanks=tanks,
            terrain_heights=heights,
            craters=craters,
        )
        impact_x, _ = result["impact"]["coord"]
        self.assertLess(impact_x, 50)
        self.assertEqual(result["damage_by_player"]["Player_2"], 0)


class TestServerMapArgs(unittest.TestCase):
    """Verify --map server CLI selection and random map default."""

    def test_default_server_selects_random_map(self) -> None:
        """Standard server mode defaults to a random non-flat map."""
        args = server.parse_server_arguments(["-p", "8080"])
        self.assertEqual(args.map_preset, "RANDOM")
        srv = server.TanksciiServer(port=args.port, map_preset=args.map_preset)
        self.assertIn(
            srv._resolve_map_preset(), ("PEAK", "CANYON", "FORTRESS", "HILLS")
        )

    def test_explicit_map_override(self) -> None:
        """--map selects the requested preset."""
        args = server.parse_server_arguments(["-p", "8080", "--map", "CANYON"])
        srv = server.TanksciiServer(port=args.port, map_preset=args.map_preset)
        self.assertEqual(srv._resolve_map_preset(), "CANYON")


if __name__ == "__main__":
    unittest.main()

"""Legend Knowledge: Game Create (Architecting and building games)."""

GAME_CREATE_LEGEND_KNOWLEDGE = {
    "title": "Legend Game Create Knowledge",
    "architecture_and_loop": [
        "Decouple simulation logic from rendering; clamp delta time (dt) so tab switches or lag spikes do not tunnel physics.",
        "Use Finite State Machines (FSM) or state stacks for player/enemy/UI states (Idle, Move, Attack, Stagger, Pause)."
    ],
    "physics_and_collision": [
        "Separate horizontal (X) and vertical (Y) axis movement resolution to prevent corner snagging.",
        "Use broad-phase (spatial grid / bounding boxes) before narrow-phase checks to keep collision fast."
    ],
    "ai_and_navigation": [
        "Combine grid/navmesh pathfinding (A*) with local steering/obstacle avoidance for smooth movement.",
        "Use utility scoring or behavior trees/FSMs so NPCs switch goals cleanly based on health, range, and threat."
    ],
    "optimization_and_reliability": [
        "Use object pooling for frequent entities (projectiles, particles, enemies) to avoid garbage-collection hitches.",
        "Keep data-driven configs (JSON/tables) for tuning speeds, damage, and waves without rewriting core logic.",
        "Version save data schemas and seed RNG cleanly for reproducible debugging and testing."
    ]
}

def get_game_create_legend_knowledge():
    return GAME_CREATE_LEGEND_KNOWLEDGE

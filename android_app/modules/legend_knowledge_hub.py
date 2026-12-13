"""Unified Legend Knowledge Hub: Gaming Knowledge, Game Create, and Game Play."""

LEGEND_KNOWLEDGE = {
    "gaming_knowledge": {
        "title": "Legend Gaming Knowledge",
        "core_loop_and_pacing": [
            "Core loop = Action -> Feedback -> Reward -> Progression.",
            "Micro-pacing (seconds), mid-pacing (minutes), and macro-pacing (sessions) keep tension balanced.",
            "Clear affordances and audio-visual telegraphing reduce player confusion without text walls."
        ],
        "performance_and_network": [
            "Consistent frame times (frametime stability) matter more than raw peak FPS spikes.",
            "Low latency (ping) and low jitter keep hit-registration and movement sync predictable.",
            "Input lag stems from display refresh, vsync/buffer queue, polling rate, and simulation tick rate."
        ],
        "systems_balance_and_meta": [
            "Risk-reward curves: high-commitment moves need clear counterplay or punishable recovery windows.",
            "Counter-pick and rock-paper-scissors ecosystems prevent a single dominant strategy from locking the meta.",
            "Economy and snowballing require catch-up mechanics or diminishing returns so matches stay competitive."
        ],
        "level_and_encounter_design": [
            "Sightlines, cover density, choke points, and flanking routes shape tactical movement.",
            "Gradual mechanic introduction teaches rules through safe play before combining hazards."
        ]
    },
    "game_create": {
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
    },
    "game_play": {
        "title": "Legend Game Play Knowledge",
        "mechanics_and_execution": [
            "Respect startup, active, and recovery frames; punish unsafe whiffs instead of trading blindly.",
            "Use clean movement (spacing, micro-adjustments, strafing) to bait attacks and control range."
        ],
        "awareness_and_reading": [
            "Watch enemy wind-up animations, audio cues, and habit patterns rather than reacting late.",
            "Track minimap, cooldowns, ammo/energy, and objective timers simultaneously."
        ],
        "decision_and_resource_control": [
            "Evaluate expected value: take high-percentage plays when ahead; create variance or play for picks when behind.",
            "Preserve mobility and defensive cooldowns for high-threat windows instead of spending them on low value."
        ],
        "automation_and_control_principles": [
            "Read state cleanly -> filter noise/debounce inputs -> execute bounded actions with safe fallbacks.",
            "Always enforce a manual kill-switch / override so human control takes priority anytime."
        ]
    }
}

def get_legend_knowledge(pillar: str = "all"):
    key = (pillar or "all").strip().lower()
    if key == "all":
        return LEGEND_KNOWLEDGE
    if key in LEGEND_KNOWLEDGE:
        return LEGEND_KNOWLEDGE[key]
    raise ValueError(f"Unknown pillar '{pillar}'. Choose from: all, gaming_knowledge, game_create, game_play")

if __name__ == "__main__":
    for k, v in get_legend_knowledge("all").items():
        print(f"=== {v['title']} ({k}) ===")
        for section, tips in v.items():
            if section == "title":
                continue
            print(f"  [{section}]")
            for tip in tips:
                print(f"    - {tip}")

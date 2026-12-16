"""Legend Knowledge: Game Play (Executing, adapting, and winning in gameplay)."""

GAME_PLAY_LEGEND_KNOWLEDGE = {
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

def get_game_play_legend_knowledge():
    return GAME_PLAY_LEGEND_KNOWLEDGE

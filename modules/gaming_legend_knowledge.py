"""Legend Knowledge: Gaming Knowledge (Understanding games deeply)."""

GAMING_LEGEND_KNOWLEDGE = {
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
}

def get_gaming_legend_knowledge():
    return GAMING_LEGEND_KNOWLEDGE

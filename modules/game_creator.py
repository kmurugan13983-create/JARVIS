from pathlib import Path
import zipfile
import re
import shutil
import subprocess

BASE = Path.home() / "JARVIS"
GAMES = BASE / "Games"

FILES = {
"project.godot": r'''
config_version=5

[application]
config/name="JARVIS Battle Royale"
run/main_scene="res://Main.tscn"

[rendering]
renderer/rendering_method="gl_compatibility"
renderer/rendering_method.mobile="gl_compatibility"
''',

"Main.tscn": r'''
[gd_scene load_steps=2 format=3]

[ext_resource type="Script" path="res://scripts/game.gd" id="1"]

[node name="BattleRoyale" type="Node3D"]
script = ExtResource("1")
''',

"scripts/player.gd": r'''
extends CharacterBody3D

var speed = 7.0
var health = 100.0
var fire_timer = 0.0
var controls = Vector2.ZERO
var touch_fire = false
var game = null
var camera_pivot: Node3D

func _ready():
    var capsule = CapsuleMesh.new()
    capsule.radius = 0.45
    capsule.height = 1.8
    var visual = MeshInstance3D.new()
    visual.mesh = capsule
    visual.position.y = 0.9
    add_child(visual)

    var collision = CollisionShape3D.new()
    var shape = CapsuleShape3D.new()
    shape.radius = 0.45
    shape.height = 1.8
    collision.shape = shape
    collision.position.y = 0.9
    add_child(collision)

    camera_pivot = Node3D.new()
    camera_pivot.position.y = 1.5
    add_child(camera_pivot)

    var camera = Camera3D.new()
    camera.position = Vector3(0, 2.0, 6.0)
    camera.rotation_degrees.x = -12
    camera.current = true
    camera_pivot.add_child(camera)

func set_control(value: Vector2):
    controls = value

func set_fire(value: bool):
    touch_fire = value

func _physics_process(delta):
    fire_timer = maxf(0.0, fire_timer - delta)

    var move = controls
    move.x += Input.get_action_strength("move_right")
    move.x -= Input.get_action_strength("move_left")
    move.y += Input.get_action_strength("move_back")
    move.y -= Input.get_action_strength("move_forward")
    move = move.limit_length(1.0)

    var direction = Vector3(move.x, 0, move.y)
    velocity.x = direction.x * speed
    velocity.z = direction.z * speed

    if not is_on_floor():
        velocity.y -= 20.0 * delta
    else:
        velocity.y = 0

    move_and_slide()

    if (Input.is_action_pressed("fire") or touch_fire) and fire_timer <= 0:
        shoot()

func shoot():
    fire_timer = 0.25
    var camera = camera_pivot.get_child(0) as Camera3D
    var origin = camera.global_position
    var end = origin + -camera.global_transform.basis.z * 100.0

    var query = PhysicsRayQueryParameters3D.create(origin, end)
    query.exclude = [self]
    var result = get_world_3d().direct_space_state.intersect_ray(query)

    if result and result.collider.has_method("take_damage"):
        result.collider.take_damage(25)

func take_damage(amount):
    health -= amount
    if health <= 0:
        health = 0
        set_physics_process(false)
        if game:
            game.player_died()
''',

"scripts/enemy.gd": r'''
extends CharacterBody3D

var health = 100.0
var target: Node3D
var attack_timer = 0.0
var speed = 3.0

func _ready():
    var mesh = MeshInstance3D.new()
    var capsule = CapsuleMesh.new()
    capsule.radius = 0.5
    capsule.height = 1.8
    mesh.mesh = capsule
    mesh.position.y = 0.9
    var material = StandardMaterial3D.new()
    material.albedo_color = Color(0.85, 0.12, 0.1)
    mesh.material_override = material
    add_child(mesh)

    var collision = CollisionShape3D.new()
    var shape = CapsuleShape3D.new()
    shape.radius = 0.5
    shape.height = 1.8
    collision.shape = shape
    collision.position.y = 0.9
    add_child(collision)

func _physics_process(delta):
    if not is_instance_valid(target):
        return

    attack_timer -= delta
    var direction = target.global_position - global_position
    direction.y = 0

    if direction.length() > 1.8:
        velocity.x = direction.normalized().x * speed
        velocity.z = direction.normalized().z * speed
    else:
        velocity.x = 0
        velocity.z = 0
        if attack_timer <= 0:
            target.take_damage(8)
            attack_timer = 1.0

    if not is_on_floor():
        velocity.y -= 20.0 * delta
    else:
        velocity.y = 0

    move_and_slide()

func take_damage(amount):
    health -= amount
    if health <= 0:
        queue_free()
''',

"scripts/game.gd": r'''
extends Node3D

const PlayerScript = preload("res://scripts/player.gd")
const EnemyScript = preload("res://scripts/enemy.gd")

var player
var enemies = []
var zone_radius = 65.0
var zone_timer = 0.0
var match_over = false
var status_label: Label

func _ready():
    create_world()
    create_player()
    create_enemies()
    create_ui()

func create_world():
    var environment = WorldEnvironment.new()
    var env = Environment.new()
    env.background_mode = Environment.BG_SKY
    env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
    env.ambient_light_color = Color(0.65, 0.72, 0.85)
    environment.environment = env
    add_child(environment)

    var sun = DirectionalLight3D.new()
    sun.rotation_degrees = Vector3(-55, -30, 0)
    sun.light_energy = 1.2
    add_child(sun)

    var ground = StaticBody3D.new()
    var floor_mesh = MeshInstance3D.new()
    var plane = BoxMesh.new()
    plane.size = Vector3(140, 1, 140)
    floor_mesh.mesh = plane
    var grass = StandardMaterial3D.new()
    grass.albedo_color = Color(0.18, 0.38, 0.16)
    floor_mesh.material_override = grass
    ground.add_child(floor_mesh)

    var floor_collision = CollisionShape3D.new()
    var box = BoxShape3D.new()
    box.size = Vector3(140, 1, 140)
    floor_collision.shape = box
    ground.add_child(floor_collision)
    ground.position.y = -0.5
    add_child(ground)

    for i in range(35):
        var obstacle = StaticBody3D.new()
        var mesh = MeshInstance3D.new()
        var block = BoxMesh.new()
        block.size = Vector3(randf_range(2, 5), randf_range(2, 6), randf_range(2, 5))
        mesh.mesh = block
        var mat = StandardMaterial3D.new()
        mat.albedo_color = Color(0.35, 0.3, 0.22)
        mesh.material_override = mat
        obstacle.add_child(mesh)
        var shape_node = CollisionShape3D.new()
        var shape = BoxShape3D.new()
        shape.size = block.size
        shape_node.shape = shape
        obstacle.add_child(shape_node)
        obstacle.position = Vector3(randf_range(-55,55), block.size.y/2, randf_range(-55,55))
        add_child(obstacle)

func create_player():
    player = PlayerScript.new()
    player.position = Vector3(0, 1, 0)
    player.game = self
    add_child(player)

func create_enemies():
    for i in range(12):
        var enemy = EnemyScript.new()
        enemy.position = Vector3(randf_range(-45,45), 1, randf_range(-45,45))
        enemy.target = player
        add_child(enemy)
        enemies.append(enemy)

func create_ui():
    var layer = CanvasLayer.new()
    add_child(layer)

    var panel = VBoxContainer.new()
    panel.position = Vector2(12, 10)
    layer.add_child(panel)

    status_label = Label.new()
    status_label.add_theme_font_size_override("font_size", 20)
    panel.add_child(status_label)

    var controls = HBoxContainer.new()
    controls.position = Vector2(10, 420)
    layer.add_child(controls)

    add_control_button(controls, "LEFT", Vector2(-1,0))
    add_control_button(controls, "RIGHT", Vector2(1,0))
    add_control_button(controls, "FORWARD", Vector2(0,-1))
    add_control_button(controls, "BACK", Vector2(0,1))

    var fire = Button.new()
    fire.text = "FIRE"
    fire.custom_minimum_size = Vector2(90, 65)
    fire.position = Vector2(270, -70)
    controls.add_child(fire)
    fire.button_down.connect(func(): player.set_fire(true))
    fire.button_up.connect(func(): player.set_fire(false))

func add_control_button(parent, caption, direction):
    var button = Button.new()
    button.text = caption
    button.custom_minimum_size = Vector2(75, 65)
    parent.add_child(button)
    button.button_down.connect(func(): player.set_control(direction))
    button.button_up.connect(func(): player.set_control(Vector2.ZERO))

func player_died():
    match_over = true
    status_label.text = "DEFEAT - GAME OVER"

func _process(delta):
    if match_over:
        return

    zone_timer += delta
    if zone_timer > 12:
        zone_timer = 0
        zone_radius = maxf(12, zone_radius - 5)

    if is_instance_valid(player):
        if Vector2(player.global_position.x, player.global_position.z).length() > zone_radius:
            player.take_damage(5 * delta)

        var alive = 0
        for enemy in enemies:
            if is_instance_valid(enemy):
                alive += 1

        status_label.text = "HP: %d   ENEMIES: %d   SAFE ZONE: %d" % [
            player.health, alive, int(zone_radius)
        ]

        if alive == 0:
            status_label.text = "VICTORY! ALL ENEMIES DEFEATED"
            match_over = true
''',

"README.txt": r'''
JARVIS BATTLE ROYALE - GODOT 4 PROJECT

Features:
- Procedural 3D island arena
- Third-person player and camera
- Enemy bots that chase and attack
- Raycast shooting
- Health and damage
- Shrinking safe zone
- On-screen movement and fire buttons

Requirements:
Godot Engine 4.x

Open project.godot in Godot 4 and press F6/F5.
Android APK requires Godot Android export templates,
Android SDK, Java and export configuration.
This is an offline playable prototype, not a finished
commercial multiplayer battle royale.
'''
}

REQUIRED = list(FILES.keys())

def write_project(folder):
    for name, content in FILES.items():
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content.strip() + "\n", encoding="utf-8")

def validate_and_repair(folder):
    print("\n===== AUTO FILE CHECK =====")
    for name in REQUIRED:
        path = folder / name
        if not path.exists() or path.stat().st_size == 0:
            print("REPAIR:", name)
            content = FILES[name]
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content.strip() + "\n", encoding="utf-8")
        else:
            print("PASS:", name)

    # Repair all generated files from known-good templates
    # if a required project file is missing or empty.
    bad = [name for name in REQUIRED
           if not (folder / name).exists()
           or (folder / name).stat().st_size == 0]
    if bad:
        write_project(folder)

    return all((folder / name).exists() and
               (folder / name).stat().st_size > 0
               for name in REQUIRED)

def game_creator():
    print("\n===== JARVIS AUTO 3D GAME CREATOR =====")
    title = input("Game name [JARVIS_BATTLE_ROYALE]: ").strip()
    title = re.sub(r"[^A-Za-z0-9_-]+", "_", title)
    if not title:
        title = "JARVIS_BATTLE_ROYALE"

    folder = GAMES / title
    folder.mkdir(parents=True, exist_ok=True)

    print("\n[1] AUTO FILL PROJECT FILES")
    write_project(folder)

    print("[2] AUTO REPAIR + VALIDATION")
    if not validate_and_repair(folder):
        print("PROJECT CHECK: FAIL")
        return

    print("[3] GODOT ENGINE CHECK")
    godot = shutil.which("godot") or shutil.which("godot4")
    if godot:
        try:
            result = subprocess.run(
                [godot, "--headless", "--path", str(folder),
                 "--editor", "--quit"],
                capture_output=True, text=True, timeout=90
            )
            if result.returncode == 0:
                print("GODOT IMPORT CHECK: PASS")
            else:
                print("GODOT IMPORT CHECK: FAIL")
                print((result.stderr or result.stdout)[-1500:])
        except Exception as exc:
            print("GODOT CHECK ERROR:", exc)
    else:
        print("GODOT CHECK: NOT INSTALLED")
        print("Project files generated; open with Godot 4 on a supported device.")

    print("[4] ZIP EXPORT")
    zip_path = GAMES / (title + ".zip")
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in folder.rglob("*"):
            if path.is_file():
                archive.write(path, path.relative_to(GAMES))

    print("\n===== JARVIS GAME REPORT =====")
    print("PROJECT:", folder)
    print("ZIP:", zip_path)
    print("PROJECT FILES:", sum(1 for p in folder.rglob("*") if p.is_file()))
    print("AUTO FILL: PASS")
    print("AUTO REPAIR: PASS")
    print("FILE VALIDATION: PASS")
    print("APK: NOT BUILT - Android export setup required")
    print("===== COMPLETE =====")

if __name__ == "__main__":
    game_creator()

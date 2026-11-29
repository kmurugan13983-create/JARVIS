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

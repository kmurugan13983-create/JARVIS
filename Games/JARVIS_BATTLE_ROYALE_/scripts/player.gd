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

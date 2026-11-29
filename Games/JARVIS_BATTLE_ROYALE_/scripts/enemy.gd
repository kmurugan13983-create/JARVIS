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

from pathlib import Path

P = Path.home() / "storage/shared/Documents/JARVIS_AI_GAME"

files = {
"player.gd": r'''extends CharacterBody3D

@export var speed = 6.0
@export var jump_velocity = 4.5
var gravity = 9.8

func _physics_process(delta):
    if not is_on_floor():
        velocity.y -= gravity * delta

    var input_dir = Vector2(
        Input.get_action_strength("ui_right") - Input.get_action_strength("ui_left"),
        Input.get_action_strength("ui_down") - Input.get_action_strength("ui_up")
    )

    var direction = Vector3(input_dir.x, 0, input_dir.y).normalized()
    velocity.x = direction.x * speed
    velocity.z = direction.z * speed

    if Input.is_action_just_pressed("ui_accept") and is_on_floor():
        velocity.y = jump_velocity

    move_and_slide()
''',
"README.txt": """JARVIS AI GAME
Godot 4.7.2
3D Starter Project
Player movement script included.
"""
}

for name, content in files.items():
    (P / name).write_text(content)
    print("CREATED:", name)

scene = (P / "main.tscn").read_text()
scene = scene.replace(
    '[ext_resource type="Script" path="res://main.gd" id="1"]',
    '[ext_resource type="Script" path="res://main.gd" id="1"]\n[ext_resource type="Script" path="res://player.gd" id="2"]'
)
scene += """
[node name="Player" type="CharacterBody3D" parent="."]
position = Vector3(0, 2, 0)
script = ExtResource("2")

[node name="CollisionShape3D" type="CollisionShape3D" parent="Player"]
shape = CapsuleShape3D.new()

[node name="MeshInstance3D" type="MeshInstance3D" parent="Player"]
mesh = CapsuleMesh.new()
"""
(P / "main.tscn").write_text(scene)

print("JARVIS GAME UPGRADE COMPLETE")

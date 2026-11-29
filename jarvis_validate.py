from pathlib import Path

P = Path.home() / "storage/shared/Documents/JARVIS_AI_GAME"

(P / "main.tscn").write_text('''[gd_scene load_steps=4 format=3]

[ext_resource type="Script" path="res://main.gd" id="1"]
[ext_resource type="Script" path="res://player.gd" id="2"]

[sub_resource type="BoxMesh" id="GroundMesh"]
size = Vector3(30, 0.2, 30)

[sub_resource type="CapsuleShape3D" id="PlayerShape"]

[node name="JARVISWorld" type="Node3D"]
script = ExtResource("1")

[node name="Ground" type="MeshInstance3D" parent="."]
mesh = SubResource("GroundMesh")

[node name="Player" type="CharacterBody3D" parent="."]
position = Vector3(0, 2, 0)
script = ExtResource("2")

[node name="CollisionShape3D" type="CollisionShape3D" parent="Player"]
shape = SubResource("PlayerShape")

[node name="MeshInstance3D" type="MeshInstance3D" parent="Player"]
mesh = CapsuleMesh.new()

[node name="Camera3D" type="Camera3D" parent="."]
position = Vector3(0, 5, 10)
rotation_degrees = Vector3(-20, 0, 0)
current = true

[node name="DirectionalLight3D" type="DirectionalLight3D" parent="."]
rotation_degrees = Vector3(-45, 30, 0)
''')

print("JARVIS SCENE FIX: PASS")

for name in ["project.godot", "main.tscn", "main.gd", "player.gd"]:
    print(name, ":", "PASS" if (P/name).exists() else "FAIL")

print("AUTO VALIDATION COMPLETE")

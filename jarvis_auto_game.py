import os
from pathlib import Path

BASE = Path.home() / "storage/shared/Documents/JARVIS_AI_GAME"

def create(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print("CREATED:", path.name)

def build():
    BASE.mkdir(parents=True, exist_ok=True)

    create(BASE / "project.godot", """config_version=5

[application]
config/name="JARVIS AI GAME"
run/main_scene="res://main.tscn"

[rendering]
renderer/rendering_method="mobile"
renderer/rendering_method.mobile="mobile"
""")

    create(BASE / "main.tscn", """[gd_scene load_steps=2 format=3]

[ext_resource type="Script" path="res://main.gd" id="1"]

[node name="JARVISWorld" type="Node3D"]
script = ExtResource("1")

[node name="DirectionalLight3D" type="DirectionalLight3D" parent="."]
rotation_degrees = Vector3(-45, 30, 0)

[node name="Camera3D" type="Camera3D" parent="."]
position = Vector3(0, 5, 10)
rotation_degrees = Vector3(-20, 0, 0)
current = true
""")

    create(BASE / "main.gd", """extends Node3D

func _ready():
    print("JARVIS AI GAME STARTED")

    var ground = MeshInstance3D.new()
    var mesh = BoxMesh.new()
    mesh.size = Vector3(30, 0.2, 30)
    ground.mesh = mesh
    add_child(ground)

    var player = MeshInstance3D.new()
    var body = CapsuleMesh.new()
    body.height = 2
    player.mesh = body
    player.position.y = 1
    add_child(player)

    var material = StandardMaterial3D.new()
    material.albedo_color = Color.CYAN
    player.material_override = material

    var label = Label3D.new()
    label.text = "JARVIS AI WORLD"
    label.position = Vector3(0, 3, 0)
    add_child(label)
""")

    print("\\nJARVIS AUTO BUILDER: SUCCESS")
    print("PROJECT:", BASE)
    print("NEXT: Open this folder in Godot Android Editor")

if __name__ == "__main__":
    build()

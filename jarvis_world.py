from pathlib import Path

P = Path.home() / "storage/shared/Documents/JARVIS_AI_GAME"

script = r'''
extends Node3D

func _ready():
    print("JARVIS OPEN WORLD LOADED")
    create_world()

func create_world():
    var ground = MeshInstance3D.new()
    var box = BoxMesh.new()
    box.size = Vector3(100, 0.5, 100)
    ground.mesh = box
    ground.position.y = -0.3
    var grass = StandardMaterial3D.new()
    grass.albedo_color = Color(0.15, 0.5, 0.2)
    ground.material_override = grass
    add_child(ground)

    for i in range(12):
        var house = MeshInstance3D.new()
        var mesh = BoxMesh.new()
        mesh.size = Vector3(5, 4, 5)
        house.mesh = mesh
        house.position = Vector3((i % 4) * 15 - 25, 2, int(i / 4) * 15 - 20)
        var mat = StandardMaterial3D.new()
        mat.albedo_color = Color(0.65, 0.55, 0.4)
        house.material_override = mat
        add_child(house)

    for i in range(30):
        var tree = MeshInstance3D.new()
        var mesh = CylinderMesh.new()
        mesh.height = 4
        mesh.top_radius = 0.1
        mesh.bottom_radius = 0.4
        tree.mesh = mesh
        tree.position = Vector3(randf_range(-45,45), 2, randf_range(-45,45))
        var mat = StandardMaterial3D.new()
        mat.albedo_color = Color(0.1, 0.3, 0.1)
        tree.material_override = mat
        add_child(tree)

    print("12 BUILDINGS CREATED")
    print("30 TREES CREATED")
'''

(P / "main.gd").write_text(script)
print("JARVIS WORLD BUILDER: SUCCESS")

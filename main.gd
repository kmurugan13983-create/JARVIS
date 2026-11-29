extends Node3D

func _ready():
    print("JARVIS AUTO BUILDER STARTED")
    create_ground()
    create_sun()
    create_camera()
    print("JARVIS WORLD CREATED SUCCESSFULLY")

func create_ground():
    var ground = MeshInstance3D.new()
    ground.name = "JARVIS_GROUND"

    var plane = PlaneMesh.new()
    plane.size = Vector2(200, 200)
    ground.mesh = plane

    var material = StandardMaterial3D.new()
    material.albedo_color = Color(0.12, 0.55, 0.16)
    ground.material_override = material

    add_child(ground)

func create_sun():
    var sun = DirectionalLight3D.new()
    sun.name = "JARVIS_SUN"
    sun.rotation_degrees = Vector3(-45, 30, 0)
    sun.light_energy = 1.5
    add_child(sun)

func create_camera():
    var camera = Camera3D.new()
    camera.name = "JARVIS_CAMERA"
    camera.position = Vector3(0, 12, 20)
    camera.rotation_degrees = Vector3(-25, 0, 0)
    camera.current = true
    add_child(camera)

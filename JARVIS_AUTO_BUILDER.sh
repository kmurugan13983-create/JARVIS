#!/data/data/com.termux/files/usr/bin/bash

set -eu

PROJECT="$HOME/JARVIS"
cd "$PROJECT"

echo "================================"
echo "     JARVIS AUTO BUILDER"
echo "================================"

# Backup existing files
mkdir -p backup
for f in project.godot main.tscn main.gd; do
    if [ -f "$f" ]; then
        cp "$f" "backup/${f}.backup"
    fi
done

echo "[1/5] Creating project.godot"

cat > project.godot <<'GODOT'
config_version=5

[application]
config/name="JARVIS AI GAME"
run/main_scene="res://main.tscn"

[rendering]
renderer/rendering_method="gl_compatibility"
renderer/rendering_method.mobile="gl_compatibility"
GODOT

echo "[2/5] Creating main.gd"

cat > main.gd <<'GDSCRIPT'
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
GDSCRIPT

echo "[3/5] Creating main.tscn"

cat > main.tscn <<'SCENE'
[gd_scene load_steps=2 format=3]

[ext_resource type="Script" path="res://main.gd" id="1"]

[node name="JARVIS_WORLD" type="Node3D"]
script = ExtResource("1")
SCENE

echo "[4/5] Checking files"

test -s project.godot
test -s main.gd
test -s main.tscn

grep -q 'run/main_scene="res://main.tscn"' project.godot
grep -q 'extends Node3D' main.gd
grep -q 'create_ground()' main.gd
grep -q 'res://main.gd' main.tscn

echo "FILE CHECK: PASS"
echo "PROJECT CHECK: PASS"
echo "SCENE LINK CHECK: PASS"

echo "[5/5] Checking Godot command-line availability"

if command -v godot >/dev/null 2>&1; then
    godot --headless --path "$PROJECT" --editor --quit
    echo "GODOT ENGINE CHECK: PASS"
elif command -v godot4 >/dev/null 2>&1; then
    godot4 --headless --path "$PROJECT" --editor --quit
    echo "GODOT ENGINE CHECK: PASS"
else
    echo "GODOT CLI: NOT AVAILABLE IN TERMUX"
    echo "Project files passed structural checks."
    echo "Open this project in Godot Android Editor to run it."
fi

echo "================================"
echo " JARVIS AUTO BUILDER COMPLETE"
echo "================================"

extends SceneTree
# Berechnet mit Godots Lightmapper das indirekte Licht im Demo-Zimmer für ein Gitter aus Sonden.
# Aufruf: godot --path tools/licht/godot -s backen.gd -- <zimmer-Ordner> <ausgabe.bin> [Schrittweite in m]
# Braucht die Erweiterung LightmapGI.bake_now (tools/licht/godot/lightmap_gi.patch), Godot 4.8.
const W := 4.0
const D := 3.5
const H := 2.5
const FENSTER := Rect2(0.3, 1.05, 1.2, 1.0)   # x, y, Breite, Höhe wie die Wandblende im Spiel
var mat := StandardMaterial3D.new()
var root3d := Node3D.new()

func _initialize() -> void:
	get_root().add_child(root3d)
	run.call_deferred()

func koerper(pos: PackedVector3Array, nor: PackedVector3Array, col: PackedColorArray, texel: float, werfer := true) -> void:
	var a := []; a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = pos; a[Mesh.ARRAY_NORMAL] = nor; a[Mesh.ARRAY_COLOR] = col
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	m.surface_set_material(0, mat)
	var err := m.lightmap_unwrap(Transform3D.IDENTITY, texel)
	print("  entfaltet ", pos.size() / 3, " Dreiecke, Karte ", m.lightmap_size_hint, " (", err, ")")
	m.surface_set_material(0, mat)
	var n := MeshInstance3D.new()
	n.mesh = m; n.gi_mode = GeometryInstance3D.GI_MODE_STATIC
	root3d.add_child(n); n.owner = root3d

func wand_mit_fenster(z: float, col: Color) -> void:
	var p := PackedVector3Array(); var n := PackedVector3Array(); var c := PackedColorArray()
	var f := FENSTER
	for r: Rect2 in [Rect2(-2.1, 0, 2.1 + f.position.x, H), Rect2(f.end.x, 0, 2.1 - f.end.x, H), Rect2(f.position.x, 0, f.size.x, f.position.y), Rect2(f.position.x, f.end.y, f.size.x, H - f.end.y)]:
		var A := Vector3(r.position.x, r.position.y, z); var B := A + Vector3(r.size.x, 0, 0); var E := B + Vector3(0, r.size.y, 0); var F := A + Vector3(0, r.size.y, 0)
		for v: Vector3 in [A, E, B, A, F, E]:   # Godot: Vorderseite im Uhrzeigersinn
			p.push_back(v); n.push_back(Vector3(0, 0, 1)); c.push_back(col)
	koerper(p, n, c, 0.03)

func run() -> void:
	var arg := OS.get_cmdline_user_args()
	var ord := arg[0]
	var schritt := float(arg[2]) if arg.size() > 2 else 0.05
	mat.vertex_color_use_as_albedo = true; mat.vertex_color_is_srgb = false; mat.roughness = 1.0; mat.metallic = 0.0
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	var liste: Array = JSON.parse_string(FileAccess.get_file_as_string(ord + "/zimmer.json"))
	for i in liste.size():
		var e: Dictionary = liste[i]
		var f := FileAccess.get_file_as_bytes(ord + "/m%d.bin" % i).to_float32_array()
		var k := int(e.n)
		var p := PackedVector3Array(); var n := PackedVector3Array(); var c := PackedColorArray()
		p.resize(k); n.resize(k); c.resize(k)
		for t in range(0, k, 3):
			for j in 3:
				var q: int = (t + j) * 3; var z: int = t + [0, 2, 1][j]   # Umlaufsinn tauschen (Three.js gegen, Godot im Uhrzeigersinn)
				p[z] = Vector3(f[q], f[q + 1], f[q + 2])
				n[z] = Vector3(f[k * 3 + q], f[k * 3 + q + 1], f[k * 3 + q + 2])
				c[z] = Color(f[k * 6 + q], f[k * 6 + q + 1], f[k * 6 + q + 2])
		if absf(e.max[2] + D / 2) < 0.001 and absf(e.max[1] - H) < 0.001:
			wand_mit_fenster(-D / 2, c[0])
		else:
			koerper(p, n, c, 0.03)
	var sun := DirectionalLight3D.new()
	sun.light_color = Color("ffd4a8"); sun.light_energy = 4.6 / PI; sun.shadow_enabled = true; sun.light_bake_mode = Light3D.BAKE_STATIC
	root3d.add_child(sun); sun.owner = root3d
	sun.look_at_from_position(Vector3(1.28, 2.48, -3.76), Vector3.ZERO)
	var lampe := OmniLight3D.new()
	lampe.light_color = Color("ffe3c4"); lampe.light_energy = 2.2 / PI; lampe.omni_range = 12.0; lampe.omni_attenuation = 2.0; lampe.light_size = 0.15; lampe.light_bake_mode = Light3D.BAKE_STATIC
	lampe.position = Vector3(0, H - 0.35, 0)
	root3d.add_child(lampe); lampe.owner = root3d
	var gi := LightmapGI.new()
	gi.quality = int(arg[3]) if arg.size() > 3 else LightmapGI.BAKE_QUALITY_MEDIUM; gi.bounces = 5; gi.max_texture_size = 4096; gi.use_denoiser = false; gi.directional = false
	gi.generate_probes_subdiv = LightmapGI.GENERATE_PROBES_DISABLED
	gi.environment_mode = LightmapGI.ENVIRONMENT_MODE_CUSTOM_COLOR
	gi.environment_custom_color = Color(1.0, 0.95, 0.9); gi.environment_custom_energy = 3.5
	root3d.add_child(gi); gi.owner = root3d
	await process_frame
	await process_frame
	var pts := PackedVector3Array()
	var g := Vector3i(roundi(W / schritt), roundi(H / schritt), roundi(D / schritt))
	for z in g.z: for y in g.y: for x in g.x:
		pts.push_back(Vector3(-W / 2 + (x + 0.5) * schritt, (y + 0.5) * schritt, -D / 2 + (z + 0.5) * schritt))
	print("Gitter ", g, " = ", pts.size(), " Sonden")
	var t0 := Time.get_ticks_msec()
	print("bake_now: ", gi.bake_now(root3d, arg[1], pts), " in ", (Time.get_ticks_msec() - t0) / 1000.0, " s")
	quit()

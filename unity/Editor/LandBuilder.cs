using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Animations;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.HighDefinition;
using static HundredfoldSpire.EditorTools.Milestone1Builder;

namespace HundredfoldSpire.EditorTools
{
    /// <summary>
    /// Top menu: Hundredfold Spire > Build Marrow's End Land.
    /// The village with its farms, river, quarry and the Pale Choir: 2 x 2 km. It has its own scene, so the old Floor 1 stays as it was.
    /// </summary>
    public static partial class FloorOneBuilder
    {
        const string Land = Root + "/Land", LandMats = Land + "/Materials", LandScene = SceneDir + "/Floor1_Land.unity";

        [System.Serializable] class Spot { public string n = ""; public float x = 0, y = 0, z = 0, yaw = 0, s = 1, sx = 1; public int flip = 0; public Vector3 At => new Vector3(x, y, z); }
        [System.Serializable] class Shape { public string n = ""; public int lods = 0; public int[] tris = null; public float[] top = null, size = null, mid = null; }
        [System.Serializable] class AllSpots { public Spot[] buildings = null, things = null, rooms = null, doors = null, fires = null, daylight = null; public Shape[] models = null; }
        [System.Serializable] class Skin { public string name = "", a = "", n = "", m = ""; public int cut = 0; public float[] col = null, emit = null; public float rough = 0, metal = 0; }
        [System.Serializable] class Skins { public Skin[] materials = null; }
        [System.Serializable] class Size { public float size = 0, hmin = 0, hmax = 0, water = 0; public int res = 0; }

        [MenuItem("Hundredfold Spire/Build Marrow's End Land", false, 1)]
        public static void BuildLand()
        {
            if (Application.isPlaying) { EditorUtility.DisplayDialog("Marrow's End Land", "Stop Play mode first, then try again.", "OK"); return; }
            if (!File.Exists(Land + "/Models/Land_Kit.fbx")) { EditorUtility.DisplayDialog("Marrow's End Land", "The Land folder is missing.", "OK"); return; }
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            try
            {
                LandStep("Reading the new files", .02f); AssetDatabase.Refresh(); EnsureFolder(Land, "Materials"); HDSetup.Project();
                LandStep("Surfaces", .15f); var m = LandMaterials();
                LandStep("Models", .35f); foreach (var f in new[] { "Land_Kit", "Land_Plants", "Far_Land" }) Wear(Land + "/Models/" + f + ".fbx", m);
                LandStep("Building the land", .7f); LandAll(m);
            }
            finally { EditorUtility.ClearProgressBar(); }
            Debug.Log("Marrow's End Land is ready. Press Play. WASD to walk, Shift to run, E to talk, T for the next part of the day.");
        }

        [MenuItem("Hundredfold Spire/Photograph the Land (while playing)", false, 6)]
        static void PhotographLand()
        {
            if (!Application.isPlaying) { EditorUtility.DisplayDialog("Photographs", "Press Play first.", "OK"); return; }
            new GameObject("Land Photos").AddComponent<LandPhotos>();
        }

        static void LandStep(string what, float how) { EditorUtility.DisplayProgressBar("Building Marrow's End Land", what, how); }
        static T Read<T>(string file) { return JsonUtility.FromJson<T>(File.ReadAllText(Land + "/Data/" + file)); }

        // ================================================================ surfaces

        static Dictionary<string, Material> LandMaterials()
        {
            var made = new Dictionary<string, Material>();
            var lit = Shader.Find("HDRP/Lit"); var leafy = Shader.Find("Hundredfold/Land Plants");
            if (leafy == null || ShaderUtil.ShaderHasError(leafy)) { Debug.LogError("The land plant shader has a mistake, so the plants will stand still."); leafy = lit; }
            Texture2D T(string f) => string.IsNullOrEmpty(f) ? null : AssetDatabase.LoadAssetAtPath<Texture2D>(Land + "/Textures/" + f);
            foreach (var s in Read<Skins>("materials.json").materials)
            {
                string path = LandMats + "/" + s.name + ".mat";
                var x = AssetDatabase.LoadAssetAtPath<Material>(path);
                if (x == null) { x = new Material(lit); AssetDatabase.CreateAsset(x, path); }
                x.shader = lit; x.shaderKeywords = null; x.renderQueue = -1;
                HDSetup.Dress(x, T(s.a), T(s.n), T(s.m), 1.1f, string.IsNullOrEmpty(s.m) ? 1f - s.rough : .72f);
                x.SetColor("_BaseColor", new Color(s.col[0], s.col[1], s.col[2]).gamma);
                if (string.IsNullOrEmpty(s.m)) x.SetFloat("_Metallic", s.name == "Iron" ? .7f : 0f);
                if (s.cut == 1)
                {
                    float at = s.name == "Far_Trees" ? .42f : .38f;
                    x.SetFloat("_AlphaCutoffEnable", 1f); x.SetFloat("_AlphaCutoff", at); x.SetFloat("_Cutoff", at); x.SetFloat("_DoubleSidedEnable", 1f); x.SetFloat("_OpaqueCullMode", 0f);
                    x.SetFloat("_DoubleSidedNormalMode", 2f); x.SetFloat("_Smoothness", .12f); x.SetFloat("_SmoothnessRemapMax", .12f);
                    x.SetFloat("_MaterialID", 5f); x.SetFloat("_TransmissionEnable", 1f); x.SetFloat("_TransmissionMask", .6f); x.SetFloat("_Thickness", .35f); x.SetFloat("_ReceivesSSR", 0f); x.SetFloat("_EnableGeometricSpecularAA", 0f);
                    HDMaterial.SetDiffusionProfile(x, HDSetup.Profiles()[1]);
                    HDMaterial.ValidateMaterial(x);
                    var words = x.shaderKeywords; int queue = x.renderQueue;
                    x.shader = leafy; x.shaderKeywords = words; x.renderQueue = queue; x.SetShaderPassEnabled("MotionVectors", true);
                }
                else
                {
                    if (s.name == "Glass") { x.SetTexture("_EmissiveColorMap", Tex(World + "/Textures/Window_Light.png")); x.SetColor("_EmissiveColor", new Color(.02f, .015f, .01f)); x.SetFloat("_Smoothness", .82f); }
                    if (s.name == "Glass_In") { x.SetTexture("_EmissiveColorMap", x.GetTexture("_BaseColorMap")); x.SetColor("_EmissiveColor", new Color(.8f, .9f, 1f) * 26f); x.SetFloat("_Smoothness", .6f); }
                    if (s.name == "Glow") { x.SetColor("_BaseColor", new Color(1f, .8f, .55f)); x.SetColor("_EmissiveColor", new Color(.3f, .2f, .1f)); }
                    if (s.name == "Choir_Light") x.SetColor("_EmissiveColor", new Color(1f, .42f, .24f).linear * 1.6f);
                    if (s.name == "Far_Land") { x.SetFloat("_Smoothness", .05f); x.SetFloat("_ReceivesSSR", 0f); }
                    HDMaterial.ValidateMaterial(x);
                }
                x.enableInstancing = true; EditorUtility.SetDirty(x); made[s.name] = x;
            }
            AssetDatabase.SaveAssets();
            return made;
        }

        static void Wear(string path, Dictionary<string, Material> m)
        {
            var i = (ModelImporter)AssetImporter.GetAtPath(path);
            var worn = i.GetExternalObjectMap(); if (worn.Count >= m.Count && worn.All(p => p.Value != null)) return; // already dressed
            foreach (var pair in m) i.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material), pair.Key), pair.Value);
            i.SaveAndReimport();
        }

        // ================================================================ the scene

        static void LandAll(Dictionary<string, Material> m)
        {
            var spots = Read<AllSpots>("things.json"); var map = Read<Size>("land.json");
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var ground = LandGround(map);
            float Up(float x, float z) => ground.SampleHeight(new Vector3(x, 0f, z)) + ground.transform.position.y;
            var parts = new Dictionary<string, MeshFilter>();
            foreach (var f in new[] { "Land_Kit", "Land_Plants", "Far_Land" })
                foreach (var p in AssetDatabase.LoadAssetAtPath<GameObject>(Land + "/Models/" + f + ".fbx").GetComponentsInChildren<MeshFilter>(true)) parts[p.name] = p;
            var shapes = spots.models.ToDictionary(x => x.n);
            var skyDoor = AssetDatabase.LoadAssetAtPath<Material>(MatDir + "/Sky_Door.mat"); var puff = AssetDatabase.LoadAssetAtPath<Material>(MatDir + "/Smoke.mat");

            Material[] Worn(MeshFilter p, string n) => p.GetComponent<MeshRenderer>().sharedMaterials.Select(x => x == null ? m["Board"] : n == "White_Stairs" && x == m["Glow"] && skyDoor != null ? skyDoor : x).ToArray();
            void Draw(GameObject go, MeshFilter p, string n, bool dark)
            {
                go.AddComponent<MeshFilter>().sharedMesh = p.sharedMesh;
                var r = go.AddComponent<MeshRenderer>(); r.sharedMaterials = Worn(p, n);
                r.shadowCastingMode = dark ? ShadowCastingMode.On : ShadowCastingMode.Off; r.motionVectorGenerationMode = MotionVectorGenerationMode.Camera; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off;
            }
            GameObject Put(Transform parent, Spot t, float near, float mid, float far, bool solid)
            {
                Shape s; MeshFilter first;
                if (!shapes.TryGetValue(t.n, out s) || !parts.TryGetValue(t.n + "__0", out first)) { Debug.LogWarning("No model called " + t.n); return null; }
                var go = new GameObject(t.n); go.transform.SetParent(parent, false);
                go.transform.SetPositionAndRotation(t.At, Quaternion.Euler(0f, t.yaw, 0f)); go.transform.localScale = new Vector3(t.s * (t.sx > 0f ? t.sx : 1f), t.s, t.flip == 1 ? -t.s : t.s);
                var steps = new List<LOD>(); float big = Mathf.Max(s.size[0], s.size[1], s.size[2]) * t.s;
                for (int i = 0; i < s.lods; i++)
                {
                    GameObject holder = go;
                    if (i > 0) { holder = new GameObject("far " + i); holder.transform.SetParent(go.transform, false); }
                    Draw(holder, parts[t.n + "__" + i], t.n, i < 2);
                    float until = i == s.lods - 1 ? far : i == 0 ? near : mid;
                    steps.Add(new LOD(Mathf.Clamp(big / (until * .93f) * QualitySettings.lodBias, .0005f, .97f - i * .05f), new[] { (Renderer)holder.GetComponent<MeshRenderer>() }));
                }
                for (int i = 1; i < steps.Count; i++) { var a = steps[i]; a.screenRelativeTransitionHeight = Mathf.Min(a.screenRelativeTransitionHeight, steps[i - 1].screenRelativeTransitionHeight * .8f); steps[i] = a; }
                var group = go.AddComponent<LODGroup>(); group.SetLODs(steps.ToArray()); group.RecalculateBounds(); group.fadeMode = LODFadeMode.None;
                if (solid) go.AddComponent<MeshCollider>().sharedMesh = first.sharedMesh;
                return go;
            }

            // ---- houses, and the smoke of the ones in the village
            LandStep("Houses", .74f);
            var houses = new GameObject("Houses").transform; uint seed = 1;
            foreach (var t in spots.buildings)
            {
                bool choir = t.n == "Pale_Choir";
                var go = Put(houses, t, choir ? 260f : 42f, choir ? 700f : 150f, choir ? 6000f : 1500f, true);
                if (go == null || puff == null) continue;
                if (new Vector2(t.x, t.z).magnitude < 130f && !t.n.StartsWith("Ruin") && t.n != "Chapel" && t.n != "Garden_Shed" && !t.n.StartsWith("Village_") && t.n != "Granary" && t.n != "Net_Loft" && seed++ % 4 == 1)
                { var top = shapes[t.n].top; Smoke(go.transform, new Vector3(top[0], top[1], top[2]), puff, seed); }
            }
            // ---- everything else that stands around
            LandStep("Streets", .80f);
            string[] soft = { "Fish_Rack", "Sacks", "Basket_A", "Basket_B", "Hay_Heap", "Boardwalk" };
            var streets = new GameObject("Streets").transform; var lampHolder = new GameObject("Lamps").transform; var lamps = new List<Light>();
            foreach (var t in spots.things)
            {
                float big = Mathf.Max(shapes[t.n].size[0], shapes[t.n].size[1], shapes[t.n].size[2]);
                var go = Put(streets, t, 14f + big * 2f, 60f + big * 6f, big < 1.6f ? 90f : 160f + big * 30f, !soft.Contains(t.n) || t.n == "Boardwalk");
                if (go != null && t.n == "Lantern_Post") lamps.Add(Lamp(lampHolder, go.transform.TransformPoint(new Vector3(0f, 2.05f, .55f))));
            }
            var doors = new GameObject("Doors").transform;
            foreach (var t in spots.doors) Put(doors, t, 30f, 60f, 90f, true);

            // ---- inside the houses: asleep until Ren is close
            LandStep("Rooms", .86f);
            var inside = new GameObject("Rooms").transform; var rooms = new Dictionary<Vector2Int, Transform>(); var fires = new Dictionary<Vector2Int, List<Vector3>>();
            string[] heavy = { "Table", "Bed_Set", "Shelf_Big", "Pew", "Chest", "Barrel", "Crate" };
            foreach (var t in spots.rooms)
            {
                var c = new Vector2Int(Mathf.FloorToInt(t.x / 12f), Mathf.FloorToInt(t.z / 12f)); Transform room;
                if (!rooms.TryGetValue(c, out room)) { room = new GameObject("Room " + c.x + " " + c.y).transform; room.SetParent(inside, false); room.position = new Vector3(c.x * 12f + 6f, t.y, c.y * 12f + 6f); rooms[c] = room; fires[c] = new List<Vector3>(); }
                MeshFilter p; if (!parts.TryGetValue(t.n + "__0", out p)) continue;
                var go = new GameObject(t.n); go.transform.SetParent(room, true); go.transform.SetPositionAndRotation(t.At, Quaternion.Euler(0f, t.yaw, 0f)); go.transform.localScale = Vector3.one * t.s;
                Draw(go, p, t.n, true);
                if (heavy.Any(w => t.n.StartsWith(w))) go.AddComponent<BoxCollider>();
                if (t.n.StartsWith("Candle") && fires[c].All(f => (f - t.At).magnitude > 4f) && fires[c].Count < 2)
                {
                    fires[c].Add(t.At);
                    var l = new GameObject("Candle light").AddComponent<Light>(); l.transform.SetParent(room, true); l.transform.position = t.At + Vector3.up * .45f;
                    l.type = LightType.Point; l.lightUnit = LightUnit.Candela; var d = l.gameObject.AddComponent<HDAdditionalLightData>(); d.affectsVolumetric = false; d.fadeDistance = 30f;
                    l.color = new Color(1f, .56f, .24f); l.range = 8f; l.shadows = LightShadows.None; l.intensity = 16f;
                }
            }
            // daylight that comes in through the windows: strong by day, gone at night
            var windowsLight = new List<Light>();
            foreach (var t in spots.daylight)
            {
                Transform room; if (!rooms.TryGetValue(new Vector2Int(Mathf.FloorToInt(t.x / 12f), Mathf.FloorToInt(t.z / 12f)), out room)) continue;
                var l = new GameObject("Daylight").AddComponent<Light>(); l.transform.SetParent(room, true); l.transform.position = t.At;
                l.type = LightType.Point; l.lightUnit = LightUnit.Candela; var d = l.gameObject.AddComponent<HDAdditionalLightData>(); d.affectsVolumetric = false; d.affectSpecular = false; d.fadeDistance = 30f; l.shapeRadius = .6f;
                l.color = new Color(.86f, .93f, 1f); l.range = 6.5f; l.shadows = LightShadows.None; l.intensity = 9f; windowsLight.Add(l);
            }
            foreach (var r in rooms.Values) r.gameObject.SetActive(false);

            // ---- crops, hedges, trees, walls
            LandStep("Fields and trees", .9f);
            var nature = new GameObject("Fields and trees"); var scatter = nature.AddComponent<LandScatter>();
            scatter.enabled = false;
            scatter.places = AssetDatabase.LoadAssetAtPath<TextAsset>(Land + "/Data/Scatter.bytes");
            LandScatter.Kind K(string n, float square, float dark, Vector3 solid, params float[] until)
            {
                var k = new LandScatter.Kind { name = n, square = square, shadowsUntil = dark, solid = solid, lods = new LandScatter.Lod[until.Length] };
                for (int i = 0; i < until.Length; i++)
                {
                    MeshFilter p; if (!parts.TryGetValue(n + "__" + i, out p)) { Debug.LogError("Missing plant " + n + " " + i); p = parts[n + "__0"]; }
                    k.lods[i] = new LandScatter.Lod { mesh = p.sharedMesh, materials = Worn(p, n), until = until[i] };
                }
                return k;
            }
            Vector3 none = Vector3.zero;
            scatter.kinds = new[]
            {
                K("Field_Wall", 32f, 70f, new Vector3(3.05f, 1.35f, .62f), 12f, 55f, 420f), K("Fence", 40f, 45f, new Vector3(3f, 1.25f, .16f), 40f, 190f), K("Fence_Post", 40f, 45f, new Vector3(.16f, 1.25f, .16f), 40f, 190f), K("Field_Wall_End", 40f, 60f, new Vector3(.8f, 1.35f, .8f), 30f, 420f),
                K("Tree_Marsh", 40f, 75f, new Vector3(.5f, 3f, .5f), 18f, 60f, 1700f), K("Oak", 48f, 75f, new Vector3(.8f, 3f, .8f), 16f, 70f, 1700f),
                K("Birch", 48f, 75f, new Vector3(.45f, 3f, .45f), 45f, 1700f), K("Pine_Tall", 48f, 75f, new Vector3(.9f, 4f, .9f), 18f, 75f, 1700f),
                K("Hedge_A", 32f, 45f, none, 170f), K("Hedge_C", 32f, 45f, none, 170f), K("Bush_A", 48f, 40f, none, 160f), K("Bush_B", 48f, 30f, none, 90f), K("Bush_C", 48f, 40f, none, 160f),
                K("Crop_Wheat", 32f, 0f, none, 30f, 300f), K("Crop_Barley", 32f, 0f, none, 30f, 300f), K("Crop_Oats", 32f, 0f, none, 30f, 300f), K("Crop_Hay", 32f, 0f, none, 30f, 260f),
                K("Crop_Turnip", 32f, 0f, none, 95f), K("Fern", 32f, 0f, none, 45f), K("Reeds", 40f, 0f, none, 110f),
                K("Rock_Grey", 64f, 50f, new Vector3(1.2f, .8f, 1.2f), 260f), K("Rock_Square", 64f, 50f, new Vector3(1.2f, .8f, 1.2f), 260f), K("Rock_Moss", 64f, 40f, none, 120f),
                K("Boulder", 48f, 45f, new Vector3(1.5f, 1.1f, 2f), 16f, 150f), K("Moss_Rocks_A", 48f, 25f, none, 14f, 80f), K("Moss_Rocks_B", 48f, 25f, none, 14f, 80f),
            };
            foreach (var k in scatter.kinds) if (k.name == "Fence" || k.name == "Field_Wall") k.span = 1.5f; // both ends stand on the ground
            foreach (var k in scatter.kinds) k.lies = k.name.StartsWith("Crop") || k.name == "Fern" || k.name.StartsWith("Hedge");
            scatter.enabled = true;
            var lawn = new GameObject("Grass").AddComponent<LandGrass>(); lawn.enabled = false; var tuft = parts["Crop_Grass__0"];
            lawn.map = AssetDatabase.LoadAssetAtPath<TextAsset>(Land + "/Data/Grass.bytes"); lawn.mesh = tuft.sharedMesh; lawn.material = Worn(tuft, "Crop_Grass")[0]; lawn.enabled = true;

            // ---- the land beyond, only for the horizon
            var far = new GameObject("Far land"); Draw(far, parts["Far_Land"], "Far_Land", false); far.GetComponent<MeshRenderer>().sharedMaterials = new[] { m["Far_Land"] };

            // ---- water
            var waterGo = new GameObject("Water") { layer = WaterLayer }; waterGo.transform.position = new Vector3(0f, map.water, 0f); waterGo.transform.localScale = new Vector3(2600f, 1f, 2600f);
            var water = waterGo.AddComponent<WaterSurface>();
            water.surfaceType = WaterSurfaceType.River; water.geometryType = WaterGeometryType.Quad; water.repetitionSize = 60f; water.largeWindSpeed = 2.5f; water.largeChaos = 1f; water.timeMultiplier = .7f;
            water.ripples = true; water.ripplesWindSpeed = 4.5f; water.ripplesChaos = .9f; water.tessellation = false; water.startSmoothness = .95f; water.endSmoothness = .86f;
            water.refractionColor = new Color(.20f, .17f, .11f); water.maxRefractionDistance = .45f; water.absorptionDistance = .9f; water.scatteringColor = new Color(.040f, .042f, .030f);
            water.ambientScattering = .35f; water.heightScattering = 0f; water.displacementScattering = 0f; water.directLightTipScattering = .1f; water.directLightBodyScattering = .25f;
            water.caustics = false; water.foam = false; water.underWater = false;
            if (puff != null) Mist(puff, new Vector3(0f, map.water + .5f, 47f), new Vector3(150f, .4f, 18f), 60);

            // ---- sky, light and the day
            var sunGo = new GameObject("Sun and moon"); var sun = sunGo.AddComponent<Light>();
            sun.type = LightType.Directional; sun.lightUnit = LightUnit.Lux; sun.shadows = LightShadows.Soft;
            var sunData = sunGo.AddComponent<HDAdditionalLightData>(); sunData.angularDiameter = 1.2f; sunData.interactsWithSky = false; sunData.affectsVolumetric = true; sunData.volumetricShadowDimmer = 1f;
            sunData.SetShadowResolutionOverride(false); sunData.SetShadowResolutionLevel(2); sunData.useContactShadow.useOverride = true; sunData.useContactShadow.@override = true;
            RenderSettings.sun = sun; RenderSettings.skybox = null; RenderSettings.fog = false;
            var dayGo = new GameObject("The Day"); var day = dayGo.AddComponent<FloorDay>();
            day.hours = Hours(); foreach (var h in day.hours) h.mist *= 6f; // clear air: the cathedral must be seen from the village
            foreach (var h in day.hours) h.skyLight *= h.name == "Night" ? 1.15f : 1.9f; // the shaded side of a house is never black
            day.hours[0].lamps = 0f; // no light behind the windows by day
            day.hours[1].sunCompass = 128f; // the sun stays in front of the cathedral for the first half of the day
            day.sun = sun; day.lamps = lamps.ToArray(); day.windows = m["Glass"]; day.lampGlass = m["Glow"]; day.skyShader = Shader.Find("Hundredfold/Glass Sky");
            day.wind = Loop(dayGo.transform, "Marsh_Wind", Vector3.zero, 0f, .45f); day.river = Loop(dayGo.transform, "River_Lapping", new Vector3(6f, 0f, 44f), 1f, .8f); day.night = Loop(dayGo.transform, "Night_Marsh", Vector3.zero, 0f, 0f);
            var look = new GameObject("Cinematic look").AddComponent<Volume>(); look.isGlobal = true; look.sharedProfile = Look(Land + "/Land_Look.asset");
            Fog air; if (look.sharedProfile.TryGet(out air)) { air.maxFogDistance.Override(7000f); air.maximumHeight.Override(240f); air.depthExtent.Override(64f); }
            HDShadowSettings dark; if (look.sharedProfile.TryGet(out dark)) dark.maxShadowDistance.Override(95f);
            ColorAdjustments tone; if (look.sharedProfile.TryGet(out tone)) tone.contrast.Override(3f);
            ScreenSpaceAmbientOcclusion corners; if (look.sharedProfile.TryGet(out corners)) { corners.intensity.Override(.8f); corners.directLightingStrength.Override(0f); }
            EditorUtility.SetDirty(look.sharedProfile);
            day.look = look; day.startAt = .07f; day.JumpTo(day.startAt);

            // ---- hair: the sun made a white stripe on it, because it was shiny like metal thread
            foreach (var id in AssetDatabase.FindAssets("_Hair t:Material", new[] { Root + "/Characters" }))
            {
                var hair = AssetDatabase.LoadAssetAtPath<Material>(AssetDatabase.GUIDToAssetPath(id));
                hair.SetFloat("_MaterialID", 1f); hair.SetFloat("_Anisotropy", 0f); hair.SetFloat("_Smoothness", .16f); hair.SetFloat("_SmoothnessRemapMax", .16f); HDMaterial.ValidateMaterial(hair); EditorUtility.SetDirty(hair);
            }
            // ---- Ren, on the green, looking at the cathedral
            var moves = AssetDatabase.LoadAssetAtPath<AnimatorController>(Root + "/Characters/Ren/Ren_World.controller"); if (moves == null) moves = RenAnimator();
            var ren = Ren(moves, new Vector3(6f, Up(6f, .5f) + .08f, .5f), 258.5f);
            ren.GetComponent<RenMoves>().mapEdge = 1000f;
            var rig = BuildCamera(ren, ren.settings); rig.height = 1.45f;
            var cam = Camera.main; cam.farClipPlane = 7000f; cam.nearClipPlane = .08f; HDSetup.Camera(cam);
            var follow = Object.FindAnyObjectByType<Unity.Cinemachine.CinemachineThirdPersonFollow>(); if (follow != null) { follow.CameraDistance = 3.7f; follow.ShoulderOffset = new Vector3(.45f, .1f, 0f); follow.VerticalArmLength = .25f; }
            var virtualCam = Object.FindAnyObjectByType<Unity.Cinemachine.CinemachineCamera>(); if (virtualCam != null) { virtualCam.Lens.FieldOfView = 50f; virtualCam.Lens.FarClipPlane = 7000f; virtualCam.Lens.NearClipPlane = .08f; }
            var near = new GameObject("Near Ren").AddComponent<LandNear>(); near.ren = ren.transform; near.scatter = scatter; near.rooms = rooms.Values.Select(r => r.gameObject).ToArray(); near.day = day; near.daylight = windowsLight.ToArray(); near.glass = m["Glass_In"];

            // ---- the people and the game
            var text = Asset<TextTable>("TextTable", null); var lines = FloorOneText.Entries; int added = 0;
            for (int i = 0; i < lines.GetLength(0); i++) if (!text.Has(lines[i, 0])) { text.Add(lines[i, 0], lines[i, 1]); added++; }
            if (added > 0) EditorUtility.SetDirty(text);
            var people = new[]
            {
                Person("Joss", new Vector3(5.35f, .19f, 48.6f), 35f, true, Talk("Dialogue_F1_Joss_1", "joss", "f1.joss.1", "joss", "f1.joss.2"), Talk("Dialogue_F1_Joss_2", "joss", "f1.joss.3")),
                Person("Captain_Maren", new Vector3(3f, .21f, -9.62f), 0f, false, Talk("Dialogue_F1_Maren_1", "maren", "f1.maren.1", "ren", "f1.ren.1", "maren", "f1.maren.2"), Talk("Dialogue_F1_Maren_2", "maren", "f1.maren.3")),
                Person("Neve", new Vector3(14.1f, Up(14.1f, 6.6f), 6.6f), 265f, true, Talk("Dialogue_F1_Neve_1", "neve", "f1.neve.1")),
            };
            var game = new GameObject("Game"); var ui = game.AddComponent<GameUI>(); var flow = game.AddComponent<FloorOneFlow>();
            flow.textTable = text; flow.ren = ren; flow.cameraRig = rig; flow.ui = ui; flow.day = day; flow.people = people;

            EditorSceneManager.SaveScene(scene, LandScene); AddSceneToBuildSettingsAtEnd(LandScene); AssetDatabase.SaveAssets(); Selection.activeGameObject = ren.gameObject;
        }

        static Terrain LandGround(Size map)
        {
            LandStep("Shaping the ground", .71f);
            string path = Land + "/Data/Land_Terrain.asset"; AssetDatabase.DeleteAsset(path);
            var data = new TerrainData { heightmapResolution = map.res }; data.size = new Vector3(map.size, map.hmax - map.hmin, map.size); AssetDatabase.CreateAsset(data, path);
            byte[] raw = File.ReadAllBytes(Land + "/Data/Height.bytes"); var h = new float[map.res, map.res];
            for (int z = 0; z < map.res; z++) for (int x = 0; x < map.res; x++) { int k = (z * map.res + x) * 2; h[z, x] = (raw[k] | raw[k + 1] << 8) / 65535f; }
            data.SetHeights(0, 0, h);
            string[] names = { "Grass", "Path", "Cobble", "Mud", "Leaves", "Soil", "Chalk", "Straw" }; float[] tile = { 3.1f, 2.8f, 2.6f, 3f, 3.4f, 3.3f, 9f, 3f };
            var layers = new TerrainLayer[8];
            for (int i = 0; i < 8; i++)
            {
                string lp = Land + "/Data/Ground_" + names[i] + ".terrainlayer", tp = Land + "/Textures/Ground_" + names[i];
                var layer = AssetDatabase.LoadAssetAtPath<TerrainLayer>(lp); if (layer == null) { layer = new TerrainLayer(); AssetDatabase.CreateAsset(layer, lp); }
                layer.diffuseTexture = Tex(tp + "_Albedo.jpg"); layer.normalMapTexture = Tex(tp + "_Normal.jpg"); layer.maskMapTexture = Tex(tp + "_Mask.png"); layer.tileSize = Vector2.one * tile[i]; layer.normalScale = 1.3f;
                layer.maskMapRemapMax = new Vector4(0f, 1f, 1f, .45f); EditorUtility.SetDirty(layer); layers[i] = layer;
            }
            data.terrainLayers = layers;
            var px = new Color32[3][]; int n = 0;
            for (int i = 0; i < 3; i++) { var t = new Texture2D(2, 2, TextureFormat.RGBA32, false, true); t.LoadImage(File.ReadAllBytes(Land + "/Data/Ground_" + "ABC"[i] + ".png")); n = t.width; px[i] = t.GetPixels32(); Object.DestroyImmediate(t); }
            data.alphamapResolution = n; var a = new float[n, n, 8];
            for (int y = 0; y < n; y++) for (int x = 0; x < n; x++)
            {
                int k = y * n + x; Color32 p = px[0][k], q = px[1][k], r = px[2][k]; float s = Mathf.Max(1f, p.r + p.g + p.b + q.r + q.g + q.b + r.r + r.g);
                a[y, x, 0] = p.r / s; a[y, x, 1] = p.g / s; a[y, x, 2] = p.b / s; a[y, x, 3] = q.r / s; a[y, x, 4] = q.g / s; a[y, x, 5] = q.b / s; a[y, x, 6] = r.r / s; a[y, x, 7] = r.g / s;
            }
            data.SetAlphamaps(0, 0, a);
            var go = Terrain.CreateTerrainGameObject(data); go.name = "Ground"; go.transform.position = new Vector3(-map.size / 2f, map.hmin, -map.size / 2f);
            var ter = go.GetComponent<Terrain>(); var shader = Shader.Find("HDRP/TerrainLit"); string mp = LandMats + "/Land_Ground.mat";
            var mat = AssetDatabase.LoadAssetAtPath<Material>(mp); if (mat == null) { mat = new Material(shader); AssetDatabase.CreateAsset(mat, mp); }
            mat.shader = shader; mat.SetFloat("_EnableHeightBlend", 1f); mat.SetFloat("_HeightTransition", .25f); mat.SetFloat("_EnableInstancedPerPixelNormal", 1f); mat.SetFloat("_ReceivesSSR", 0f); HDMaterial.ValidateMaterial(mat);
            foreach (var w in new[] { "_TERRAIN_BLEND_HEIGHT", "_TERRAIN_8_LAYERS", "_NORMALMAP", "_MASKMAP", "_TERRAIN_INSTANCED_PERPIXEL_NORMAL" }) mat.EnableKeyword(w);
            mat.enableInstancing = true; EditorUtility.SetDirty(mat);
            ter.materialTemplate = mat; ter.drawInstanced = true; ter.heightmapPixelError = 5f; ter.basemapDistance = 420f; ter.shadowCastingMode = ShadowCastingMode.On; ter.Flush();
            return ter;
        }
    }
}

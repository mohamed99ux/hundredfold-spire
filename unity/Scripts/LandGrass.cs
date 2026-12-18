using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace HundredfoldSpire
{
    /// <summary>
    /// Grows grass around the camera wherever the ground is green. Squares of grass are made when Ren comes near and forgotten when he leaves,
    /// so the whole land is green without keeping millions of plants in memory.
    /// </summary>
    [ExecuteAlways]
    public class LandGrass : MonoBehaviour
    {
        public TextAsset map;              // one byte for every square metre: how much grass grows there
        public int mapSize = 2048;
        public Mesh mesh;
        public Material material;
        [Range(10f, 120f)] public float full = 24f, until = 62f;
        [Range(0.8f, 4f)] public float gap = 1.35f;
        const float Side = 12f;

        class Square { public Matrix4x4[] all; public Bounds box; public int seen; }
        readonly Dictionary<Vector2Int, Square> squares = new Dictionary<Vector2Int, Square>();
        readonly List<Vector2Int> old = new List<Vector2Int>();
        readonly List<Matrix4x4> work = new List<Matrix4x4>();
        readonly Plane[] planes = new Plane[6];
        byte[] green; Mesh light; int frame;

        void OnEnable() { green = null; squares.Clear(); }
        void OnDisable() { squares.Clear(); if (light != null) { if (Application.isPlaying) Destroy(light); else DestroyImmediate(light); } light = null; green = null; }

        void LateUpdate()
        {
            if (map == null || mesh == null || material == null) return;
            if (green == null) green = map.bytes;
            if (light == null) light = Lighter(mesh);
            var ground = Terrain.activeTerrain; Camera cam = Camera.main;
#if UNITY_EDITOR
            if (!Application.isPlaying && UnityEditor.SceneView.lastActiveSceneView != null) cam = UnityEditor.SceneView.lastActiveSceneView.camera;
#endif
            if (cam == null || ground == null) return;
            GeometryUtility.CalculateFrustumPlanes(cam, planes);
            Vector3 eye = cam.transform.position; frame++;
            int r = Mathf.CeilToInt(until / Side), cx = Mathf.FloorToInt(eye.x / Side), cz = Mathf.FloorToInt(eye.z / Side), made = 0;
            for (int j = -r; j <= r; j++)
                for (int i = -r; i <= r; i++)
                {
                    var c = new Vector2Int(cx + i, cz + j); Square q;
                    if (!squares.TryGetValue(c, out q))
                    {
                        if (Application.isPlaying && made >= 6 && Mathf.Abs(i) + Mathf.Abs(j) > 2) continue;   // a few squares each frame, the closest always
                        q = Grow(c, ground); squares[c] = q; made++;
                    }
                    q.seen = frame;
                    if (q.all.Length == 0) continue;
                    float d = Mathf.Sqrt(q.box.SqrDistance(eye));
                    if (d > until || !GeometryUtility.TestPlanesAABB(planes, q.box)) continue;
                    var rp = new RenderParams(material) { worldBounds = q.box, shadowCastingMode = ShadowCastingMode.Off, receiveShadows = true, motionVectorMode = MotionVectorGenerationMode.Camera, lightProbeUsage = LightProbeUsage.Off };
                    Graphics.RenderMeshInstanced(rp, d < full ? mesh : light, 0, q.all);
                }
            if (frame % 60 == 0)
            {
                old.Clear(); foreach (var p in squares) if (frame - p.Value.seen > 120) old.Add(p.Key);
                foreach (var k in old) squares.Remove(k);
            }
        }

        Square Grow(Vector2Int c, Terrain ground)
        {
            work.Clear(); var dice = new System.Random(c.x * 73856093 ^ c.y * 19349663);
            float R() => (float)dice.NextDouble();
            int n = Mathf.RoundToInt(Side / gap); float step = Side / n, half = mapSize * 0.5f;
            for (int j = 0; j < n; j++)
                for (int i = 0; i < n; i++)
                {
                    float x = c.x * Side + (i + R()) * step, z = c.y * Side + (j + R()) * step, luck = R(), turn = R() * 360f, size = R();
                    int a = Mathf.FloorToInt(x + half), b = Mathf.FloorToInt(z + half);
                    if (a < 1 || b < 1 || a >= mapSize - 1 || b >= mapSize - 1) continue;
                    float g = green[b * mapSize + a] / 255f;
                    if (g < 0.12f || luck > g * 1.25f) continue;
                    var at = new Vector3(x, 0f, z); at.y = ground.SampleHeight(at) + ground.transform.position.y - 0.03f;
                    float patch = Mathf.PerlinNoise(x * 0.045f + 91f, z * 0.045f + 37f);               // longer and shorter places
                    work.Add(Matrix4x4.TRS(at, LandScatter.Lean(ground, at) * Quaternion.Euler(0f, turn, 0f), Vector3.one * (0.5f + 0.75f * patch + 0.25f * size) * Mathf.Lerp(0.6f, 1f, g)));
                }
            var q = new Square { all = work.ToArray() };
            if (q.all.Length > 0) { q.box = new Bounds(q.all[0].GetPosition(), Vector3.zero); foreach (var m in q.all) q.box.Encapsulate(m.GetPosition()); q.box.Expand(4f); }
            return q;
        }

        /// <summary>The same tuft with a third of the blades, a little wider, for further away.</summary>
        static Mesh Lighter(Mesh from)
        {
            var t = from.triangles; var keep = new List<int>();
            for (int i = 0; i + 5 < t.Length; i += 6) if (i / 6 % 3 == 0) for (int k = 0; k < 6; k++) keep.Add(t[i + k]);
            var v = from.vertices; for (int i = 0; i < v.Length; i++) { v[i].x *= 1.25f; v[i].z *= 1.25f; }
            var m = new Mesh { name = from.name + " light", hideFlags = HideFlags.HideAndDontSave, vertices = v, normals = from.normals, tangents = from.tangents, uv = from.uv, triangles = keep.ToArray() };
            m.RecalculateBounds(); return m;
        }
    }
}

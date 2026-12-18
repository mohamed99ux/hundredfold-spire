using System;
using System.Collections.Generic;
using System.Text;
using UnityEngine;
using UnityEngine.Rendering;

namespace HundredfoldSpire
{
    /// <summary>
    /// Draws everything there is a lot of: crops, grass, hedges, trees, field walls, rocks.
    /// The land is cut into squares. Near squares get the full models, far squares get light ones, and very far squares get nothing.
    /// </summary>
    [ExecuteAlways]
    public class LandScatter : MonoBehaviour
    {
        [Serializable] public class Lod { public Mesh mesh; public Material[] materials; public float until; }
        [Serializable]
        public class Kind
        {
            public string name;
            public Lod[] lods;
            public float square = 32f, shadowsUntil;
            [Tooltip("The size of the solid part, so Ren cannot walk through it. Zero means he can.")]
            public Vector3 solid;
            [Tooltip("Follow the slope of the ground.")]
            public bool lies;
            [Tooltip("Half the length of a wall or fence piece. It leans so that both ends stand on the ground.")]
            public float span;
        }

        public TextAsset places;
        public Kind[] kinds;
        [Range(0.3f, 2f), Tooltip("1 is normal. Lower is faster, higher shows more far away.")]
        public float reach = 1f;
        public bool shadows = true;

        class Square { public Matrix4x4[] all; public Bounds box; }
        class Set { public Kind kind; public Square[] squares; public float[] raw; }
        Set[] sets;
        readonly Plane[] planes = new Plane[6];
        public int DrawnLastFrame { get; private set; }

        void OnEnable() { Load(); }
        void OnDisable() { sets = null; }

        void Load()
        {
            sets = null;
            if (places == null || kinds == null) return;
            var byName = new Dictionary<string, float[]>();
            byte[] b = places.bytes; int p = 0;
            int Int() { int v = BitConverter.ToInt32(b, p); p += 4; return v; }
            int total = Int();
            for (int i = 0; i < total; i++)
            {
                int n = Int(); string name = Encoding.ASCII.GetString(b, p, n); p += n;
                int count = Int(); var f = new float[count * 5]; Buffer.BlockCopy(b, p, f, 0, f.Length * 4); p += f.Length * 4;
                byName[name] = f;
            }
            var list = new List<Set>();
            foreach (var k in kinds)
            {
                float[] f;
                if (k.lods == null || k.lods.Length == 0 || k.lods[0].mesh == null || !byName.TryGetValue(k.name, out f)) continue;
                var cells = new Dictionary<Vector2Int, List<Matrix4x4>>();
                Bounds shape = k.lods[0].mesh.bounds; float size = shape.center.magnitude + shape.extents.magnitude;
                var ground = k.lies || k.span > 0f ? Terrain.activeTerrain : null;
                for (int i = 0; i < f.Length; i += 5)
                {
                    var at = new Vector3(f[i], f[i + 1], f[i + 2]);
                    var c = new Vector2Int(Mathf.FloorToInt(at.x / k.square), Mathf.FloorToInt(at.z / k.square));
                    List<Matrix4x4> l; if (!cells.TryGetValue(c, out l)) cells[c] = l = new List<Matrix4x4>();
                    if (k.span > 0f && ground != null)
                    {
                        Vector3 side = Quaternion.Euler(0f, f[i + 3], 0f) * Vector3.right * (k.span * f[i + 4]);
                        float a = ground.SampleHeight(at - side), e = ground.SampleHeight(at + side); at.y = (a + e) * 0.5f + ground.transform.position.y - 0.03f;
                        float tilt = Mathf.Atan2(e - a, 2f * k.span * f[i + 4]);
                        l.Add(Matrix4x4.TRS(at, Quaternion.Euler(0f, f[i + 3], 0f) * Quaternion.Euler(0f, 0f, tilt * Mathf.Rad2Deg), new Vector3(f[i + 4] / Mathf.Cos(tilt), 1f, 1f)));
                        continue;
                    }
                    l.Add(Matrix4x4.TRS(at, Lean(ground, at) * Quaternion.Euler(0f, f[i + 3], 0f), Vector3.one * f[i + 4]));
                }
                var squares = new List<Square>();
                foreach (var l in cells.Values)
                    for (int s = 0; s < l.Count; s += 450)       // the graphics card takes at most 511 at once
                    {
                        var part = l.GetRange(s, Mathf.Min(450, l.Count - s)).ToArray();
                        var box = new Bounds(part[0].GetPosition(), Vector3.zero); float big = 0f;
                        foreach (var m in part) { box.Encapsulate(m.GetPosition()); big = Mathf.Max(big, m.GetColumn(1).magnitude); }
                        box.Expand(size * big * 2f);
                        squares.Add(new Square { all = part, box = box });
                    }
                list.Add(new Set { kind = k, squares = squares.ToArray(), raw = f });
            }
            sets = list.ToArray();
        }

        internal static Quaternion Lean(Terrain ground, Vector3 at)
        {
            if (ground == null) return Quaternion.identity;
            Vector3 p = at - ground.transform.position, size = ground.terrainData.size;
            return Quaternion.FromToRotation(Vector3.up, ground.terrainData.GetInterpolatedNormal(p.x / size.x, p.z / size.z));
        }

        void LateUpdate()
        {
            if (sets == null) { Load(); if (sets == null) return; }
            Camera cam = Camera.main;
#if UNITY_EDITOR
            if (!Application.isPlaying && UnityEditor.SceneView.lastActiveSceneView != null) cam = UnityEditor.SceneView.lastActiveSceneView.camera;
#endif
            if (cam == null) return;
            GeometryUtility.CalculateFrustumPlanes(cam, planes);
            Vector3 eye = cam.transform.position; int drawn = 0;
            foreach (var set in sets)
            {
                var k = set.kind; int last = k.lods.Length - 1; float end = k.lods[last].until * reach;
                foreach (var q in set.squares)
                {
                    float d = Mathf.Sqrt(q.box.SqrDistance(eye));
                    if (d > end) continue;
                    bool dark = shadows && d < k.shadowsUntil;
                    if (!(dark && d < 45f) && !GeometryUtility.TestPlanesAABB(planes, q.box)) continue;
                    int i = 0; while (i < last && d > k.lods[i].until * reach) i++;
                    var lod = k.lods[i];
                    for (int s = 0; s < lod.materials.Length; s++)
                    {
                        var rp = new RenderParams(lod.materials[s]) { worldBounds = q.box, shadowCastingMode = dark ? ShadowCastingMode.On : ShadowCastingMode.Off, receiveShadows = true, motionVectorMode = MotionVectorGenerationMode.Camera, lightProbeUsage = LightProbeUsage.Off };
                        Graphics.RenderMeshInstanced(rp, lod.mesh, s, q.all);
                    }
                    drawn += q.all.Length;
                }
            }
            DrawnLastFrame = drawn;
        }

        /// <summary>The solid things closest to a point: where they are, how they are turned, and how big they are.</summary>
        public void Solid(Vector3 near, float radius, List<(Vector3 at, Quaternion turn, Vector3 size)> found)
        {
            found.Clear();
            if (sets == null) return;
            foreach (var set in sets)
            {
                if (set.kind.solid == Vector3.zero) continue;
                foreach (var q in set.squares)
                {
                    if (q.box.SqrDistance(near) > radius * radius) continue;
                    foreach (var m in q.all)
                    {
                        Vector3 p = m.GetPosition();
                        if ((p - near).sqrMagnitude < radius * radius) found.Add((p, m.rotation, Vector3.Scale(set.kind.solid, m.lossyScale)));
                    }
                }
            }
        }
    }
}

using System.Collections.Generic;
using UnityEngine;

namespace HundredfoldSpire
{
    /// <summary>
    /// Wakes up what is close to Ren and puts the rest to sleep: the rooms inside the houses,
    /// and the solid shapes of walls, fences and tree trunks.
    /// </summary>
    public class LandNear : MonoBehaviour
    {
        public Transform ren;
        public LandScatter scatter;
        public GameObject[] rooms;
        public float roomsWithin = 38f, solidWithin = 11f;
        readonly List<(Vector3 at, Quaternion turn, Vector3 size)> found = new List<(Vector3, Quaternion, Vector3)>();
        readonly List<BoxCollider> pool = new List<BoxCollider>();
        public FloorDay day;
        public Light[] daylight;
        [Tooltip("The windows as you see them from inside a room.")] public Material glass;
        float next;

        void Update()
        {
            if (Time.time < next || ren == null) return;
            next = Time.time + 0.2f;
            Vector3 p = ren.position;
            if (rooms != null)
                foreach (var r in rooms)
                {
                    if (r == null) continue;
                    float d = (r.transform.position - p).magnitude;
                    bool on = r.activeSelf ? d < roomsWithin + 6f : d < roomsWithin;
                    if (on != r.activeSelf) r.SetActive(on);
                }
            if (day != null && daylight != null)
            {
                float t = day.Time01, sky = t < 0.5f ? 1f : t < 0.72f ? 1f - (t - 0.5f) / 0.22f * 0.93f : t < 0.93f ? 0.07f : 0.07f + (t - 0.93f) / 0.07f * 0.93f;
                foreach (var l in daylight) if (l != null && l.gameObject.activeInHierarchy) l.intensity = 9f * sky;
                if (glass != null) glass.SetColor("_EmissiveColor", new Color(.8f, .9f, 1f) * (26f * sky + .25f));
            }
            if (scatter == null) return;
            scatter.Solid(p, solidWithin, found);
            for (int i = 0; i < found.Count; i++)
            {
                if (i >= pool.Count)
                {
                    var go = new GameObject("Solid"); go.transform.SetParent(transform, false);
                    pool.Add(go.AddComponent<BoxCollider>());
                }
                var c = pool[i]; var f = found[i];
                c.transform.SetPositionAndRotation(f.at, f.turn);
                c.size = f.size; c.center = Vector3.up * f.size.y * 0.5f; c.enabled = true;
            }
            for (int i = found.Count; i < pool.Count; i++) pool[i].enabled = false;
        }
    }
}

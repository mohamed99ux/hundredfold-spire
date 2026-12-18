#if UNITY_EDITOR
using System.Collections;
using System.IO;
using System.Text;
using UnityEngine;

namespace HundredfoldSpire
{
    /// <summary>Only for checking the work: takes pictures of the land while the game runs, and measures the speed at every place.</summary>
    public class LandPhotos : MonoBehaviour
    {
        struct View { public string name; public Vector3 from, to; public float lens, time; }
        static View V(string n, float t, float lens, float x, float up, float z, float tx, float ty, float tz) => new View { name = n, time = t, lens = lens, from = new Vector3(x, up, z), to = new Vector3(tx, ty, tz) };

        IEnumerator Start()
        {
            string folder = Path.Combine(Application.dataPath, "HundredfoldSpire/Photos~");
            Directory.CreateDirectory(folder);
            var day = FindAnyObjectByType<FloorDay>(); var ren = FindAnyObjectByType<RenController>(); var scatter = FindAnyObjectByType<LandScatter>();
            var cam = Camera.main; var brain = cam.GetComponent("CinemachineBrain") as Behaviour; var ground = Terrain.activeTerrain;
            float Up(float x, float z) => ground.SampleHeight(new Vector3(x, 0f, z)) + ground.transform.position.y;
            var log = new StringBuilder(SystemInfo.graphicsDeviceName + " " + Screen.width + "x" + Screen.height + "\n");
            day.running = false; day.JumpTo(0.10f);
            yield return new WaitForSecondsRealtime(4f);
            yield return Speed(log, "playing, on the green", scatter);
            yield return Snap(folder, "play");
            if (brain != null) brain.enabled = false;
            var moves = ren.GetComponent<RenMoves>();
            // what to photograph comes from a small text file: name time lens x up z tx up tz
            var views = new System.Collections.Generic.List<View>(); var walks = new System.Collections.Generic.List<string[]>();
            foreach (var line in File.ReadAllLines(Path.Combine(folder, "views.txt")))
            {
                var w = line.Split(' '); if (w.Length < 9) continue;
                float N(int k) => float.Parse(w[k], System.Globalization.CultureInfo.InvariantCulture);
                if (w[0] == "walk") walks.Add(w); else views.Add(V(w[0], N(1), N(2), N(3), N(4), N(5), N(6), N(7), N(8)));
            }
            var body = ren.GetComponent<CharacterController>(); moves.enabled = false; ren.enabled = false;
            foreach (var w in walks)   // can Ren really get there on his own feet?
            {
                float N(int k) => float.Parse(w[k], System.Globalization.CultureInfo.InvariantCulture);
                body.enabled = false; ren.transform.position = new Vector3(N(2), N(3), N(4)); body.enabled = true;
                yield return new WaitForSecondsRealtime(1f);
                var way = new Vector3(N(5), 0f, N(6)).normalized; float left = N(7), low = ren.transform.position.y; Vector3 begin = ren.transform.position;
                while (left > 0f) { float d = Mathf.Min(Time.deltaTime, .05f); left -= d; body.Move((way * 1.75f + Vector3.down * 4f) * d); yield return null; }
                log.AppendLine("WALK " + w[1] + " from " + begin.ToString("0.00") + " to " + ren.transform.position.ToString("0.00") + " up " + (ren.transform.position.y - low).ToString("0.00"));
            }
            foreach (var v in views)
            {
                day.JumpTo(v.time);
                Vector3 at = v.from, to = v.to; if (at.y < 50f && v.name[0] != '=') at.y += Up(at.x, at.z); if (v.name[0] != '=' && to.y < 20f && (to - at).magnitude < 200f) to.y += Up(to.x, to.z);
                body.enabled = false; Vector3 back = at - (to - at).normalized * 3f; if (!v.name.StartsWith("ren")) ren.transform.position = new Vector3(back.x, at.y - 1.6f, back.z); else { ren.transform.position = new Vector3(6f, Up(6f, .5f) + .02f, .5f); ren.transform.rotation = Quaternion.LookRotation(new Vector3(to.x - at.x, 0f, to.z - at.z)); }
                cam.transform.position = at; cam.transform.rotation = Quaternion.LookRotation(to - at); cam.fieldOfView = v.lens;
                yield return new WaitForSecondsRealtime(1.5f);
                if (v.lens > 40f) yield return Speed(log, v.name, scatter);
                yield return Snap(folder, v.name.TrimStart('='));
            }
            body.enabled = true; ren.enabled = true; moves.enabled = true; moves.Place(new Vector3(6f, Up(6f, .5f) + .08f, .5f));
            if (brain != null) brain.enabled = true;
            day.running = true;
            File.WriteAllText(Path.Combine(folder, "land_speed.txt"), log.ToString());
            Destroy(gameObject);
        }

        static IEnumerator Speed(StringBuilder log, string name, LandScatter scatter)
        {
            float t = 0f; int n = 0;
            while (n < 10 || t < 1.5f) { yield return null; t += Time.unscaledDeltaTime; n++; }
            log.AppendLine(name + ": " + (n / t).ToString("0.0") + " fps, plants drawn " + (scatter != null ? scatter.DrawnLastFrame : 0));
        }

        static IEnumerator Snap(string folder, string name)
        {
            yield return new WaitForEndOfFrame();
            ScreenCapture.CaptureScreenshot(Path.Combine(folder, "land_" + name + ".png"));
            yield return null; yield return null; yield return null;
        }
    }
}
#endif

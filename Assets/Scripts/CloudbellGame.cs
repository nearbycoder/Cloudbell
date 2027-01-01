using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.EnhancedTouch;
using FingerTouch = UnityEngine.InputSystem.EnhancedTouch.Touch;

namespace Cloudbell
{
    public sealed partial class CloudbellGame : MonoBehaviour
    {
        [Serializable] class Placement
        {
            public string name = "";
            public float x=0,y=0,z=0,yaw=0,scale=1;
        }

        [Serializable] class World
        {
            public string[] names = Array.Empty<string>();
            public Placement[] items = Array.Empty<Placement>();
        }

        enum ScreenMode { Title, Play, Pause, Finish }
        enum Page { None, Workshop, Settings, Controls, ConfirmNewGame }

        const string SaveKey = "Cloudbell.v1";
        readonly Dictionary<string, Mesh> meshes = new Dictionary<string, Mesh>();
        readonly Dictionary<string, AudioClip> sounds = new Dictionary<string, AudioClip>();
        readonly List<Transform> flowers = new List<Transform>();
        readonly List<Transform> ice = new List<Transform>();
        readonly List<Transform> ships = new List<Transform>();
        readonly List<GameObject> foliage = new List<GameObject>();
        readonly List<GameObject> groundDetails = new List<GameObject>();
        readonly Transform[] locks = new Transform[2], tools = new Transform[Garden.Tools.Length];
        readonly Transform[] sparks = new Transform[60];
        readonly Vector3[] velocities = new Vector3[60];
        readonly float[] life = new float[60];
        int spark;
        ScreenMode mode;
        Page page;
        bool Playing => mode == ScreenMode.Play && page == Page.None;
        Garden g;
        Material material, petals, turf, grass;
        World world;
        Camera eye;
        Transform bee, flare, note, creature, landscape;
        readonly Transform[] weather = new Transform[90];
        readonly Transform[] echoes = new Transform[7];
        AudioSource music, effects, ambience;
        Texture2D title, cover;
        float nextStep;
        bool leftFoot;
        int weatherCount;
        float skyTime, walk, stroke = 1, strokeStrength, strokeDuration = 1, hitTime;
        static bool Mobile => Application.isMobilePlatform;
        Vector2 stick;
        bool gathering, waitForRelease;

        void OnEnable() => EnhancedTouchSupport.Enable();
        void OnDisable()
        {
            FlushSettings();
            EnhancedTouchSupport.Disable();
        }

        void Awake()
        {
            g = Garden.Load(PlayerPrefs.GetString(SaveKey));
            settings = Settings.Load();
            eye = gameObject.AddComponent<Camera>();
            eye.nearClipPlane = .035f;
            eye.farClipPlane = 140;
            gameObject.AddComponent<AudioListener>();
            music = gameObject.AddComponent<AudioSource>();
            music.loop = true;
            effects = gameObject.AddComponent<AudioSource>();
            ambience = gameObject.AddComponent<AudioSource>();
            ambience.loop = true;
            QualitySettings.vSyncCount = 0;
            ApplySettings();
            foreach (string key in new[]{"pluck0","pluck1","pluck2","pluck3","pluck4","sell","upgrade",
                "full","cleared","opened","win","chord","ice","note1","note2","note3","note4","note5","note6"})
                sounds[key] = Resources.Load<AudioClip>(key);
            foreach (string key in new[]{"select","back","miss","combo","bridgeStep","ready","bee","fork","fan","horn","lyre"})
                sounds[key] = Resources.Load<AudioClip>("Sound/"+key);
            title = Resources.Load<Texture2D>("title");
            cover = Resources.Load<Texture2D>(Screen.width>Screen.height ? "skygarden" : "skygarden-tall");
            star = MakeStar();
            material = new Material(Resources.Load<Shader>("Sun"));
            petals = new Material(material);
            petals.SetFloat("_Breeze",1);
            turf = new Material(material);
            turf.SetTexture("_Meadows",Resources.Load<Texture2D>("meadows"));
            turf.SetFloat("_Surface",1);
            grass = new Material(turf);
            grass.SetFloat("_Surface",2);
            grass.SetFloat("_Breeze",2);
            RenderSettings.skybox = new Material(Resources.Load<Shader>("Sky"));
            RenderSettings.skybox.SetTexture("_CloudSea",Resources.Load<Texture2D>("cloudsea"));
            LoadWorld();
            UpdateLayout();
            Navigate(ScreenMode.Title);
            Animate(0);
        }

        void LoadWorld()
        {
            world = JsonUtility.FromJson<World>(Resources.Load<TextAsset>("world").text);
            using (var reader = new BinaryReader(new MemoryStream(Resources.Load<TextAsset>("models").bytes)))
            {
                foreach (string name in world.names)
                {
                    int count = reader.ReadInt32();
                    var points = new Vector3[count];
                    var colors = new Color32[count];
                    var indices = new int[count];
                    for (int i=0; i<count; i++)
                    {
                        points[i] = new Vector3(reader.ReadSingle(),reader.ReadSingle(),reader.ReadSingle());
                        colors[i] = new Color32(reader.ReadByte(),reader.ReadByte(),reader.ReadByte(),reader.ReadByte());
                        indices[i] = i;
                    }
                    Mesh mesh = new Mesh { name = name, vertices = points, colors32 = colors, triangles = indices };
                    mesh.RecalculateNormals();
                    meshes.Add(name,mesh);
                }
            }
            for (int i=0; i<tools.Length; i++)
            {
                tools[i] = Place(Garden.Tools[i],0,0,0);
                tools[i].SetParent(transform,false);
            }
            for (int i=0; i<weather.Length; i++)
                weather[i] = Place("mote",0,0,0,0,.36f);
            for (int i=0; i<sparks.Length; i++)
            {
                sparks[i]=Place("mote",0,0,0);
                sparks[i].gameObject.SetActive(false);
            }
            BuildRegion();
        }

        void BuildRegion()
        {
            if (landscape)
            {
                landscape.gameObject.SetActive(false);
                Destroy(landscape.gameObject);
            }
            landscape = new GameObject(g.Region).transform;
            ships.Clear();
            flowers.Clear();
            ice.Clear();
            foliage.Clear();
            groundDetails.Clear();
            ClearSparks();
            music.clip = Resources.Load<AudioClip>(g.Chapter==0 ? "music" : "music"+g.Chapter);
            music.Play();
            ambience.clip = Resources.Load<AudioClip>("Sound/wind"+g.Chapter);
            ambience.Play();
            sounds["step"] = Resources.Load<AudioClip>("Sound/step"+g.Chapter);
            sounds["scuff"] = Resources.Load<AudioClip>("Sound/scuff"+g.Chapter);
            Shader.SetGlobalFloat("_CloudRegion",g.Chapter);
            foreach (var item in world.items)
            {
                Transform prop = Place(item.name,item.x,item.y,item.z,item.yaw,item.scale);
                if (item.name == "ship") ships.Add(prop);
                if (item.name.StartsWith("island")) prop.GetComponent<MeshRenderer>().sharedMaterial=turf;
                if (item.name == "grass")
                {
                    prop.GetComponent<MeshRenderer>().sharedMaterial = grass;
                    groundDetails.Add(prop.gameObject);
                }
                if (item.name == "fern" || item.name == "tuft" || item.name == "daisy" || item.name == "stones")
                    foliage.Add(prop.gameObject);
            }
            for (int i=0; i<g.Field.Count; i++)
            {
                Bloom b = g.Field[i];
                Transform flower = Place(Garden.Flowers[b.Island],b.X,0,b.Z,i*137,.92f+i%6*.031f);
                flower.GetComponent<MeshRenderer>().sharedMaterial = petals;
                flowers.Add(flower);
                ice.Add(b.Frozen && !b.Picked ? Place("ice",b.X,0,b.Z) : null);
                Transform shadow=Place("shade",b.X,0,b.Z,0,.72f);
                shadow.SetParent(flower,true);
                groundDetails.Add(shadow.gameObject);
                flower.gameObject.SetActive(!b.Picked);
            }
            note = Place("note",0,1,0);
            for (int i=0; i<echoes.Length; i++) echoes[i]=Place("note",0,1,0);
            creature = Place("sky"+g.Chapter,0,7,20);
            locks[0] = Place("lock",-9.5f,0,0,-90);
            locks[1] = Place("lock",9.5f,0,0,90);
            bee = Place("bee",0,0,0);
            flare = Place("flare",0,8,7.8f);
            ApplyDetail();
        }

        Transform Place(string name, float x, float y, float z, float yaw=0, float size=1)
        {
            var obj = new GameObject(name);
            if (landscape) obj.transform.SetParent(landscape,false);
            if (meshes.ContainsKey(name+g.Chapter)) name+=g.Chapter;
            obj.AddComponent<MeshFilter>().sharedMesh = meshes[name];
            obj.AddComponent<MeshRenderer>().sharedMaterial = material;
            obj.transform.position = new Vector3(x,y,z);
            obj.transform.localScale = Vector3.one*size;
            obj.transform.rotation = Quaternion.Euler(0,yaw,0);
            return obj.transform;
        }

        void Refresh()
        {
            for (int i=0; i<2; i++) locks[i].gameObject.SetActive(!g.Open[i+1]);
            bee.gameObject.SetActive(g.Levels[3]>0);
            flare.gameObject.SetActive(g.Won);
            for (int i=0; i<tools.Length; i++)
                tools[i].gameObject.SetActive(Playing && !g.Encore && i==g.Levels[0]);
        }

        void SaveGame()
        {
            PlayerPrefs.SetString(SaveKey, g.Save());
            PlayerPrefs.Save();
            g.Dirty = false;
        }

        void StartVoyage(Garden next)
        {
            g = next;
            SaveGame();
            BuildRegion();
            Navigate(ScreenMode.Play);
        }

        void ReturnToTitle()
        {
            SaveGame();
            // An unfinished encore saves the cleared voyage, never a partial route.
            if (g.Encore) g = Garden.Load(PlayerPrefs.GetString(SaveKey));
            Navigate(ScreenMode.Title);
        }

        // Keep the underlying screen while a page is open. Escape and Back
        // then lead to the same place, including the Tab shortcut from play.
        void Navigate(ScreenMode next, Page overlay = Page.None)
        {
            if (Playing && !g.Won) SaveGame();
            g.StopMoving();
            nextStep = g.Stride+.72f;
            mode = next;
            page = overlay;
            ApplyMix();
            ResetMenuInput();
            FlushSettings();
            stick = Vector2.zero;
            gathering = false;
            waitForRelease = Down(Key.Space) || Mouse.current?.leftButton.isPressed == true;
            stroke = 1;
            walk = hitTime = 0;
            Cursor.lockState = !Mobile && Playing ? CursorLockMode.Locked : CursorLockMode.None;
            Cursor.visible = !Playing;
            Refresh();
        }

        void Back()
        {
            effects.PlayOneShot(sounds["back"]);
            if (page != Page.None) Navigate(mode);
            else if (mode == ScreenMode.Play) Navigate(ScreenMode.Pause);
            else if (mode == ScreenMode.Pause) Navigate(ScreenMode.Play);
            else if (mode == ScreenMode.Finish) ReturnToTitle();
        }

        void OnApplicationFocus(bool focused)
        {
            AudioListener.pause = !focused;
            if (focused) return;
            if (Playing) Navigate(ScreenMode.Pause);
            ResetMenuInput();
            FlushSettings();
        }

        void OnApplicationPause(bool paused)
        {
            OnApplicationFocus(!paused);
        }

        static bool Pressed(Key key) => Keyboard.current?[key].wasPressedThisFrame == true;
        static bool Down(Key key) => Keyboard.current?[key].isPressed == true;
        static float Axis(Key plus, Key minus) => (Down(plus)?1:0) - (Down(minus)?1:0);

        void ReadTouches(ref Vector2 look, ref bool use, ref bool chord, ref bool held, ref bool pressed)
        {
            stick = Vector2.zero;
            foreach (var touch in FingerTouch.activeTouches)
            {
                if (!touch.inProgress) continue;
                Vector2 start = UiPoint(touch.startScreenPosition);
                if (IslandBox.Contains(start) || InventoryBox.Contains(start))
                {
                    if (!touch.began) continue;
                    if (IslandBox.Contains(start)) Navigate(ScreenMode.Pause);
                    else Navigate(ScreenMode.Play, Page.Workshop);
                    return;
                }
                if (!g.Encore && GatherBox.Contains(start))
                {
                    held = true;
                    pressed |= touch.began;
                }
                else if (UseBox.Contains(start)) use |= touch.began;
                else if (!g.Encore && ChordBox.Contains(start)) chord |= touch.began;
                else if (start.x < uiWidth * .42f)
                    stick = Vector2.ClampMagnitude((touch.screenPosition-touch.startScreenPosition)/(72*uiScale), 1);
                else if (!touch.began)
                    look += touch.delta * (.19f/uiScale);
            }
        }

        void Play(float dt)
        {
            var mouse = Mouse.current;
            Vector2 look = (mouse?.delta.ReadValue() ?? Vector2.zero) * .115f;
            bool use = Pressed(Key.E), chord = Pressed(Key.R) || mouse?.rightButton.wasPressedThisFrame == true;
            bool held = Down(Key.Space) || mouse?.leftButton.isPressed == true;
            bool pressed = Pressed(Key.Space) || mouse?.leftButton.wasPressedThisFrame == true;
            if (Mobile) ReadTouches(ref look, ref use, ref chord, ref held, ref pressed);
            if (!Playing) return;

            if (!held) waitForRelease = false;
            if (!waitForRelease && !g.Encore)
            {
                if (settings.ToggleGather)
                {
                    if (pressed) gathering = !gathering;
                }
                else gathering = held;
                if (pressed && gathering && g.Bag < g.Capacity) StartStroke(.28f, .24f);
            }

            float lookX = look.x + Axis(Key.RightArrow, Key.LeftArrow) * 110 * dt;
            float lookY = -look.y + Axis(Key.DownArrow, Key.UpArrow) * 85 * dt;
            float sensitivity = settings.Sensitivity / 100f;
            float stride = g.Stride;
            int charge = g.Charge, multiplier = g.Multiplier, coins = g.Coins;
            bool running = Down(Key.LeftShift) || Down(Key.RightShift);
            if (Pressed(Key.F))
            {
                var destination = g.Destination;
                g.Yaw = Mathf.Atan2(destination.X-g.X, destination.Z-g.Z)*Mathf.Rad2Deg;
                g.Pitch = 15;
            }
            g.Tick(dt, Axis(Key.D,Key.A)+stick.x, Axis(Key.W,Key.S)+stick.y,
                lookX*sensitivity, lookY*sensitivity*(settings.InvertY ? -1 : 1), gathering, use, chord, running);
            if (g.Stride >= nextStep)
            {
                nextStep = g.Stride+(running ? 1.94f : 1.63f);
                leftFoot = !leftFoot;
                bool bridge = Mathf.Abs(g.X)>10 && Mathf.Abs(g.X)<16;
                effects.PlayOneShot(sounds[bridge ? "bridgeStep" : leftFoot ? "step" : "scuff"],.85f);
            }
            if (g.Charge==10 && charge<10) effects.PlayOneShot(sounds["ready"]);
            if (g.Multiplier>multiplier) effects.PlayOneShot(sounds["combo"]);
            if (g.Coins>coins && g.Harvest.Count>0 && !g.Sounds.Contains("sell")) effects.PlayOneShot(sounds["bee"]);
            if (pressed && gathering && g.Target<0 && g.Thawed.Count==0 && g.Harvest.Count==0)
                effects.PlayOneShot(sounds["miss"]);
            walk = Mathf.MoveTowards(walk, g.Stride > stride ? 1 : 0, dt*7);
            if (g.Won) Navigate(ScreenMode.Finish);
        }

        void Update()
        {
            UpdateLayout();
            float dt = Time.deltaTime;
            if (Pressed(Key.M)) ToggleSound();
            if (Pressed(Key.Escape)) Back();
            else if (Pressed(Key.Tab) && !g.Encore && (mode == ScreenMode.Play || mode == ScreenMode.Pause)
                && (page == Page.None || page == Page.Workshop))
                Navigate(mode, page == Page.Workshop ? Page.None : Page.Workshop);
            else if (Playing) Play(dt);
            else ReadMenuInput();

            foreach (int id in g.Harvest)
            {
                flowers[id].gameObject.SetActive(false);
                if (ice[id]) ice[id].gameObject.SetActive(false);
                if (!settings.ReducedMotion) Scatter(flowers[id].position);
            }
            g.Harvest.Clear();
            foreach (int id in g.Thawed)
                if (ice[id]) ice[id].gameObject.SetActive(false);
            g.Thawed.Clear();

            foreach (string sound in g.Sounds)
            {
                if (sound == "chord") StartStroke(1.35f, .42f);
                else if (sound.StartsWith("pluck") || sound == "ice") StartStroke(1, .28f-.025f*g.Levels[0]);
                if (sound.StartsWith("pluck")) effects.PlayOneShot(sounds[Garden.Tools[g.Levels[0]]]);
                effects.PlayOneShot(sounds[sound],sound.StartsWith("pluck") ? .78f : .6f);
            }
            g.Sounds.Clear();
            if (g.Dirty)
            {
                SaveGame();
                Refresh();
            }
            if (!pointerHeld) FlushSettings();
            Animate(dt);
        }

        void StartStroke(float strength, float seconds)
        {
            stroke = 0;
            strokeStrength = strength;
            strokeDuration = seconds;
            if (strength >= 1) hitTime = seconds;
        }

        void AnimateTool(float dt, float bob)
        {
            stroke = Mathf.Min(1, stroke + dt/strokeDuration);
            hitTime = Mathf.Max(0, hitTime - dt);
            float swing = settings.ReducedMotion ? 0 : strokeStrength * Mathf.Sin(stroke * Mathf.PI);
            float sweep = swing * Mathf.Cos(stroke * Mathf.PI);
            float breath = settings.ReducedMotion ? 0 : Mathf.Sin(skyTime*1.85f);
            float sway = bob * Mathf.Sin(g.Stride*1.2f);
            float lift = bob * Mathf.Sin(g.Stride*2.4f);

            // Work in view-relative units so the grip stays at the lower right at any FOV.
            const float depth = .34f;
            float halfHeight = depth * Mathf.Tan(eye.fieldOfView * .5f * Mathf.Deg2Rad);
            float right = .63f * Mathf.Min(eye.aspect, 1.85f);
            float fit = Mathf.Min(1, eye.aspect / 1.55f);
            Transform tool = tools[g.Levels[0]];
            tool.localScale = Vector3.one * (halfHeight * fit * (g.Levels[0] == 3 ? 1.43f : 1.7f));
            tool.localPosition = new Vector3(
                halfHeight * (right + .045f*sway - .22f*fit*swing),
                halfHeight * (-1.15f + .022f*breath + .025f*lift + .16f*fit*sweep),
                depth + halfHeight*.13f*swing);
            tool.localRotation = Quaternion.Euler(24 + 30*swing - 12*sweep, -6 - 12*swing, 14 + 3*sway + 18*sweep);
        }

        void Scatter(Vector3 position)
        {
            int count = 2 + settings.Detail*2;
            for (int n=0; n<count; n++)
            {
                spark = (spark+1)%sparks.Length;
                sparks[spark].position = position + Vector3.up*.72f;
                sparks[spark].gameObject.SetActive(true);
                velocities[spark] = UnityEngine.Random.insideUnitSphere*1.7f + Vector3.up*2;
                life[spark] = .48f;
            }
        }

        void ClearSparks()
        {
            for (int i=0; i<sparks.Length; i++)
            {
                life[i] = 0;
                sparks[i].gameObject.SetActive(false);
            }
        }

        void Animate(float dt)
        {
            bool vista = mode == ScreenMode.Title || mode == ScreenMode.Finish;
            float ambientDelta = settings.ReducedMotion || (!Playing && !vista) ? 0 : dt;
            skyTime += ambientDelta;
            Shader.SetGlobalFloat("_CloudTime", skyTime);
            float t = skyTime;
            if (vista)
            {
                // The gap between the mill and the southern cherry tree faces the beacon.
                float yaw = WideTitle ? -26 : -2;
                transform.position = new Vector3(.5f, 2.4f + .065f*Mathf.Sin(t*.72f), -5.65f);
                transform.rotation = Quaternion.Euler(2, yaw + 2*Mathf.Sin(t*.16f), 0);
            }
            else
            {
                float bob = settings.CameraBob && !settings.ReducedMotion ? walk : 0;
                transform.position = new Vector3(g.X, 1.56f + .028f*bob*Mathf.Sin(g.Stride*2.4f), g.Z);
                transform.rotation = Quaternion.Euler(g.Pitch, g.Yaw, 0);
                if (Playing && !g.Encore) AnimateTool(dt, bob);
            }
            bee.position = new Vector3(g.BeeX, 1.32f+.11f*Mathf.Sin(t*5), g.BeeZ);
            bee.rotation = Quaternion.Euler(0,t*65,0);
            flare.Rotate(0,ambientDelta*45,0);
            note.gameObject.SetActive(g.Song);
            note.position = new Vector3(g.NoteX,.95f+.15f*Mathf.Sin(t*3.6f),g.NoteZ);
            note.rotation = Quaternion.Euler(0,g.Yaw,0);
            for (int i=0; i<echoes.Length; i++)
            {
                bool visible = g.Encore && g.Echoes.Contains(i);
                echoes[i].gameObject.SetActive(visible);
                if (!visible) continue;
                echoes[i].position = new Vector3(g.EchoX(i),.92f+.13f*Mathf.Sin(t*3+i),g.EchoZ(i));
                echoes[i].rotation = note.rotation;
            }
            creature.position = new Vector3(31*Mathf.Sin(.12f*t),7+Mathf.Sin(t),24*Mathf.Cos(.12f*t));
            creature.rotation = Quaternion.Euler(0,t*.12f*Mathf.Rad2Deg,6*Mathf.Cos(t));
            Vector3 center = transform.position;
            bool fall = g.Chapter == 2 || g.Chapter == 3;
            for (int i=0; i<weatherCount; i++)
            {
                float y = (i*2.637f+t*(fall ? 1.12f : .41f))%8;
                weather[i].position = new Vector3((i*41.713f+t*.37f-center.x+220)%22-11+center.x,
                    fall ? 8-y : y, (i*9.749f+Mathf.Sin(t+i)-center.z+220)%22-11+center.z);
            }
            for (int i=0; i<ships.Count; i++)
            {
                Vector3 p = ships[i].position;
                p.y += Mathf.Cos(t*.45f+i)*.24f*ambientDelta;
                ships[i].position = p;
            }
            for (int i=0; i<sparks.Length; i++)
            {
                if (life[i]<=0) continue;
                life[i] -= dt;
                velocities[i].y -= dt*6;
                sparks[i].position += velocities[i]*dt;
                sparks[i].localScale = Vector3.one*Mathf.Max(life[i]*2,0);
                if (life[i]<=0) sparks[i].gameObject.SetActive(false);
            }
        }
    }
}

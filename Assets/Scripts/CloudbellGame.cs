using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.EnhancedTouch;
using FingerTouch = UnityEngine.InputSystem.EnhancedTouch.Touch;

namespace Cloudbell
{
    public sealed class CloudbellGame : MonoBehaviour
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

        enum ScreenMode { Title, Play, Workshop, Pause, Finish }

        const string SaveKey = "Cloudbell.v1";
        static readonly Color Ink = new Color(.045f,.18f,.216f,.94f);
        static readonly Color Gold = new Color(1,.8f,.32f);
        readonly Dictionary<string, Mesh> meshes = new Dictionary<string, Mesh>();
        readonly Dictionary<string, AudioClip> sounds = new Dictionary<string, AudioClip>();
        readonly List<Transform> flowers = new List<Transform>();
        readonly List<Transform> ice = new List<Transform>();
        readonly List<Transform> ships = new List<Transform>();
        readonly Transform[] locks = new Transform[2], tools = new Transform[Garden.Tools.Length];
        readonly Transform[] sparks = new Transform[60];
        readonly Vector3[] velocities = new Vector3[60];
        readonly float[] life = new float[60];
        int spark;
        ScreenMode mode;
        Garden g;
        Material material, petals, turf, grass;
        World world;
        Camera eye;
        Transform bee, flare, note, creature, landscape;
        readonly Transform[] weather = new Transform[90];
        readonly Transform[] echoes = new Transform[7];
        AudioSource music, effects;
        Texture2D title;
        float swing;
        bool muted;
        static bool Mobile => Application.isMobilePlatform;
        static float UiScale => Mathf.Min(Screen.width/1152f, Screen.height/720f);
        Vector2 stick;
        bool touchGather;

        void OnEnable() => EnhancedTouchSupport.Enable();
        void OnDisable() => EnhancedTouchSupport.Disable();

        void Awake()
        {
            g = Garden.Load(PlayerPrefs.GetString(SaveKey));
            eye = gameObject.AddComponent<Camera>();
            eye.nearClipPlane = .035f;
            eye.farClipPlane = 140;
            eye.fieldOfView = 65;
            gameObject.AddComponent<AudioListener>();
            music = gameObject.AddComponent<AudioSource>();
            music.loop = true;
            music.volume = .45f;
            effects = gameObject.AddComponent<AudioSource>();
            foreach (string key in new[]{"pluck0","pluck1","pluck2","pluck3","pluck4","sell","upgrade",
                "full","cleared","opened","win","chord","ice","note1","note2","note3","note4","note5","note6"})
                sounds[key] = Resources.Load<AudioClip>(key);
            title = Resources.Load<Texture2D>("title");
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
            LoadWorld();
            SetMode(ScreenMode.Title);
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
                tools[i] = Place(Garden.Tools[i],0,0,0,0,.64f);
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
            if (landscape) Destroy(landscape.gameObject);
            landscape = new GameObject(g.Region).transform;
            ships.Clear();
            flowers.Clear();
            ice.Clear();
            music.clip = Resources.Load<AudioClip>(g.Chapter==0 ? "music" : "music"+g.Chapter);
            Shader.SetGlobalFloat("_CloudRegion",g.Chapter);
            foreach (var item in world.items)
            {
                Transform prop = Place(item.name,item.x,item.y,item.z,item.yaw,item.scale);
                if (item.name == "ship") ships.Add(prop);
                if (item.name.StartsWith("island")) prop.GetComponent<MeshRenderer>().sharedMaterial=turf;
                if (item.name == "grass") prop.GetComponent<MeshRenderer>().sharedMaterial=grass;
            }
            for (int i=0; i<g.Field.Count; i++)
            {
                Bloom b = g.Field[i];
                Transform flower = Place(Garden.Flowers[b.Island],b.X,0,b.Z,i*137,.92f+i%6*.031f);
                flower.GetComponent<MeshRenderer>().sharedMaterial = petals;
                flowers.Add(flower);
                ice.Add(b.Frozen ? Place("ice",b.X,0,b.Z) : null);
                Transform shadow=Place("shade",b.X,0,b.Z,0,.72f);
                shadow.SetParent(flower,true);
            }
            note = Place("note",0,1,0);
            for (int i=0; i<echoes.Length; i++) echoes[i]=Place("note",0,1,0);
            creature = Place("sky"+g.Chapter,0,7,20);
            locks[0] = Place("lock",-9.5f,0,0,-90);
            locks[1] = Place("lock",9.5f,0,0,90);
            bee = Place("bee",0,0,0);
            flare = Place("flare",0,8,7.8f);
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
            for (int i=0; i<flowers.Count; i++)
            {
                flowers[i].gameObject.SetActive(!g.Field[i].Picked);
                if (ice[i]) ice[i].gameObject.SetActive(g.Field[i].Frozen && !g.Field[i].Picked);
            }
            for (int i=0; i<2; i++) locks[i].gameObject.SetActive(!g.Open[i+1]);
            bee.gameObject.SetActive(g.Levels[3]>0);
            flare.gameObject.SetActive(g.Won);
            for (int i=0; i<tools.Length; i++) tools[i].gameObject.SetActive(mode==ScreenMode.Play && !g.Encore && i==g.Levels[0]);
        }

        void Sail(bool reach)
        {
            g=g.Sail(reach);
            PlayerPrefs.SetString(SaveKey,g.Save());
            PlayerPrefs.Save();
            music.Stop();
            BuildRegion();
            SetMode(ScreenMode.Play);
        }

        void SetMode(ScreenMode next)
        {
            mode=next;
            Cursor.lockState = !Mobile && mode == ScreenMode.Play ? CursorLockMode.Locked : CursorLockMode.None;
            Cursor.visible = mode != ScreenMode.Play;
            if (next != ScreenMode.Title && !music.isPlaying) music.Play();
            Refresh();
        }

        void OnApplicationFocus(bool focused)
        {
            if (!focused && mode==ScreenMode.Play) SetMode(ScreenMode.Pause);
        }

        static bool Pressed(Key key) => Keyboard.current?[key].wasPressedThisFrame == true;
        static bool Down(Key key) => Keyboard.current?[key].isPressed == true;
        static float Axis(Key plus, Key minus) => (Down(plus)?1:0) - (Down(minus)?1:0);

        void ToggleSound()
        {
            muted=!muted;
            music.mute = effects.mute = muted;
        }

        void ReadTouches(ref Vector2 look, ref bool use, ref bool chord)
        {
            float scale = UiScale;
            float width = Screen.width / scale;
            stick = Vector2.zero;
            touchGather = false;
            foreach (var touch in FingerTouch.activeTouches)
            {
                if (!touch.inProgress) continue;
                Vector2 start = touch.startScreenPosition / scale;
                bool tap = touch.began;
                if (start.y > Screen.height/scale - 116)
                {
                    if (tap && start.x < 330) SetMode(ScreenMode.Pause);
                    if (tap && start.x > width-330) SetMode(ScreenMode.Workshop);
                }
                else if (start.x > width-345 && start.y < 206)
                {
                    if (start.y < 114) touchGather = true;
                    else if (start.x > width-176) use |= tap;
                    else chord |= tap;
                }
                else if (start.x < width*.42f)
                    stick = Vector2.ClampMagnitude((touch.screenPosition/scale-start)/85,1);
                else if (!tap)
                    look += touch.delta * (.19f/scale);
            }
        }

        void Update()
        {
            float dt=Time.deltaTime;
            if (Pressed(Key.M)) ToggleSound();
            if (Pressed(Key.Escape) && mode!=ScreenMode.Title && mode!=ScreenMode.Finish)
                SetMode(mode==ScreenMode.Play ? ScreenMode.Pause : ScreenMode.Play);
            if (Pressed(Key.Tab) && (mode==ScreenMode.Workshop || mode==ScreenMode.Play))
                SetMode(mode==ScreenMode.Play ? ScreenMode.Workshop : ScreenMode.Play);
            if (mode==ScreenMode.Play)
            {
                Vector2 look = (Mouse.current?.delta.ReadValue() ?? Vector2.zero)*.14f;
                bool use = Pressed(Key.E), chord = Pressed(Key.R);
                if (Mobile) ReadTouches(ref look,ref use,ref chord);
                float lookX = look.x + Axis(Key.RightArrow,Key.LeftArrow)*110*dt;
                float lookY = -look.y + Axis(Key.DownArrow,Key.UpArrow)*85*dt;
                bool gather = touchGather || Down(Key.Space) || Mouse.current?.leftButton.isPressed == true;
                if (mode==ScreenMode.Play)
                    g.Tick(dt,Axis(Key.D,Key.A)+stick.x,Axis(Key.W,Key.S)+stick.y,lookX,lookY,gather,use,chord);
                if (g.Won) SetMode(ScreenMode.Finish);
            }
            foreach (int id in g.Harvest)
            {
                for (int n=0; n<5; n++)
                {
                    spark=(spark+1)%sparks.Length;
                    sparks[spark].position=flowers[id].position+Vector3.up*.72f;
                    sparks[spark].gameObject.SetActive(true);
                    velocities[spark]=UnityEngine.Random.insideUnitSphere*1.7f+Vector3.up*2;
                    life[spark]=.48f;
                }
            }
            g.Harvest.Clear();
            foreach (string sound in g.Sounds)
            {
                if (sound.StartsWith("pluck") || sound=="chord" || sound=="ice") swing=1;
                effects.PlayOneShot(sounds[sound]);
            }
            g.Sounds.Clear();
            if (g.Dirty)
            {
                PlayerPrefs.SetString(SaveKey,g.Save());
                PlayerPrefs.Save();
                g.Dirty=false;
                Refresh();
            }
            Animate(dt);
        }

        void Animate(float dt)
        {
            float t=Time.time;
            if (mode==ScreenMode.Title || mode==ScreenMode.Finish)
            {
                transform.position=new Vector3(5.7f,2.5f+.09f*Mathf.Sin(t),-5.9f);
                transform.rotation=Quaternion.Euler(2,-24+3*Mathf.Sin(t*.22f),0);
            }
            else
            {
                transform.position=new Vector3(g.X,1.56f+.028f*Mathf.Sin(g.Stride*2.4f),g.Z);
                transform.rotation=Quaternion.Euler(g.Pitch,g.Yaw,0);
            }
            swing=Mathf.Max(0,swing-dt*4);
            Transform tool=tools[g.Levels[0]];
            tool.localPosition=new Vector3(.36f+.022f*Mathf.Sin(g.Stride*1.2f),-.46f+.012f*Mathf.Sin(t*2),.56f);
            tool.localRotation=Quaternion.Euler(32+swing*45,0,14+swing*16);
            bee.position=new Vector3(g.BeeX,1.32f+.11f*Mathf.Sin(t*5),g.BeeZ);
            bee.rotation=Quaternion.Euler(0,t*65,0);
            flare.Rotate(0,dt*45,0);
            note.gameObject.SetActive(g.Song);
            note.position=new Vector3(g.NoteX,.95f+.15f*Mathf.Sin(t*3.6f),g.NoteZ);
            note.rotation=Quaternion.Euler(0,g.Yaw,0);
            for (int i=0;i<echoes.Length;i++)
            {
                bool visible=g.Encore && g.Echoes.Contains(i);
                echoes[i].gameObject.SetActive(visible);
                if (!visible) continue;
                echoes[i].position=new Vector3(g.EchoX(i),.92f+.13f*Mathf.Sin(t*3+i),g.EchoZ(i));
                echoes[i].rotation=note.rotation;
            }
            creature.position=new Vector3(31*Mathf.Sin(.12f*t),7+Mathf.Sin(t),24*Mathf.Cos(.12f*t));
            creature.rotation=Quaternion.Euler(0,t*.12f*Mathf.Rad2Deg,6*Mathf.Cos(t));
            for (int i=0;i<weather.Length;i++)
            {
                bool fall=g.Chapter==2 || g.Chapter==3;
                float y=(i*2.637f+t*(fall?1.12f:.41f))%8;
                weather[i].position=new Vector3((i*41.713f+t*.37f-g.X+220)%22-11+g.X,
                    fall?8-y:y,(i*9.749f+Mathf.Sin(t+i)-g.Z+220)%22-11+g.Z);
            }
            for (int i=0; i<ships.Count; i++)
            {
                Vector3 p=ships[i].position;
                p.y+=Mathf.Cos(t*.45f+i)*.24f*dt;
                ships[i].position=p;
            }
            for (int i=0; i<sparks.Length; i++)
            {
                if (life[i]<=0) continue;
                life[i]-=dt;
                velocities[i].y-=dt*6;
                sparks[i].position+=velocities[i]*dt;
                sparks[i].localScale=Vector3.one*Mathf.Max(life[i]*2,0);
                if (life[i]<=0) sparks[i].gameObject.SetActive(false);
            }
        }

        static void Panel(Rect r,Color color)
        {
            GUI.color=color;
            GUI.DrawTexture(r,Texture2D.whiteTexture);
            GUI.color=Color.white;
        }

        static void Text(Rect r,string text,int size=20)
        {
            var style=new GUIStyle(GUI.skin.label){alignment=TextAnchor.MiddleCenter,fontSize=size,fontStyle=FontStyle.Bold};
            style.normal.textColor=Color.white;
            GUI.Label(r,text,style);
        }

        static bool Button(Rect r,string text,bool enabled=true)
        {
            Panel(r,enabled?Gold:new Color(.27f,.48f,.5f));
            var style=new GUIStyle(GUI.skin.label){alignment=TextAnchor.MiddleCenter,fontSize=19,fontStyle=FontStyle.Bold};
            style.normal.textColor=enabled?Ink:Color.white;
            GUI.Label(r,text,style);
            return enabled && GUI.Button(r,"",GUIStyle.none);
        }

        void OnGUI()
        {
            float scale=UiScale;
            GUI.matrix=Matrix4x4.Scale(new Vector3(scale,scale,1));
            float width=Screen.width/scale, height=Screen.height/scale;
            float x=width/2, y=height/2;
            if (mode==ScreenMode.Play)
            {
                Panel(new Rect(22,22,305,78),Ink);
                Text(new Rect(22,27,305,34),g.Encore?g.LoopScore:g.Progress,g.Encore?16:20);
                Text(new Rect(22,60,305,29),g.Status,16);
                if (g.Streak>1)
                {
                    Panel(new Rect(x-118,y+58,236,36),Ink);
                    Text(new Rect(x-118,y+58,236,36),g.Streak+" in a row   ×"+g.Multiplier,16);
                    Panel(new Rect(x-118,y+91,236*g.StreakTime/3.5f,3),Gold);
                }
                Panel(new Rect(width-327,22,305,78),Ink);
                Text(new Rect(width-327,27,305,34),g.Coins+" coins    /    "+g.Bag+" of "+g.Capacity+" bells");
                Text(new Rect(width-327,60,305,29),Mobile?"Tap for Workshop":"Tab   Workshop      M   Sound",16);
                if (Mobile)
                {
                    Text(new Rect(22,100,305,30),"Tap island to pause",17);
                    Panel(new Rect(64,height-200,160,160),Ink);
                    Text(new Rect(64,height-200,160,160),"Move");
                    Panel(new Rect(135+stick.x*68,height-129-stick.y*68,18,18),Gold);
                    Panel(new Rect(width-336,height-200,154,80),g.Charge==10?new Color(.13f,.55f,.45f):Ink);
                    Text(new Rect(width-336,height-200,154,80),"Chord");
                    Panel(new Rect(width-170,height-200,154,80),Ink);
                    Text(new Rect(width-170,height-200,154,80),"Use");
                    Panel(new Rect(width-336,height-108,320,90),Ink);
                    Text(new Rect(width-336,height-108,320,90),"Gather",26);
                }
                Panel(new Rect(x-96,22,192,44),Ink);
                Text(new Rect(x-96,22,192,44),g.Compass,17);
                Panel(new Rect(x-4,y-4,8,8),Color.white);
                Panel(new Rect(x-208,height-88,416,60),Ink);
                Text(new Rect(x-208,height-83,416,42),Mobile?g.TouchHint:g.Hint,18);
                Panel(new Rect(x-208,height-34,416*g.Charge/10f,6),Gold);
                if (g.Message.Length>0)
                {
                    Panel(new Rect(x-218,115,436,45),Ink);
                    Text(new Rect(x-218,115,436,45),g.Message,18);
                }
                return;
            }
            Panel(new Rect(0,0,width,height),new Color(.02f,.13f,.18f,.25f));
            if (mode==ScreenMode.Title || mode==ScreenMode.Finish)
            {
                bool finished=mode==ScreenMode.Finish || g.Won;
                GUI.DrawTexture(new Rect(x-350,y-290,700,222),title,ScaleMode.ScaleToFit);
                Panel(new Rect(x-286,y-30,572,224),Ink);
                if (finished && Button(new Rect(x-210,y+210,420,50),"Play encore   ·   "+g.Medal))
                {
                    g.StartEncore();
                    SetMode(ScreenMode.Play);
                    return;
                }
                if (finished && !g.Finale)
                {
                    Text(new Rect(x-280,y-18,560,48),"Set sail for "+g.NextRegion,27);
                    Text(new Rect(x-280,y+35,560,36),Garden.Forecast[g.Chapter+1],16);
                    Text(new Rect(x-280,y+72,560,28),"Choose a gift to keep for the remaining voyages",16);
                    if (Button(new Rect(x-250,y+119,240,52),"+0.55 m reach")) Sail(true);
                    if (Button(new Rect(x+10,y+119,240,52),"+12 bag space")) Sail(false);
                    return;
                }
                Text(new Rect(x-280,y-18,560,48),finished?"All 15 islands sing again":g.Voyage,27);
                Text(new Rect(x-280,y+35,560,30),finished?"Best streak "+g.Record+"   /   "+g.Coins+" coins":Garden.Forecast[g.Chapter],16);
                Text(new Rect(x-280,y+72,560,28),Mobile?"Drag left side to move, right side to look. Hold Gather.":"WASD   Move     Mouse   Look     Space   Gather     Tab   Shop",16);
                if (Button(new Rect(x-145,y+119,290,52),finished?"Play again":PlayerPrefs.HasKey(SaveKey)?"Continue":"Begin harvest"))
                {
                    if (finished) Sail(false);
                    else SetMode(ScreenMode.Play);
                }
                return;
            }
            bool shop=mode==ScreenMode.Workshop;
            Panel(new Rect(x-290,y-230,580,460),Ink);
            Text(new Rect(x-270,y-215,540,55),shop?"Workshop   /   "+g.Coins+" coins":g.Voyage,24);
            if (shop)
            {
                for (int i=0;i<4;i++)
                {
                    int cost=g.Cost(i);
                    Rect row=new Rect(x-253,y-143+i*61,506,49);
                    if (Button(row,g.Offer(i)+"     "+(cost==0?"MAX":cost+" coins"),cost>0 && cost<=g.Coins)) g.Buy(i);
                }
                Text(new Rect(x-255,y+102,510,32),g.Bonus,16);
            }
            else
            {
                Text(new Rect(x-270,y-161,540,32),g.Journal,16);
                Text(new Rect(x-270,y+106,540,32),Garden.Forecast[g.Chapter],15);
                if (Mobile)
                {
                    Text(new Rect(x-260,y-136,520,140),
                        "Drag left to move and right to look. Hold Gather.\n\nUse opens bridges and rings the beacon.\n\nTap Chord when the gold bar fills.",18);
                    if (Button(new Rect(x-150,y+45,300,53),muted?"Enable sound":"Mute sound")) ToggleSound();
                }
                else Text(new Rect(x-260,y-124,520,218),
                    "WASD   Move     /     Mouse or arrows   Look\n\nHold click or Space   Gather     /     R   Chord\n\nE   Open bridge or ring beacon\n\nTab   Workshop     /     M   Toggle sound",18);
            }
            if (g.Encore && Button(new Rect(x-150,y+240,300,53),"Leave encore"))
            {
                g=Garden.Load(g.Save());
                SetMode(ScreenMode.Finish);
            }
            if (Button(new Rect(x-150,y+150,300,53),"Return to meadow")) SetMode(ScreenMode.Play);
        }
    }
}

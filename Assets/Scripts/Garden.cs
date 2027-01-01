using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;

namespace Cloudbell
{
    public sealed class Bloom
    {
        public readonly float X, Z;
        public readonly int Island;
        public bool Picked, Frozen;

        public Bloom(float x, float z, int island)
        {
            X = x;
            Z = z;
            Island = island;
        }
    }

    // Pure simulation shared with the browser player. Distances are in metres.
    public sealed class Garden
    {
        public static readonly string[] Regions = { "Rosewind Skies", "The Pearl Coast", "Amber Hills", "The Glass North", "Midnight Garden" };
        public static readonly string[] Islands = {
            "Rosewind", "Bluehaven", "Sunspire",
            "Tideglass", "Kelpwick", "Pearlbay",
            "Emberfall", "Cinderkiln", "Honeycomb",
            "Frostvale", "Glacier", "Polarbell",
            "Moonwake", "Stardust", "Dawnheart"
        };
        public static readonly string[] Forecast = {
            "Clear the meadow to earn a bridge key. Sell at the striped stall.",
            "Follow the gold notes after clearing each spiral to finish its song.",
            "Keep a streak of 8 bells to double your sweep in the ember fields.",
            "Strike crystal blooms twice or break the ice with a chord.",
            "Chords reach the whole meadow. Catch the drifting notes."
        };
        public static readonly string[] Flowers = { "coral", "azure", "honey" };
        public static readonly string[] Tools = { "fork", "fan", "horn", "lyre" };
        public static readonly int[] Centers = { 0, -26, 26 };
        public readonly List<Bloom> Field = new List<Bloom>();
        public readonly int[] Left = new int[3], Total = new int[3];
        public readonly bool[] Open = { true, false, false };
        public readonly int[] Levels = new int[4];
        public readonly List<int> Harvest = new List<int>();
        public readonly List<int> Thawed = new List<int>();
        public readonly List<string> Sounds = new List<string>();
        public float X, Z = -6.6f, Yaw, Pitch = 9, BeeX, BeeZ;
        public int Coins, Bag, Value, Charge;
        public bool Won, Dirty;
        public string Message = "";
        public readonly int Chapter;
        public readonly int[] Notes = new int[3];
        public readonly int[] BestLoops = new int[5];
        public bool Encore { get; private set; }
        public readonly List<int> Echoes = new List<int>();
        public int LoopLength => (int)Math.Ceiling(Stride);
        public int GoldLimit => new[] { 27, 30, 32, 34, 36 }[Chapter];
        public string Medal => BestLoops[Chapter]==0 ? "No medal yet" :
            (BestLoops[Chapter]<=GoldLimit ? "Gold" : BestLoops[Chapter]<=GoldLimit*1.3f ? "Silver" : "Bronze")
            +"   ·   "+BestLoops[Chapter]+" m";
        public string LoopScore => "Encore   ·   "+LoopLength+" m   /   Gold "+GoldLimit+" m";
        float EchoAngle(int i) => (i+1)*2*(float)Math.PI/(Chapter+4);
        float EchoRadius(int i) => 5.15f + .85f*(float)Math.Sin(i*2.4f+Chapter);
        public float EchoX(int i) => EchoRadius(i)*(float)Math.Sin(EchoAngle(i));
        public float EchoZ(int i) => EchoRadius(i)*(float)Math.Cos(EchoAngle(i));
        public int Streak, Record, ReachGifts, BagGifts;
        public float StreakTime, Stride;
        public int Capacity => 10 + Levels[1] * 10 + BagGifts * 12;
        public float Reach => 3.95f + Levels[0]*.75f + ReachGifts*.55f;
        public int Target => Encore || Won || Bag == Capacity || Left[Island] == 0 ? -1 :
            FindTarget((float)Math.Sin(Yaw*Rad), (float)Math.Cos(Yaw*Rad), false);
        public int NoteCount => Chapter == 0 ? 0 : Chapter + 2;
        public bool Complete(int island) => Left[island] == 0 && Notes[island] == NoteCount;
        public bool Song => Left[Island] == 0 && !Complete(Island);
        public int SongStep => Notes[Island] + 1;
        public string Region => Regions[Chapter];
        public string Home => Islands[Chapter*3];
        public string IslandName(int index) => Islands[Chapter*3+index];
        public bool Finale => Chapter == Regions.Length-1;
        public string NextRegion => Finale ? "" : Regions[Chapter+1];
        public int Multiplier => 1 + Math.Min(3, Streak/10);
        public int Cleared => (Complete(0)?1:0) + (Complete(1)?1:0) + (Complete(2)?1:0);
        public string Status => Encore ? Echoes.Count+" notes left" :
            Song ? "Note "+SongStep+" / "+NoteCount : Remaining+" bells    ·    "+Keys+" keys";
        public string Voyage => "Voyage "+(Chapter+1)+" / "+Regions.Length+"    ·    "+Region;
        public string Journal => string.Join("   /   ",Enumerable.Range(0,3).Select(i =>
            IslandName(i)+" "+(Complete(i)?"✓":Open[i]?Left[i]+" left":"locked")));
        public float NoteX => Centers[Island] + 5.25f*(float)Math.Sin(NoteAngle);
        public float NoteZ => 5.25f*(float)Math.Cos(NoteAngle);
        float NoteAngle => Rad * (135 + 137.5f*Notes[Island] + Island*50 + (Chapter==4 ? songClock*16 : 0));
        public int Island => X < -13 ? 1 : X > 13 ? 2 : 0;
        public int Remaining => Left[0] + Left[1] + Left[2];
        public bool Ready => Cleared == 3 && Bag == 0;
        public float MillX => Centers[Island] - 4.5f;
        public const float MillZ = -6.7f;
        public float MillDistance => Distance(X - MillX, Z - MillZ);
        public int Keys => Math.Min(2,Cleared) - (Open[1]?1:0) - (Open[2]?1:0);
        public string Progress => IslandName(Island) + "   " + (Total[Island] - Left[Island]) + " / " + Total[Island];
        public string Bonus => (Left[0] == 0 ? "Double yield   " : "") +
                               (Left[1] == 0 ? "Tailwind   " : "") + (Left[2] == 0 ? "Quickpluck" : "");
        private float cooldown, messageTime, beeTime, songClock, walkSide, walkForward;
        private int beeTarget = -1;
        private const float Rad = (float)Math.PI / 180;
        private static readonly int[][] Prices = {
            new[] { 24, 190, 8200 }, new[] { 14, 85, 370, 1850, 7200, 16200, 23500 },
            new[] { 32, 230, 3200, 14300 }, new[] { 58, 240, 1250, 5200, 13500, 27000 }
        };

        public Garden(int chapter=0)
        {
            Chapter = chapter;
            var random = new Random(379+chapter);
            for (int island = 0; island < 3; island++)
            {
                int rows = 8 + island * 2 + chapter * 2;
                int cols = rows + 1;
                float spacing = chapter==0 ? 1f - island * .09f : 8.6f / cols;
                for (int row = 0; row < rows; row++)
                for (int col = 0; col < cols; col++)
                {
                    float x = Centers[island] + (col - (cols - 1) * .5f) * spacing;
                    float z = (row - (rows - 1) * .5f) * spacing;
                    if (chapter > 0)
                    {
                        int index = row*cols + col;
                        double angle = index*2.399963 + island;
                        double radius = 5.45*Math.Sqrt((index+.5)/(rows*cols));
                        if (chapter==2) radius *= .88+.14*Math.Cos(5*angle);
                        if (chapter==3) radius = .65 + Math.Round(radius*1.6)*.57;
                        if (chapter==4) angle = 2*Math.PI*col/cols + row*.18;
                        x = Centers[island] + (float)(radius*Math.Sin(angle));
                        z = (float)(radius*Math.Cos(angle));
                    }
                    float jitter = chapter == 0 ? .35f : .1f;
                    Field.Add(new Bloom(x + (float)random.NextDouble()*jitter-jitter/2,
                                        z + (float)random.NextDouble()*jitter-jitter/2, island)
                        { Frozen = chapter>=3 && Field.Count%(chapter==3?4:3)==0 });
                }
                Total[island] = Left[island] = rows * cols;
            }
        }

        public Garden Sail(bool reach)
        {
            if (!Won) return this;
            if (Finale) return new Garden { Dirty=true };
            var next = new Garden(Chapter+1) {
                Coins=Coins, Record=Record, ReachGifts=ReachGifts+(reach?1:0),
                BagGifts=BagGifts+(reach?0:1), Dirty=true
            };
            Array.Copy(Levels,next.Levels,Levels.Length);
            Array.Copy(BestLoops,next.BestLoops,BestLoops.Length);
            return next;
        }

        // Encores always restart at the same point. Only completed loops affect the save.
        public void StartEncore()
        {
            if (!Won) return;
            Won=false;
            Encore=true;
            X=0; Z=5.2f; Yaw=180; Pitch=8;
            Stride=0; Streak=0;
            Message="";
            Echoes.Clear();
            for (int i=0;i<Chapter+3;i++) Echoes.Add(i);
        }

        void RunEncore(bool use)
        {
            for (int i=Echoes.Count-1;i>=0;i--)
            {
                int id=Echoes[i];
                if (Distance(X-EchoX(id),Z-EchoZ(id))>1.05f) continue;
                Sounds.Add("note"+(id%6+1));
                Echoes.RemoveAt(i);
            }
            if (!use || Echoes.Count>0 || Distance(X,Z-5.2f)>1.35f) return;
            if (BestLoops[Chapter]==0 || LoopLength<BestLoops[Chapter]) BestLoops[Chapter]=LoopLength;
            Won=true;
            Encore=false;
            Notify("Encore   ·   "+LoopLength+" m", "cleared");
        }

        public int Cost(int slot) => Levels[slot] == Prices[slot].Length ? 0 : Prices[slot][Levels[slot]];
        public string Offer(int slot)
        {
            switch (slot)
            {
                case 0: return Levels[0] == 0 ? "Wind fan  /  sweep 3 blooms" :
                    Levels[0] == 1 ? "Echo horn  /  sweep 7 blooms" : "Sky lyre  /  sweep 12 blooms";
                case 1: return "Satchel  /  carry 10 more";
                case 2: return "Wind boots  /  move 25% faster";
                default: return Levels[3] == 0 ? "Brass bee  /  harvest and sell" : "Brass bee  /  faster gathering";
            }
        }

        public void Buy(int slot)
        {
            int price = Cost(slot);
            if (Won || price == 0 || Coins < price) return;
            Coins -= price;
            if (slot == 3 && Levels[slot] == 0)
            {
                BeeX = X;
                BeeZ = Z;
            }
            Levels[slot]++;
            Sounds.Add("upgrade");
            Dirty = true;
        }

        static float Distance(float x, float z) => (float)Math.Sqrt(x*x + z*z);
        static float Clamp(float v, float low, float high) => Math.Min(high, Math.Max(low, v));

        static readonly float[] TreeX = {-8,-5,5.7f,8.5f,7,3,-8};
        static readonly float[] TreeZ = {4.4f,7.7f,7,3.2f,-5.3f,-8.5f,-3.8f};

        bool Walkable(float x, float z)
        {
            int island = x < -13 ? 1 : x > 13 ? 2 : 0;
            float local = x - Centers[island];
            if (Math.Abs(z) < 1.25 && Math.Abs(x) >= 9 && Math.Abs(x) <= 17)
                return Open[x < 0 ? 1 : 2];
            if (!Open[island] || Distance(local, z) > 9.8) return false;
            if (Distance(local + 4.5f, z - MillZ) < 1.68 || Distance(local,z - 7.8f) < (island == 0 ? 1.5f : 2.2f))
                return false;
            if (local*local+z*z > 49)
                for (int i=0; i<TreeX.Length; i++)
                    if (Distance(local-TreeX[i],z-TreeZ[i]) < .55f) return false;
            return true;
        }

        void Notify(string text, string sound)
        {
            Message = text;
            messageTime = 2.6f;
            Sounds.Add(sound);
            Dirty = true;
        }

        public void StopMoving() => walkSide = walkForward = 0;

        public void Tick(float dt, float side, float forward, float lookX, float lookY, bool holding, bool use,
                         bool burst, bool sprint=false)
        {
            if (Won) return;
            Thawed.Clear();
            dt = Clamp(dt, 0, .1f);
            if ((StreakTime-=dt)<=0) Streak=0;
            if ((messageTime -= dt) <= 0) Message = "";
            cooldown -= dt;
            Yaw = (Yaw + lookX) % 360;
            Pitch = Clamp(Pitch + lookY, -70, 84);
            float dx = (float)Math.Sin(Yaw * Rad);
            float dz = (float)Math.Cos(Yaw * Rad);
            float intensity = (sprint ? 1.45f : 1) / Math.Max(1, Distance(side,forward));
            float response = 1-(float)Math.Exp(-dt*(side==0 && forward==0 ? 36 : 24));
            walkSide += (side*intensity-walkSide)*response;
            walkForward += (forward*intensity-walkForward)*response;
            float step = dt * (4.8f + 1.2f * Levels[2] + (Left[1] == 0 ? 1.8f : 0));
            float nx = X + (dx*walkForward + dz*walkSide)*step;
            float nz = Z + (dz*walkForward - dx*walkSide)*step;
            float oldX=X, oldZ=Z;
            if (Walkable(nx,Z)) X = nx;
            if (Walkable(X,nz)) Z = nz;
            Stride += Distance(X-oldX,Z-oldZ);
            if (Encore)
            {
                RunEncore(use);
                return;
            }

            if (Song)
            {
                songClock+=dt;
                if (Distance(X-NoteX,Z-NoteZ)<1.55f)
                {
                    Notes[Island]++;
                    Coins+=Chapter*25;
                    Sounds.Add("note"+Notes[Island]);
                    Dirty=true;
                    if (Complete(Island))
                        Notify(IslandName(Island)+" sings"+(Cleared<3?"    +1 key":""),"cleared");
                }
            }

            if (Bag > 0 && MillDistance < 3.15f)
            {
                Coins += Value;
                Notify("Sold " + Bag + " bells    +" + Value + " coins", "sell");
                Bag = Value = 0;
            }
            int gate = X < 0 ? 1 : 2;
            if (use && AtGate && !Open[gate] && Keys > 0)
            {
                Open[gate] = true;
                Notify(IslandName(gate) + " bridge opened", "opened");
            }
            if (use && Ready && Distance(X,Z - 7.8f) < 3.7f)
            {
                Won = true;
                Notify("The skies sing again", "win");
                return;
            }
            if (burst && Charge == 10 && Bag < Capacity && Sweep(dx,dz,true))
                Charge = 0;
            else if (holding && cooldown <= 0 && Bag < Capacity)
                Sweep(dx,dz,false);
            if (Levels[3] > 0) Fly(dt);
        }

        int FindTarget(float dx, float dz, bool chord)
        {
            float reach = Reach;
            float aim = Clamp(.94f / (float)Math.Tan(Math.Max(1,Pitch)*Rad), .2f, reach);
            float radius = chord ? (Chapter==4 ? 18 : 6) : reach;
            int target = -1;
            float best = float.MaxValue;
            for (int j = 0; j < Field.Count; j++)
            {
                Bloom b = Field[j];
                if (b.Picked || b.Island != Island || (Thawed.Count>0 && Thawed.Contains(j))) continue;
                float x = b.X-X, z = b.Z-Z;
                float range = x*x + z*z;
                if (range > radius*radius) continue;
                float along = x*dx + z*dz;
                float across = Math.Abs(x*dz - z*dx);
                if (!chord && range > 1.05f && (along < -.22f || across > .84f + Levels[0]*.68f + .14f*along))
                    continue;
                float score = chord ? range : across*1.45f + Math.Abs(aim-along);
                if (score >= best) continue;
                target = j;
                best = score;
            }
            return target;
        }

        bool Sweep(float dx, float dz, bool chord)
        {
            int tool = Levels[0];
            int count = tool == 0 ? 1 : tool == 1 ? 3 : tool == 2 ? 7 : 12;
            if (Chapter==2 && Streak>=8) count*=2;
            if (chord) count=10+Chapter*4;
            int before = Bag;
            for (int i = 0; i < count && Bag < Capacity; i++)
            {
                int target = FindTarget(dx,dz,chord);
                if (target < 0) break;
                if (Field[target].Frozen && !chord)
                {
                    Field[target].Frozen=false;
                    Thawed.Add(target);
                    Dirty=true;
                }
                else Pick(target,false);
            }
            if (Thawed.Count>0) Sounds.Add("ice");
            if (before == Bag && Thawed.Count==0) return false;
            if (!chord) Charge = Math.Min(10, Charge + Bag - before);
            cooldown = (Left[2] == 0 ? .19f : .245f) - .032f * tool;
            if (before != Bag) Sounds.Add(chord ? "chord" : "pluck"+(Streak%5));
            if (Bag == Capacity) Sounds.Add("full");
            return true;
        }

        void Pick(int id, bool auto)
        {
            Bloom b = Field[id];
            b.Picked = true;
            Harvest.Add(id);
            Dirty = true;
            int worth = (2 + b.Island + Chapter*2) * (Left[0] == 0 ? 2 : 1);
            if (auto) Coins += worth;
            else
            {
                Bag++;
                Streak++;
                StreakTime=3.5f;
                Record=Math.Max(Record,Streak);
                Value += worth*Multiplier;
            }
            if (--Left[b.Island] == 0)
            {
                string bonus = new[] { "Double yield", "Tailwind", "Quickpluck" }[b.Island];
                Notify(bonus + (NoteCount>0 ? "   ·   Follow the gold notes" : Remaining>0?"   +1 key":""), "cleared");
            }
        }

        void Fly(float dt)
        {
            if ((beeTime -= dt) > 0) return;
            if (beeTarget < 0 || Field[beeTarget].Picked)
            {
                beeTarget = -1;
                float best = float.MaxValue;
                for (int i=0; i<Field.Count; i++)
                {
                    var b = Field[i];
                    if (b.Picked || !Open[b.Island]) continue;
                    float distance = Distance(b.X - BeeX, b.Z - BeeZ);
                    if (distance >= best) continue;
                    beeTarget = i;
                    best = distance;
                }
                if (beeTarget < 0) return;
            }
            Bloom goal = Field[beeTarget];
            float x = goal.X - BeeX, z = goal.Z - BeeZ;
            float travel = dt*(3 + Levels[3]*2);
            float range = Distance(x,z);
            if (range <= travel)
            {
                BeeX = goal.X;
                BeeZ = goal.Z;
                Pick(beeTarget,true);
                beeTime = 1.6f / Levels[3];
                beeTarget = -1;
            }
            else
            {
                BeeX += x/range * travel;
                BeeZ += z/range * travel;
            }
        }

        bool AtGate => Math.Abs(X) > 6 && Math.Abs(X) < 10 && Math.Abs(Z) < 3;
        public (string Name, float X, float Z) Destination
        {
            get
            {
                float x = MillX, z = MillZ;
                string name = "Stall";
                if (Encore)
                {
                    name = Echoes.Count==0 ? "Beacon" : "Echo";
                    x=0; z=5.2f;
                    float best=float.MaxValue;
                    foreach (int id in Echoes)
                    {
                        float range=Distance(X-EchoX(id),Z-EchoZ(id));
                        if (range>=best) continue;
                        best=range;
                        x=EchoX(id); z=EchoZ(id);
                    }
                }
                else if (Song)
                {
                    name = "Note";
                    x = NoteX;
                    z = NoteZ;
                }
                else if (Ready && Island == 0)
                {
                    name = "Beacon";
                    x = 0;
                    z = 7.8f;
                }
                else if (Left[Island] == 0 && Bag == 0)
                {
                    int side = Island == 1 ? -1 : Island == 2 ? 1 : Complete(1) || (Open[2] && !Complete(2)) ? 1 : -1;
                    x = side * (Island == 0 ? 16 : 10);
                    z = 0;
                    name = "Bridge";
                }
                else if (Bag < Capacity && Left[Island] > 0)
                {
                    int target = Target;
                    if (target>=0) return ("Bloom", Field[target].X, Field[target].Z);
                    float nearest = float.MaxValue;
                    foreach (var b in Field)
                    {
                        if (b.Island != Island || b.Picked) continue;
                        float d = Distance(b.X-X,b.Z-Z);
                        if (d >= nearest) continue;
                        nearest = d;
                        x = b.X;
                        z = b.Z;
                    }
                    name = "Bloom";
                }
                return (name, x, z);
            }
        }
        public string Compass
        {
            get
            {
                var (name, x, z) = Destination;
                float turn = (float)Math.Atan2(x-X,z-Z)/Rad - Yaw;
                turn = (turn + 900) % 360 - 180;
                string distance = name + "  " + Math.Round(Distance(x-X,z-Z)) + " m";
                if (Math.Abs(turn)<24) return distance;
                return turn < 0 ? "<   " + distance : distance + "   >";
            }
        }
        public string Hint
        {
            get
            {
                if (Encore)
                {
                    if (Echoes.Count>0) return "Collect all echoes in the shortest distance";
                    return Distance(X,Z-5.2f)>1.35f ? "Return to the beacon" : "E   Finish the encore";
                }
                if (Song) return "Walk through the gold note   "+SongStep+" / "+NoteCount;
                if (Ready && Island != 0) return "Cross back to "+Home;
                if (Ready) return Distance(X,Z-7.8f)<3.7f ? "E   Ring the weather beacon" : "Return to the beacon on "+Home;
                if (Bag == Capacity || (Left[Island] == 0 && Bag > 0)) return "Walk to the striped stall to sell";
                int gate = X < 0 ? 1 : 2;
                if (AtGate && !Open[gate]) return Keys > 0 ? "E   Unlock " + IslandName(gate) : "Finish a meadow to earn a key";
                if (Left[Island] == 0) return Island != 0 ? "Cross back to "+Home : Keys > 0 ? "Take a key to a locked bridge" : "Cross the open bridge";
                return Charge == 10 ? "R   Release a "+(10+Chapter*4)+"-bell chord" : "Hold click or Space to gather";
            }
        }

        public string TouchHint => Hint.Replace("E   ", "Use   ").Replace("R   ", "Chord   ")
            .Replace("Hold click or Space to gather", "Hold Gather near the blooms");

        public string Save()
        {
            var state = new[] {Coins,Bag,Value,Charge,Open[1]?1:0,Open[2]?1:0,Won||Encore?1:0}.Concat(Levels)
                .Concat(new[]{Chapter,Record,ReachGifts,BagGifts}).Concat(Notes).Concat(BestLoops);
            if (!Won && !Encore)
                state = state.Concat(new[]{(int)Math.Round((X+40)*1000),(int)Math.Round((Z+10)*1000),
                    (int)Math.Round(((Yaw+360)%360)*100)%36000,(int)Math.Round((Pitch+90)*100)});
            return string.Join(",",state) + ":" + new string(Field.Select(b => b.Picked ? '1' : b.Frozen ? '2' : '0').ToArray());
        }

        public static Garden Load(string save)
        {
            if (string.IsNullOrEmpty(save)) return new Garden();
            var parts = save.Split(':');
            if (parts.Length != 2) return new Garden();
            var values = parts[0].Split(',');
            int[] n = new int[27];
            // The original three-island release has eleven fields.
            if (values.Length != 11 && values.Length != 18 && values.Length != 23 && values.Length != n.Length) return new Garden();
            for (int i=0; i<values.Length; i++)
                if (!int.TryParse(values[i],NumberStyles.None,CultureInfo.InvariantCulture,out n[i])) return new Garden();
            if (n[11]>=Regions.Length || n[13]>n[11] || n[14]!=n[11]-n[13]) return new Garden();
            var g = new Garden(n[11]);
            if (parts[1].Length!=g.Field.Count || n[3]>10 || n[4]>1 || n[5]>1 || n[6]>1) return new Garden();
            for (int i=0; i<4; i++)
                if (n[i+7] > Prices[i].Length) return new Garden();
            Array.Copy(n,7,g.Levels,0,4);
            g.Record=n[12]; g.ReachGifts=n[13]; g.BagGifts=n[14];
            Array.Copy(n,15,g.Notes,0,3);
            Array.Copy(n,18,g.BestLoops,0,5);
            if (g.Notes.Any(v=>v>g.NoteCount) || n[1]>g.Capacity) return new Garden();
            g.Coins=n[0]; g.Bag=n[1]; g.Value=n[2]; g.Charge=n[3];
            g.Open[1]=n[4]==1; g.Open[2]=n[5]==1; g.Won=n[6]==1;
            for (int i=0; i<g.Field.Count; i++)
            {
                if (parts[1][i]=='0')
                {
                    g.Field[i].Frozen=false;
                    continue;
                }
                if (parts[1][i]=='2' && g.Field[i].Frozen) continue;
                if (parts[1][i]!='1') return new Garden();
                if (!g.Open[g.Field[i].Island]) return new Garden();
                g.Field[i].Picked = true;
                g.Left[g.Field[i].Island]--;
            }
            if (g.Keys<0 || (g.Won && !g.Ready)) return new Garden();
            if (values.Length==n.Length && !g.Won)
            {
                float x=n[23]/1000f-40, z=n[24]/1000f-10;
                if (g.Walkable(x,z) && n[25]<36000 && n[26]>=2000 && n[26]<=17400)
                {
                    g.X=x; g.Z=z; g.Yaw=n[25]/100f; g.Pitch=n[26]/100f-90;
                }
            }
            g.BeeX=g.X; g.BeeZ=g.Z;
            return g;
        }
    }
}

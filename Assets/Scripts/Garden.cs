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
        public bool Picked;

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
        public static readonly string[] Islands = { "Rosewind", "Bluehaven", "Sunspire" };
        public static readonly string[] Flowers = { "coral", "azure", "honey" };
        public static readonly string[] Tools = { "fork", "fan", "horn" };
        public static readonly int[] Centers = { 0, -26, 26 };
        public readonly List<Bloom> Field = new List<Bloom>();
        public readonly int[] Left = new int[3], Total = new int[3];
        public readonly bool[] Open = { true, false, false };
        public readonly int[] Levels = new int[4];
        public readonly List<int> Harvest = new List<int>();
        public readonly List<string> Sounds = new List<string>();
        public float X, Z = -6.6f, Yaw, Pitch = 15, BeeX, BeeZ;
        public int Coins, Bag, Value, Charge;
        public bool Won, Dirty;
        public string Message = "";
        public int Capacity => 10 + Levels[1] * 10;
        public int Island => X < -13 ? 1 : X > 13 ? 2 : 0;
        public int Remaining => Left[0] + Left[1] + Left[2];
        public bool Ready => Remaining == 0 && Bag == 0;
        public float MillX => Centers[Island] - 4.5f;
        public const float MillZ = -6.7f;
        public float MillDistance => Distance(X - MillX, Z - MillZ);
        public int Keys => Math.Min(2,Left.Count(n => n == 0)) - Open.Count(o => o) + 1;
        public string Progress => Islands[Island] + "   " + (Total[Island] - Left[Island]) + " / " + Total[Island];
        public string Bonus => (Left[0] == 0 ? "Double yield   " : "") +
                               (Left[1] == 0 ? "Tailwind   " : "") + (Left[2] == 0 ? "Quickpluck" : "");
        private float cooldown, messageTime, beeTime;
        private int beeTarget = -1;
        private const float Rad = (float)Math.PI / 180;
        private static readonly int[][] Prices = {
            new[] { 24, 150 }, new[] { 14, 70, 225 }, new[] { 32, 110 }, new[] { 58, 180, 360 }
        };

        public Garden()
        {
            var random = new Random(379);
            for (int island = 0; island < 3; island++)
            {
                int rows = 8 + island * 2;
                int cols = 9 + island * 2;
                float spacing = 1f - island * .09f;
                for (int row = 0; row < rows; row++)
                for (int col = 0; col < cols; col++)
                {
                    float x = Centers[island] + (col - (cols - 1) * .5f) * spacing;
                    float z = (row - (rows - 1) * .5f) * spacing;
                    Field.Add(new Bloom(x + (float)random.NextDouble() * .35f - .175f,
                                        z + (float)random.NextDouble() * .35f - .175f, island));
                }
                Total[island] = Left[island] = rows * cols;
            }
        }

        public int Cost(int slot) => Levels[slot] == Prices[slot].Length ? 0 : Prices[slot][Levels[slot]];
        public string Offer(int slot)
        {
            switch (slot)
            {
                case 0: return Levels[0] == 0 ? "Wind fan  /  sweep 3 blooms" : "Echo horn  /  sweep 7 blooms";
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

        bool Walkable(float x, float z)
        {
            int island = x < -13 ? 1 : x > 13 ? 2 : 0;
            float local = x - Centers[island];
            if (Math.Abs(z) < 1.25 && Math.Abs(x) >= 9 && Math.Abs(x) <= 17)
                return Open[x < 0 ? 1 : 2];
            if (!Open[island] || Distance(local, z) > 9.8) return false;
            if (Distance(local + 4.5f, z - MillZ) < 1.68 || Distance(local,z - 7.8f) < (island == 0 ? 1.5f : 2.2f))
                return false;
            return true;
        }

        void Notify(string text, string sound)
        {
            Message = text;
            messageTime = 2.6f;
            Sounds.Add(sound);
            Dirty = true;
        }

        public void Tick(float dt, float side, float forward, float lookX, float lookY, bool holding, bool use, bool burst)
        {
            if (Won) return;
            dt = Clamp(dt, 0, .1f);
            if ((messageTime -= dt) <= 0) Message = "";
            cooldown -= dt;
            Yaw = (Yaw + lookX) % 360;
            Pitch = Clamp(Pitch + lookY, -70, 84);
            float dx = (float)Math.Sin(Yaw * Rad);
            float dz = (float)Math.Cos(Yaw * Rad);
            float step = dt * (4.8f + 1.2f * Levels[2] + (Left[1] == 0 ? 1.8f : 0)) / Math.Max(1, Distance(side,forward));
            float nx = X + (dx*forward + dz*side)*step;
            float nz = Z + (dz*forward - dx*side)*step;
            if (Walkable(nx,Z)) X = nx;
            if (Walkable(X,nz)) Z = nz;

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
                Notify(Islands[gate] + " bridge opened", "opened");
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

        // A charged chord gathers a full circle. Normal sweeps prioritize the sight line.
        bool Sweep(float dx, float dz, bool chord)
        {
            int tool = Levels[0];
            float reach = 3.6f + tool;
            float aim = Clamp(.94f / (float)Math.Tan(Math.Max(1,Pitch)*Rad), .2f, reach);
            int count = chord ? 10 : tool == 0 ? 1 : tool == 1 ? 3 : 7;
            int before = Bag;
            for (int i = 0; i < count && Bag < Capacity; i++)
            {
                int target = -1;
                float best = float.MaxValue;
                for (int j = 0; j < Field.Count; j++)
                {
                    Bloom b = Field[j];
                    if (b.Picked || b.Island != Island) continue;
                    float x = b.X-X, z = b.Z-Z;
                    float along = x*dx + z*dz;
                    float across = Math.Abs(x*dz - z*dx);
                    float range = Distance(x,z);
                    if (chord ? range > 6 : range > reach || along < -.2f || across > .69f + tool*.68f + .09f*along)
                        continue;
                    float score = chord ? range : across*1.45f + Math.Abs(aim-along);
                    if (score >= best) continue;
                    target = j;
                    best = score;
                }
                if (target < 0) break;
                Pick(target,false);
            }
            if (before == Bag) return false;
            if (!chord) Charge = Math.Min(10, Charge + Bag - before);
            cooldown = (Left[2] == 0 ? .19f : .3f) - .04f * tool;
            Sounds.Add(chord ? "opened" : "pluck");
            if (Bag == Capacity) Sounds.Add("full");
            return true;
        }

        void Pick(int id, bool auto)
        {
            Bloom b = Field[id];
            b.Picked = true;
            Harvest.Add(id);
            Dirty = true;
            int worth = (2 + b.Island) * (Left[0] == 0 ? 2 : 1);
            if (auto) Coins += worth;
            else
            {
                Bag++;
                Value += worth;
            }
            if (--Left[b.Island] == 0)
            {
                string bonus = new[] { "Double yield", "Tailwind", "Quickpluck" }[b.Island];
                Notify(bonus + " unlocked" + (Remaining > 0 ? "   +1 key" : ""), "cleared");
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
        public string Compass
        {
            get
            {
                float x = MillX, z = MillZ;
                string name = "Stall";
                if (Ready && Island == 0)
                {
                    name = "Beacon";
                    x = 0;
                    z = 7.8f;
                }
                else if (Left[Island] == 0 && Bag == 0)
                {
                    int side = Island == 1 ? -1 : Island == 2 ? 1 : Left[1] == 0 || (Open[2] && Left[2] > 0) ? 1 : -1;
                    x = side * (Island == 0 ? 16 : 10);
                    z = 0;
                    name = "Bridge";
                }
                else if (Bag < Capacity && Left[Island] > 0)
                {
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
                if (Ready && Island != 0) return "Cross back to Rosewind";
                if (Ready) return Distance(X,Z-7.8f)<3.7f ? "E   Ring the weather beacon" : "Return to the beacon on Rosewind";
                if (Bag == Capacity || (Left[Island] == 0 && Bag > 0)) return "Walk to the striped stall to sell";
                int gate = X < 0 ? 1 : 2;
                if (AtGate && !Open[gate]) return Keys > 0 ? "E   Unlock " + Islands[gate] : "Clear a meadow to earn a key";
                if (Left[Island] == 0) return Island != 0 ? "Cross back to Rosewind" : Keys > 0 ? "Take a key to a locked bridge" : "Cross the open bridge";
                return Charge == 10 ? "R   Release a 10-bell chord" : "Hold click or Space to gather";
            }
        }

        public string TouchHint => Hint.Replace("E   ", "Use   ").Replace("R   ", "Chord   ")
            .Replace("Hold click or Space to gather", "Hold Gather near the blooms");

        public string Save()
        {
            var state = new[] {Coins,Bag,Value,Charge,Open[1]?1:0,Open[2]?1:0,Won?1:0}.Concat(Levels);
            return string.Join(",",state) + ":" + new string(Field.Select(b => b.Picked ? '1' : '0').ToArray());
        }

        public static Garden Load(string save)
        {
            var g = new Garden();
            if (string.IsNullOrEmpty(save)) return g;
            var parts = save.Split(':');
            if (parts.Length != 2 || parts[1].Length != g.Field.Count) return g;
            var values = parts[0].Split(',');
            int[] n = new int[11];
            if (values.Length != n.Length) return g;
            for (int i=0; i<n.Length; i++)
                if (!int.TryParse(values[i],NumberStyles.None,CultureInfo.InvariantCulture,out n[i])) return g;
            for (int i=0; i<4; i++)
                if (n[i+7] > Prices[i].Length) return g;
            Array.Copy(n,7,g.Levels,0,4);
            g.Coins=n[0]; g.Bag=n[1]; g.Value=n[2]; g.Charge=n[3];
            g.Open[1]=n[4]==1; g.Open[2]=n[5]==1; g.Won=n[6]==1;
            for (int i=0; i<g.Field.Count; i++)
            {
                if (parts[1][i]!='1') continue;
                g.Field[i].Picked = true;
                g.Left[g.Field[i].Island]--;
            }
            return g;
        }
    }
}

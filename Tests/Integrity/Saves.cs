using Cloudbell;

internal static partial class Program
{
    // Handwritten wire fixtures keep the decoder checks independent of Garden.Save.
    // The original map had 72 + 110 + 156 blooms, the second voyage 110 + 156 + 210.
    const string Original = "36,2,4,2,0,0,0,1,1,0,0";
    const string Voyage = "2531,0,0,7,0,0,0,1,1,1,0,1,17,0,1,1,0,0";
    const string Medals = Voyage + ",31,0,0,0,0";
    const string Pose = Medals + ",41250,7500,31525,10350";
    static readonly string Rosewind = new string('1', 39) + new string('0', 299);
    static readonly string Tideglass = new string('1', 110) + new string('0', 366);

    static void CheckFixture(int width)
    {
        string header = width switch
        {
            11 => Original,
            18 => Voyage,
            23 => Medals,
            27 => Pose,
            _ => throw new ArgumentOutOfRangeException(nameof(width))
        };
        string field = width == 11 ? Rosewind : Tideglass;
        Garden game = Garden.Load(header + ":" + field);
        var parts = game.Save().Split(':');
        Check(parts[0].Split(',').Length == 27, "active save did not migrate to 27 fields");
        Check((parts[0] + ",").StartsWith(header + ",", StringComparison.Ordinal),
            $"progress changed to {parts[0]}");
        Check(parts[1] == field && game.Remaining == field.Count(c => c == '0'), "lost picked blooms");
        Check(game.BestLoops[0] == (width >= 23 ? 31 : 0), "incorrect medal migration");
        if (width == 11)
        {
            Check(game.Chapter == 0 && game.Bag == 2 && game.Value == 4 && game.Left[0] == 33,
                "lost original bag or island state");
            Check(game.ReachGifts + game.BagGifts == 0, "unexpected gifts");
        }
        else
        {
            Check(game.Chapter == 1 && game.BagGifts == 1 && game.Record == 17,
                "lost chapter, gift or record");
            Check(game.Song && game.Notes[0] == 1 && game.Keys == 0, "lost partial song");
        }
        if (width == 27)
            Check(game.X == 1.25f && game.Z == -2.5f && game.Yaw == 315.25f && game.Pitch == 13.5f,
                "incorrect pose decoding");
        for (int i = 0; i < 50; i++) game = RoundTrip(game, $"migration cycle {i}");
    }

    static string ReplaceField(string header, int index, string value)
    {
        var values = header.Split(',');
        values[index] = value;
        return string.Join(",", values);
    }

    static void MalformedSaves()
    {
        string valid = Pose + ":" + Tideglass;
        string fresh = new Garden().Save();
        void Reject(string data, string name) =>
            Check(Garden.Load(data).Save() == fresh, $"accepted {name}");

        Reject(null, "null");
        Reject("", "empty");
        Reject(valid + ":extra", "extra section");
        Reject(Pose + ",0:" + Tideglass, "unknown header");
        Reject(valid[..^1], "truncated meadow");
        Reject(valid + "0", "oversized meadow");
        foreach (char marker in "12x")
            Reject(valid[..^1] + marker, $"invalid marker {marker} on a locked, unfrozen island");
        foreach (var (index, value) in new (int, string)[] {
            (0, "-1"), (0, "2147483648"), (1, "99999"), (3, "99999"),
            (4, "1"), (5, "2"), (6, "1"), (7, "99999"), (11, Garden.Regions.Length.ToString()),
            (13, "1"), (15, "99999")
        })
            Reject(ReplaceField(Pose, index, value) + ":" + Tideglass, $"field {index}={value}");
    }

    static void BadPosition()
    {
        foreach (int x in new[] { Garden.Centers[1], Garden.Centers[2], 1000 })
        {
            string header = ReplaceField(Pose, 23, ((x + 40) * 1000).ToString());
            var game = Garden.Load(header + ":" + Tideglass);
            Check(game.Island == 0 && game.Open[game.Island] && game.Coins == 2531 && game.Song,
                $"invalid x={x} lost progress or spawned off the home island");
            RoundTrip(game, $"invalid x={x}");
        }
    }

    static void BrokenWrites()
    {
        string fresh = new Garden().Save();
        foreach (string header in new[] { Original, Voyage, Medals, Pose })
        {
            string saved = header + ":" + (header == Original ? Rosewind : Tideglass);
            for (int cut = 0; cut < saved.Length; cut++)
                Check(Garden.Load(saved[..cut]).Save() == fresh, $"partial state leaked at byte {cut}");
            char[] data = saved.ToCharArray();
            for (int i = header.Length + 1; i < data.Length; i++)
            {
                data[i] = '?';
                Check(Garden.Load(new string(data)).Save() == fresh, $"partial state leaked at byte {i}");
                data[i] = saved[i];
            }
        }
    }

    static void BadCamera()
    {
        // The pose is optional. A damaged angle should be as recoverable as an off-map position.
        string header = ReplaceField(Pose, 25, "NaN");
        Garden game = Garden.Load(header + ":" + Tideglass);
        Check(game.Chapter == 1 && game.Coins == 2531 && game.Song && game.BestLoops[0] == 31,
            $"bad yaw reset chapter {game.Chapter}, coins {game.Coins}");
        RoundTrip(game, "recovered camera");
    }

    static void OverflowSale()
    {
        string header = ReplaceField(Original, 0, int.MaxValue.ToString());
        Garden game = Garden.Load(header + ":" + Rosewind);
        // Rejecting the corrupt balance at load time is also safe.
        if (game.Save() == new Garden().Save()) return;
        Check(game.Bag == 2, "lost the bag on load");
        game.X = game.MillX;
        game.Z = Garden.MillZ + 2;
        Step(game);
        Garden loaded = Garden.Load(game.Save());
        Check(game.Bag == 0 && game.Coins >= 0 && loaded.Remaining == game.Remaining,
            $"sale produced {game.Coins} coins, remaining blooms {game.Remaining} -> {loaded.Remaining} on reload");
        RoundTrip(game, "sale");
    }

    static void SelfFundedBridge()
    {
        // An edited save completes only Bluehaven and spends its own key to unlock it.
        string field = new string('0', 72) + new string('1', 110) + new string('0', 156);
        Garden game = Garden.Load("0,0,0,0,1,0,0,0,0,0,0:" + field);
        Check(!game.Open[1] || game.Complete(0), "opened Bluehaven before clearing Rosewind");
    }

    static void PrematureNotes()
    {
        var game = Garden.Load(ReplaceField(Pose, 16, "1") + ":" + Tideglass);
        Check(game.Notes[1] == 0, "retained song credit on a locked, untouched island");
    }
}

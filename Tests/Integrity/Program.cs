using Cloudbell;

// From the repository root: dotnet run --project Tests/Integrity -c Release
internal static partial class Program
{
    static int passed, failed;

    static int Main()
    {
        foreach (int width in new[] { 11, 18, 23, 27 })
            Run($"load {width}-field save", () => CheckFixture(width));
        Run("invalid headers, flags, lengths and bloom data", MalformedSaves);
        Run("interrupted writes and corrupt bloom masks", BrokenWrites);
        Run("invalid respawn position preserves the voyage", BadPosition);
        Run("corrupted camera metadata preserves the voyage", BadCamera);
        Run("sale at the integer limit cannot erase the save", OverflowSale);
        Run("a locked meadow cannot pay for its own bridge", SelfFundedBridge);
        Run("notes cannot bypass the harvest", PrematureNotes);
        Run("all shop tiers, exact funds and max levels", Shop);
        Run("full bag, repeated chords and exactly one sale", FullBag);
        Run("locked sailing, encore and beacon", LockedActions);
        Run("unfinished encore cannot spend the voyage balance", EncorePurchase);
        Run("west first campaign and deterministic replay", () => ReplayCampaign(1));
        Run("east first campaign and deterministic replay", () => ReplayCampaign(2));
        Run("movement normalization, frame stalls and stop", Movement);
        Run("sprint cannot cross a solid obstacle at low FPS", SprintCollision);
        Run("bridge-edge save restores the last walkable position", EdgeResume);
        Run("recover from infinite yaw", () => InvalidFrame(g => Step(g, lookX: float.PositiveInfinity)));
        Run("recover from NaN pitch", () => InvalidFrame(g => Step(g, lookY: float.NaN)));
        Run("recover from NaN movement", () => InvalidFrame(g => Step(g, side: float.NaN)));
        Run("recover from NaN time", () => InvalidFrame(g => Step(g, dt: float.NaN)));
        for (int chapter = 0; chapter < Garden.Regions.Length; chapter++)
            Run($"50,000 mixed frames in {Garden.Regions[chapter]}", () => Fuzz(chapter));

        Console.WriteLine($"{passed} passed, {failed} failed");
        return failed == 0 ? 0 : 1;
    }

    static void Run(string name, Action test)
    {
        try
        {
            test();
            Console.WriteLine($"PASS  {name}");
            passed++;
        }
        catch (Exception error)
        {
            Console.WriteLine($"FAIL  {name} — {error.Message}");
            if (error.InnerException != null) Console.WriteLine(error.InnerException);
            else if (error is not InvalidOperationException) Console.WriteLine(error.StackTrace);
            failed++;
        }
    }

    static void Check(bool condition, string message)
    {
        if (!condition) throw new InvalidOperationException(message);
    }

    static Garden RoundTrip(Garden game, string context)
    {
        string saved = game.Save();
        Garden loaded = Garden.Load(saved);
        Check(loaded.Save() == saved, $"{context}: save changed after reload");
        Check(game.Left.SequenceEqual(loaded.Left) && game.Keys == loaded.Keys,
            $"{context}: reconstructed harvest or key count differs");
        return loaded;
    }

    // Drain the event queues just as the players do between frames.
    static void Step(Garden game, float side = 0, float forward = 0, float lookX = 0,
        float lookY = 0, bool hold = false, bool use = false, bool burst = false,
        bool sprint = false, float dt = .05f)
    {
        game.Harvest.Clear();
        game.Sounds.Clear();
        game.Thawed.Clear();
        game.Dirty = false;
        game.Tick(dt, side, forward, lookX, lookY, hold, use, burst, sprint);
    }
}

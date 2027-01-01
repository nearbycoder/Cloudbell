using Cloudbell;

internal static partial class Program
{
    static void Movement()
    {
        var straight = new Garden();
        var diagonal = new Garden();
        var extreme = new Garden();
        for (int i = 0; i < 8; i++)
        {
            Step(straight, forward: 1, dt: .1f);
            Step(diagonal, 1, 1, dt: .1f);
            Step(extreme, forward: 100, dt: float.MaxValue);
        }
        Check(straight.Stride > 0 && Math.Abs(diagonal.Stride - straight.Stride) < .001f,
            "diagonals change unobstructed speed");
        Check(Math.Abs(extreme.Stride - straight.Stride) < .001f, "oversized input bypassed frame clamp");
        float distance = straight.Stride;
        Step(straight, forward: 1, dt: -1);
        Step(straight, forward: 1, dt: 0);
        straight.StopMoving();
        Step(straight);
        Check(straight.Stride == distance, "moved during nonpositive time or after StopMoving");
    }

    static void Maximize(Garden game, int slot)
    {
        while (game.Cost(slot) > 0)
        {
            int before = game.Levels[slot];
            game.Coins = game.Cost(slot);
            game.Buy(slot);
            Check(game.Levels[slot] > before, $"unable to upgrade slot {slot}");
        }
    }

    static void SprintCollision()
    {
        // The same straight line runs through a tree south of the starting meadow.
        var fast = new Garden { X = -.35f, Z = -8.5f };
        Maximize(fast, 2);
        var slow = RoundTrip(fast, "sprint start");
        for (int i = 0; i < 240; i++) Step(slow, side: 1, sprint: true, dt: 1f / 120);
        for (int i = 0; i < 20; i++) Step(fast, side: 1, sprint: true, dt: .1f);
        Check(fast.X <= slow.X + .5f, $"10 FPS reached x={fast.X}, 120 FPS stopped at x={slow.X}");
    }

    static void EdgeResume()
    {
        var game = Garden.Load(Original + ":" + Rosewind);
        Walk(game, 0, 0);
        // Approach the locked east bridge with successively smaller analog inputs.
        for (int i = 0; i < 100; i++)
        {
            Steer(game, 8.9998f, 0);
            if (Math.Abs(game.X - 8.9998f) < .0001f) break;
        }
        Garden loaded = Garden.Load(game.Save());
        Check(loaded.Bag == game.Bag && loaded.Coins == game.Coins, "lost bridge-edge inventory");
        Check(Math.Abs(loaded.X - game.X) < .1f && Math.Abs(loaded.Z - game.Z) < .1f,
            $"walked to ({game.X},{game.Z}), reloaded at ({loaded.X},{loaded.Z})");
    }

    static void InvalidFrame(Action<Garden> inject)
    {
        var game = Garden.Load(Pose + ":" + Tideglass);
        inject(game);
        Step(game, forward: 1, lookX: 1, lookY: 1);
        Garden loaded = Garden.Load(game.Save());
        Check(loaded.Chapter == game.Chapter && loaded.Coins == game.Coins && loaded.Song,
            $"pose ({game.X},{game.Z},{game.Yaw},{game.Pitch}) reset chapter {game.Chapter} on reload");
        Check(float.IsFinite(game.X) && float.IsFinite(game.Z) && float.IsFinite(game.Stride)
            && float.IsFinite(game.Yaw) && float.IsFinite(game.Pitch), "controls stayed invalid");
    }

    static void Fuzz(int chapter)
    {
        int seed = 85901 + chapter;
        var random = new Random(seed);
        var game = new Garden(chapter) { BagGifts = chapter };
        for (int slot = 0; slot < game.Levels.Length; slot++) Maximize(game, slot);
        float[] times = { -.01f, 0, 1f / 144, 1f / 60, .05f, .1f, 3, float.MaxValue };
        float Axis() => random.NextSingle() * 4 - 2;
        int frame = 0;
        try
        {
            for (; frame < 50_000; frame++)
            {
                int remaining = game.Remaining;
                float stride = game.Stride;
                if (frame % 127 == 0) game.StopMoving();
                Step(game, Axis(), Axis(), Axis() * 720, Axis() * 180, random.Next(2) == 0,
                    random.Next(3) == 0, random.Next(4) == 0, random.Next(2) == 0,
                    times[random.Next(times.Length)]);
                Check(float.IsFinite(game.X) && float.IsFinite(game.Z) && float.IsFinite(game.Yaw)
                    && float.IsFinite(game.Pitch) && float.IsFinite(game.Stride) && game.Stride >= stride,
                    "invalid movement");
                Check(game.Open[game.Island] && game.Keys >= 0, "entered a locked island or overspent keys");
                Check(game.Coins >= 0 && game.Bag >= 0 && game.Bag <= game.Capacity &&
                    game.Value >= 0 && (game.Bag == 0) == (game.Value == 0), "invalid inventory");
                Check(remaining - game.Remaining == game.Harvest.Count, "harvest delta mismatch");
                foreach (int id in game.Harvest)
                    Check(game.Dirty && game.Field[id].Picked && game.Open[game.Field[id].Island],
                        $"invalid harvest {id}");
                if (frame % 251 != 0) continue;
                var loaded = RoundTrip(game, "stress checkpoint");
                var target = game.Destination;
                Check(float.IsFinite(target.X) && float.IsFinite(target.Z), "invalid destination");
                for (int island = 0; island < game.Left.Length; island++)
                    Check(game.Left[island] == game.Field.Count(b => b.Island == island && !b.Picked),
                        $"remaining count mismatch on island {island}");
                game = loaded;
            }
        }
        catch (Exception error)
        {
            throw new InvalidOperationException($"seed {seed}, frame {frame}: {error.Message}", error);
        }
    }
}

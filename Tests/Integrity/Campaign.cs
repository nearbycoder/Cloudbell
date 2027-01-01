using Cloudbell;

internal static partial class Program
{
    static void Shop()
    {
        var game = new Garden();
        for (int slot = 0; slot < game.Levels.Length; slot++)
        {
            while (game.Cost(slot) > 0)
            {
                int level = game.Levels[slot];
                game.Coins = game.Cost(slot) - 1;
                string before = game.Save();
                game.Buy(slot);
                Check(game.Save() == before, $"slot {slot} granted an unaffordable upgrade");
                game.Coins++;
                game.Dirty = false;
                game.Buy(slot);
                Check(game.Dirty && game.Coins == 0 && game.Levels[slot] == level + 1,
                    $"slot {slot} failed at level {level} with exact funds");
                game = RoundTrip(game, $"slot {slot}, level {level + 1}");
            }
            Check(game.Cost(slot) == 0, $"slot {slot} quoted a negative cost");
            string maxed = game.Save();
            game.Buy(slot);
            Check(maxed == game.Save(), $"slot {slot} exceeded the advertised maximum");
        }
    }

    static void LockedActions()
    {
        var game = new Garden();
        Walk(game, 0, 5.2f);
        Step(game, use: true);
        game.StartEncore();
        Check(!game.Won && !game.Encore && game.Sail(true).Save() == game.Save(),
            "skipped an unfinished voyage");
        foreach (int direction in new[] { -1, 1 })
        {
            Walk(game, direction * 7.5f, 0);
            Step(game, use: true);
            Check(game.Open.Count(open => open) == 1 && game.Keys == 0, "opened a bridge without a key");
        }
    }

    static void FullBag()
    {
        var game = new Garden();
        Walk(game, 0, 0);
        Step(game, burst: true);
        Check(game.Remaining == game.Field.Count, "uncharged chord harvested blooms");
        for (int i = 0; i < 500 && game.Bag < game.Capacity; i++)
        {
            if (game.Target < 0)
            {
                var next = game.Field.First(b => b.Island == game.Island && !b.Picked);
                Walk(game, next.X, next.Z);
            }
            Step(game, hold: true);
        }
        Check(game.Bag == game.Capacity && game.Value > 0, "could not fill the starting bag");
        game = RoundTrip(game, "full bag");
        string full = game.Save();
        for (int i = 0; i < 100; i++) Step(game, hold: true, burst: true);
        Check(game.Save() == full, "full bag allowed a sweep or spent charge");
        int due = game.Coins + game.Value;
        Walk(game, game.MillX + 1, Garden.MillZ + 2.2f);
        Check(game.Coins == due && game.Bag == 0 && game.Value == 0, "stall did not pay exactly once");
        game = RoundTrip(game, "sold bag");
        for (int i = 0; i < 100; i++) Step(game, use: true);
        Check(game.Coins == due, "resuming at the stall duplicated a sale");
    }

    static void EncorePurchase()
    {
        var map = new Garden();
        var completed = $"{map.Cost(0)},0,0,0,1,1,1,0,0,0,0:" + new string('1', map.Field.Count);
        var game = Garden.Load(completed);
        Check(game.Won && game.Cost(0) > 0, "invalid completed-voyage fixture");
        string before = game.Save();
        game.StartEncore();
        game.Buy(0);
        Check(game.Save() == before, "Buy changed saved coins and levels during an unfinished encore");
    }

    static void ReplayCampaign(int first)
    {
        var saves = Campaign(first);
        Check(saves.SequenceEqual(Campaign(first)), "same route produced different checkpoint saves");
    }

    // The campaign uses only movement and action inputs, purchases, saves and sailing.
    static List<string> Campaign(int first)
    {
        var game = new Garden();
        var saves = new List<string>();
        for (int chapter = 0; chapter < Garden.Regions.Length; chapter++)
        {
            Check(game.Chapter == chapter && game.Remaining == game.Field.Count, "wrong fresh voyage");
            saves.Add(game.Save());
            ClearMeadow(game, 0);
            saves.Add(game.Save());
            foreach (int island in new[] { first, 3 - first })
            {
                int direction = Math.Sign(Garden.Centers[island]);
                Walk(game, direction * 7.5f, 0);
                Check(game.Keys == 1 && !game.Open[island], "unexpected key before unlocking");
                Step(game, use: true);
                Check(game.Open[island] && game.Keys == 0 && game.Dirty, "unlock did not spend one key");
                Step(game, use: true);
                Check(game.Keys == 0, "spent a key twice");
                if (island == first)
                {
                    Walk(game, -direction * 7.5f, 0);
                    Step(game, use: true);
                    Check(!game.Open[3 - first], "reused a key at the opposite gate");
                }
                game = RoundTrip(game, $"unlock {game.IslandName(island)}");
                Walk(game, Garden.Centers[island], 0);
                ClearMeadow(game, island);
                saves.Add(game.Save());
                Walk(game, 0, 0);
            }
            Check(game.Ready && game.Remaining == 0 && !game.Won, $"failed to clear {game.Region}");
            Walk(game, 0, 5.2f);
            Step(game, use: true);
            Check(game.Won && game.Dirty, "beacon did not complete the voyage");
            game = RoundTrip(game, game.Region);
            PlayEncore(game, detour: false);
            PlayEncore(game, detour: true);
            saves.Add(game.Save());
            if (game.Finale) break;
            bool reach = (chapter + first) % 2 == 0;
            Garden next = game.Sail(reach);
            Check(next.Coins == game.Coins && next.Record == game.Record &&
                next.Levels.SequenceEqual(game.Levels) && next.BestLoops.SequenceEqual(game.BestLoops),
                $"sailing from {game.Region} lost progression");
            Check(next.ReachGifts == game.ReachGifts + (reach ? 1 : 0) &&
                next.BagGifts == game.BagGifts + (reach ? 0 : 1), "wrong voyage gift");
            game = RoundTrip(next, "sailing");
        }
        Check(game.Chapter == Garden.Regions.Length - 1 && game.Won, "incomplete campaign");
        return saves;
    }

    static void ClearMeadow(Garden game, int island)
    {
        int center = Garden.Centers[island];
        while (game.Left[island] > 0)
        {
            var bloom = game.Field.First(b => b.Island == island && !b.Picked);
            Walk(game, bloom.X, bloom.Z);
            int before = game.Remaining;
            for (int i = 0; i < 30 && game.Remaining == before; i++)
            {
                Step(game, hold: true, burst: true);
                Check(game.Bag <= game.Capacity, "harvest exceeded capacity");
                if (game.Thawed.Count > 0)
                {
                    var loaded = RoundTrip(game, "thaw");
                    Check(game.Thawed.All(id => !loaded.Field[id].Frozen), "ice reappeared after reload");
                }
            }
            Check(game.Remaining < before, $"stalled at {game.Progress}");
            if (game.Bag == game.Capacity || game.Left[island] == 0)
            {
                int balance = game.Coins + game.Value;
                Walk(game, center, 0);
                Walk(game, game.MillX + 1, Garden.MillZ + 2.2f);
                Check(game.Bag == 0 && game.Value == 0 && game.Coins >= balance, "lost a stall sale");
                for (int slot = 0; slot < 3; slot++)
                    if (game.Cost(slot) > 0 && game.Coins >= game.Cost(slot)) game.Buy(slot);
            }
        }
        // Track moving notes afresh each frame, including the last voyage.
        for (int i = 0; game.Song && i < 2000; i++)
        {
            Check(game.Keys == 0, "received key before finishing the song");
            Steer(game, game.NoteX, game.NoteZ);
        }
        Check(game.Complete(island), $"song stalled at {game.Progress}");
        Walk(game, center, 0);
        RoundTrip(game, game.IslandName(island));
    }

    static void PlayEncore(Garden game, bool detour)
    {
        string before = game.Save();
        int previous = game.BestLoops[game.Chapter];
        game.StartEncore();
        Step(game, use: true);
        Check(game.Encore && !game.Won && game.Echoes.Count > 0, "skipped all echoes");
        if (detour) Walk(game, 0, -5);
        for (int i = 0; game.Echoes.Count > 0 && i < 1000; i++)
        {
            var target = game.Destination;
            Steer(game, target.X, target.Z);
        }
        Check(game.Echoes.Count == 0, "echo route stalled");
        Check(game.Save() == before && Garden.Load(game.Save()).Won, "unfinished loop changed the cleared save");
        Walk(game, 0, 5.2f);
        Step(game, use: true);
        int best = previous == 0 ? game.LoopLength : Math.Min(previous, game.LoopLength);
        Check(game.Won && !game.Encore && game.LoopLength > 0 &&
            game.BestLoops[game.Chapter] == best, "lost the best completed loop");
        RoundTrip(game, "medal");
    }

    static void Steer(Garden game, float x, float z)
    {
        float dx = x - game.X, dz = z - game.Z;
        float distance = MathF.Sqrt(dx * dx + dz * dz);
        float scale = Math.Max(1, distance);
        Step(game, dx / scale, dz / scale, -game.Yaw);
    }

    static void Walk(Garden game, float x, float z)
    {
        game.StopMoving();
        for (int i = 0; i < 500; i++)
        {
            if (Math.Abs(x - game.X) < .35f && Math.Abs(z - game.Z) < .35f)
            {
                game.StopMoving();
                return;
            }
            Steer(game, x, z);
        }
        throw new InvalidOperationException($"blocked at ({game.X},{game.Z}) heading to ({x},{z})");
    }
}

using System;
using System.Runtime.InteropServices.JavaScript;
using System.Runtime.Versioning;
using System.Linq;
using Cloudbell;

[SupportedOSPlatform("browser")]
public partial class Program
{
    static Garden g;

    public static void Main() { }

    [JSExport]
    public static string Start(string save)
    {
        g = Garden.Load(save);
        return string.Join(";",g.Field.Select(b => string.Join(",",b.X,b.Z,b.Island,b.Picked?1:0,b.Frozen?1:0)));
    }

    [JSExport]
    public static string Sail(bool reach) => g.Sail(reach).Save();

    [JSExport]
    public static void Encore() => g.StartEncore();

    [JSExport]
    public static string Save() => g.Save();

    [JSExport]
    public static void Stop() => g.StopMoving();

    [JSExport]
    public static string Islands() => string.Join("|",Enumerable.Range(0,3).Select(i =>
        string.Join(";",g.IslandName(i),g.Open[i]?1:0,g.Total[i],g.Left[i],g.Notes[i],g.NoteCount)));

    [JSExport]
    public static string Offers() => string.Join("|",Enumerable.Range(0,4).Select(i =>
        string.Join(";",g.Offer(i),g.Cost(i),g.Levels[i])));

    [JSExport]
    public static string Step(double dt, double side, double forward, double ax, double ay,
                              bool held, bool use, bool burst, int buy, bool sprint)
    {
        if (buy>=0) g.Buy(buy);
        if (dt>0) g.Tick((float)dt,(float)side,(float)forward,(float)ax,(float)ay,held,use,burst,sprint);
        var destination = g.Destination;
        string result = string.Join("|", g.X,g.Z,g.Yaw,g.Pitch,g.Coins,g.Bag,g.Capacity,g.Charge,
            g.Levels[0],g.Levels[3],g.BeeX,g.BeeZ,g.Open[1]?1:0,g.Open[2]?1:0,g.Won?1:0,
            g.Progress,g.Message,g.Hint,destination.Name,g.Bonus,g.Keys,g.Remaining,
            string.Join(",",g.Harvest),string.Join(",",g.Sounds),g.Dirty?g.Save():"",g.TouchHint,
            g.Chapter,g.Voyage,g.NextRegion,g.Journal,Garden.Forecast[g.Chapter],
            g.Song?1:0,g.NoteX,g.NoteZ,string.Join(",",g.Thawed),g.Status,
            g.Streak,g.Multiplier,g.Record,g.Stride,g.StreakTime,g.Value,
            g.Encore?1:0,g.Medal,g.Encore?g.LoopScore:"",
            string.Join(";",g.Echoes.Select(id=>string.Join(",",id,g.EchoX(id),g.EchoZ(id)))),
            destination.X,destination.Z,g.Target,g.Island,g.IslandName(g.Island),
            g.Total[g.Island]-g.Left[g.Island],g.Total[g.Island],g.Reach,g.Cleared);
        g.Dirty=false;
        g.Harvest.Clear();
        g.Thawed.Clear();
        g.Sounds.Clear();
        return result;
    }
}

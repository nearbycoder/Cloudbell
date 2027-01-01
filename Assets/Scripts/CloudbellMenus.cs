using UnityEngine;

namespace Cloudbell
{
    public sealed partial class CloudbellGame
    {
        bool WideTitle => uiWidth >= 810;
        float purchaseUntil;
        string purchase;

        void Menu()
        {
            if (painting)
            {
                if (mode == ScreenMode.Title)
                    GUI.DrawTexture(new Rect(0,0,Screen.width,Screen.height),cover,ScaleMode.ScaleAndCrop);
                Color tint = mode == ScreenMode.Title && page == Page.None
                    ? new Color(.01f,.1f,.14f,.14f) : new Color(.01f,.1f,.14f,.46f);
                GUI.DrawTexture(new Rect(0,0,Screen.width,Screen.height), Texture2D.whiteTexture,
                    ScaleMode.StretchToFill, true, 0, tint, 0, 0);
            }
            switch (page)
            {
                case Page.Settings: SettingsMenu(); break;
                case Page.Controls: ControlsMenu(); break;
                case Page.Workshop: Workshop(); break;
                case Page.ConfirmNewGame: ConfirmNewGame(); break;
                default:
                    if (mode == ScreenMode.Title) TitleMenu();
                    else if (mode == ScreenMode.Pause) PauseMenu();
                    else if (mode == ScreenMode.Finish) VoyageComplete();
                    break;
            }
        }

        void MenuLinks(Rect r)
        {
            float half = (r.width-12)/2;
            if (Button(new Rect(r.x, r.y, half, r.height), "Settings")) Navigate(mode, Page.Settings);
            if (Button(new Rect(r.x+half+12, r.y, half, r.height), "Controls")) Navigate(mode, Page.Controls);
        }

        void TitleMenu()
        {
            bool saved = PlayerPrefs.HasKey(SaveKey);
            float center = WideTitle ? Mathf.Max(268, uiWidth*.265f) : uiWidth*.5f;
            float height = saved ? 345 : 278;
            float y = (uiHeight - height + 158)*.5f;
            if (painting)
                GUI.DrawTexture(Pixels(new Rect(center-248, y-168, 496, 157)), title, ScaleMode.ScaleToFit);
            Window(new Rect(center-221, y, 442, height));
            float x = center-194;
            Text(new Rect(x, y+21, 388, 25), "VOYAGE  " + (g.Chapter+1) + "  /  " + Garden.Regions.Length, 17, Aqua);
            Text(new Rect(x, y+47, 388, 44), g.Region, 31, Cream);
            string summary = saved ? g.Remaining+" bells left    ·    "+g.Coins+" coins"
                : "Gather blooms and restore the beacon";
            if (g.Won) summary = "Voyage complete    ·    "+g.Medal;
            Text(new Rect(x, y+92, 388, 28), summary, 18, Seafoam, bold: false);
            if (Button(new Rect(x, y+134, 388, 59), saved ? "Continue" : "Begin harvest", Tone.Primary, true, 24))
            {
                if (!saved) SaveGame();
                Navigate(g.Won ? ScreenMode.Finish : ScreenMode.Play);
            }
            MenuLinks(new Rect(x, y+205, 388, 52));
            if (saved && Button(new Rect(x, y+269, 388, 52), "New game"))
                Navigate(mode, Page.ConfirmNewGame);
        }

        void PauseMenu()
        {
            Rect body = Sheet("Paused", 468, 588);
            Text(new Rect(body.x, body.y, body.width, 34), g.Voyage, 21, Gold);
            Text(new Rect(body.x, body.y+38, body.width, 28), g.Encore ? g.LoopScore : g.Journal, 18, Cream);
            string tip = g.Encore ? "Leaving ends this encore and keeps your best medal." : Garden.Forecast[g.Chapter];
            Text(new Rect(body.x, body.y+68, body.width, 28), tip, 17, Seafoam, bold: false);
            Rect row = new Rect(body.x, body.y+110, body.width, 58);
            if (Button(row, "Resume", Tone.Primary, true, 23)) Navigate(ScreenMode.Play);
            row.y += 70;
            row.height = 55;
            if (g.Encore)
            {
                if (Button(row, "Leave encore"))
                {
                    g = Garden.Load(g.Save());
                    Navigate(ScreenMode.Finish);
                }
            }
            else if (Button(row, "Workshop")) Navigate(mode, Page.Workshop);
            row.y += 67;
            MenuLinks(row);
            row.y += 67;
            if (Button(row, "Save & return to title")) ReturnToTitle();
        }

        void ConfirmNewGame()
        {
            Rect body = Sheet("Start a new game?", 304, 578);
            Text(new Rect(body.x, body.y+6, body.width, 35), g.Voyage, 21, Gold);
            Text(new Rect(body.x, body.y+56, body.width, 32), "This will replace your save and clear all", 20, Cream);
            Text(new Rect(body.x, body.y+86, body.width, 32), "voyages, upgrades and medals.", 20, Cream);
            float half = (body.width-12)/2;
            // Cancel gets initial keyboard focus. Starting over requires a second action.
            if (Button(new Rect(body.x, body.yMax-58, half, 58), "Cancel")) Back();
            if (Button(new Rect(body.x+half+12, body.yMax-58, half, 58), "Start over", Tone.Warning))
                StartVoyage(new Garden());
        }

        void VoyageComplete()
        {
            Rect body = Sheet(g.Finale ? "All 15 islands sing" : "Voyage complete", 478);
            Text(new Rect(body.x, body.y, body.width, 36), g.Region, 24, Gold);
            Text(new Rect(body.x, body.y+37, body.width, 28), "Best streak  "+g.Record+"     ·     "+g.Coins+" coins", 18, Seafoam);
            Rect primary = new Rect(body.x, body.y+171, body.width, 58);
            if (g.Finale)
            {
                Text(new Rect(body.x, body.y+89, body.width, 51), "Every weather beacon is ringing.", 22, Cream);
                if (Button(primary, "Play again", Tone.Primary)) Navigate(mode, Page.ConfirmNewGame);
            }
            else
            {
                Text(new Rect(body.x, body.y+77, body.width, 37), "Choose a gift and sail to "+g.NextRegion, 22, Cream);
                Text(new Rect(body.x, body.y+118, body.width, 31), Garden.Forecast[g.Chapter+1], 18, Seafoam, bold: false);
                float half = (body.width-12)/2;
                if (Button(new Rect(primary.x, primary.y, half, 58), "+0.55 m reach", Tone.Primary))
                    StartVoyage(g.Sail(true));
                if (Button(new Rect(primary.x+half+12, primary.y, half, 58), "+12 bag space", Tone.Primary))
                    StartVoyage(g.Sail(false));
            }
            if (Button(new Rect(body.x, body.y+244, body.width, 56), "Play encore    ·    "+g.Medal))
            {
                g.StartEncore();
                Navigate(ScreenMode.Play);
            }
            if (Button(new Rect(body.x, body.yMax-56, body.width, 56), "Return to title")) ReturnToTitle();
        }

        void HelpRow(Rect r, string input, string action)
        {
            Panel(new Rect(r.x, r.y+2, 174, r.height-4), Lagoon, 9);
            Text(new Rect(r.x+7, r.y, 160, r.height), input, 18, Aqua);
            Text(new Rect(r.x+193, r.y, r.width-193, r.height), action, 19, Cream, TextAnchor.MiddleLeft);
        }

        void ControlsMenu()
        {
            Rect body = Sheet("Controls", 520);
            Rect row = new Rect(body.x, body.y, body.width, 39);
            HelpRow(row, Mobile ? "Drag left side" : "W A S D  /  Shift", Mobile ? "Walk" : "Walk  /  run");
            row.y += 40;
            HelpRow(row, Mobile ? "Drag right side" : "Mouse / Arrows", Mobile ? "Look around" : "Look around  ·  F faces the marker");
            row.y += 40;
            HelpRow(row, Mobile ? "Gather" : "Click / Space",
                settings.ToggleGather ? "Press to start or stop gathering" : "Hold to gather blooms ahead");
            row.y += 40;
            HelpRow(row, Mobile ? "Chord" : "R / Right click", "Release a chord at full charge");
            row.y += 40;
            HelpRow(row, Mobile ? "Use" : "E", "Open a bridge or ring the beacon");
            row.y += 40;
            HelpRow(row, Mobile ? "Workshop" : "Tab", "Open the workshop");
            row.y += 40;
            HelpRow(row, Mobile ? "Pause" : "Esc", "Pause or go back");
            row.y += 40;
            HelpRow(row, Mobile ? "Settings / Audio" : "M", "Mute or restore sound");
            Text(new Rect(body.x, body.y+326, body.width, 29),
                "Sell at the striped stall. Clear a meadow to earn a key.", 18, Seafoam, bold: false);
            if (Button(new Rect(body.x, body.yMax-56, body.width, 56), "Back", Tone.Primary)) Back();
        }

        void Workshop()
        {
            Rect body = Sheet("Workshop", 520);
            Text(new Rect(body.x, body.y-4, body.width, 36),
                g.Coins+" coins    ·    Satchel  "+g.Bag+" / "+g.Capacity, 21, Gold);
            for (int i=0; i<g.Levels.Length; i++)
            {
                int cost = g.Cost(i);
                bool available = cost > 0 && cost <= g.Coins;
                string offer = g.Offer(i);
                int divider = offer.IndexOf('/');
                string name = offer.Substring(0, divider).Trim();
                string detail = cost == 0 ? "Fully upgraded" : offer.Substring(divider+1).Trim();
                Rect row = new Rect(body.x, body.y+40+72*i, body.width, 64);
                bool buy = Control(row, available, out bool hot, out bool held);
                Plate(row, Tone.Normal, hot, held && hot, available);
                Text(new Rect(row.x+17, row.y+4, row.width-194, 30), name, 21, Cream, TextAnchor.MiddleLeft);
                Text(new Rect(row.x+17, row.y+32, row.width-194, 26), detail, 17, Seafoam, TextAnchor.MiddleLeft, false);
                Rect price = new Rect(row.xMax-157, row.y+10, 146, 44);
                Panel(price, available ? Gold : Lagoon, 10);
                Text(price, cost == 0 ? "Max" : cost+" coins", 19, available ? Ink : Seafoam);
                if (buy)
                {
                    g.Buy(i);
                    purchase = name+" upgraded";
                    purchaseUntil = Time.unscaledTime + 1.8f;
                }
            }
            string hint = g.Bonus.Length > 0 ? g.Bonus : "Sell bells at the striped stall to earn coins.";
            Text(new Rect(body.x, body.y+326, body.width, 30),
                Time.unscaledTime < purchaseUntil ? purchase : hint, 18, Aqua);
            if (Button(new Rect(body.x, body.yMax-56, body.width, 56),
                mode == ScreenMode.Pause ? "Back" : "Return to meadow", Tone.Primary)) Back();
        }

        float CardWidth => Mathf.Min(272, (uiWidth-218)/2);
        Rect IslandBox => new Rect(14, 14, CardWidth, 89);
        Rect InventoryBox => new Rect(uiWidth-CardWidth-14, 14, CardWidth, 89);
        Rect GatherBox => new Rect(uiWidth-232, uiHeight-83, 218, 66);
        Rect ChordBox => new Rect(uiWidth-232, uiHeight-151, 104, 58);
        Rect UseBox => g.Encore ? GatherBox : new Rect(uiWidth-118, uiHeight-151, 104, 58);

        void StatusCard(Rect r, string titleText, string detail, string shortcut)
        {
            Panel(r, Deep, 14);
            Text(new Rect(r.x+10, r.y+3, r.width-20, 30), titleText, 19, Cream);
            Text(new Rect(r.x+10, r.y+31, r.width-20, 24), detail, 17, Seafoam);
            Rect action = new Rect(r.x+5, r.y+58, r.width-10, 26);
            Panel(action, Lagoon, 8);
            Text(action, shortcut, 16, Aqua);
        }

        void TouchHud()
        {
            float y = uiHeight-84;
            Panel(new Rect(22, y-66, 132, 132), Shadow, 66);
            Panel(new Rect(31, y-57, 114, 114), Deep, 57);
            Text(new Rect(31, y-43, 114, 24), "Move", 16, Seafoam);
            Panel(new Rect(70+stick.x*40, y-18-stick.y*40, 36, 36), Gold, 18);

            Plate(UseBox, Tone.Normal, false, false, true);
            Text(UseBox, "Use", 21, Cream);
            if (g.Encore) return;
            bool ready = g.Charge == 10 && g.Bag < g.Capacity;
            Plate(ChordBox, ready ? Tone.Primary : Tone.Normal, false, false, ready);
            Text(ChordBox, "Chord", 20, ready ? Ink : Seafoam);
            Plate(GatherBox, gathering ? Tone.Selected : Tone.Primary, false, gathering, true);
            string action = settings.ToggleGather && gathering ? "Stop gathering" : "Gather";
            Text(GatherBox, action, 23, Ink);
        }

        void Reticle(Vector2 center)
        {
            float x = center.x, y = center.y;
            Color color = hitTime > 0 ? Gold : gathering ? Aqua : Cream;
            float extent = 9 + (settings.ReducedMotion ? 0 : 14*hitTime);
            float radius = hitTime > 0 ? 10 : 5;
            Panel(new Rect(x-radius, y-radius, 2*radius, 2*radius), Shadow, radius);
            if (hitTime > 0) Star(x, y, 19, color);
            else Panel(new Rect(x-3, y-3, 6, 6), color, 3);
            if (hitTime <= 0 && !gathering) return;
            Panel(new Rect(x-extent-4, y-1.5f, 5, 3), color, 1.5f);
            Panel(new Rect(x+extent-1, y-1.5f, 5, 3), color, 1.5f);
            Panel(new Rect(x-1.5f, y-extent-4, 3, 5), color, 1.5f);
            Panel(new Rect(x-1.5f, y+extent-1, 3, 5), color, 1.5f);
        }

        void Hud()
        {
            float x = uiWidth*.5f;
            StatusCard(IslandBox, g.Encore ? g.LoopScore : g.Progress, g.Status, Mobile ? "Pause" : "Esc    Pause");
            StatusCard(InventoryBox, g.Coins+" coins", "Satchel   "+g.Bag+" / "+g.Capacity+" bells",
                Mobile ? "Workshop" : "Tab    Workshop");
            Panel(new Rect(x-88, 14, 176, 43), Deep, 22);
            Text(new Rect(x-81, 14, 162, 43), g.Compass, 18, Gold);
            if (Mobile) TouchHud();

            Vector2 aim = UiPoint(new Vector2(Screen.width*.5f, Screen.height*.5f));
            Reticle(aim);
            bool narrow = Mobile && uiWidth < 890;
            if (g.Streak > 1)
            {
                Rect combo = new Rect(x-88, 65, 176, 37);
                Panel(combo, Deep, 12);
                string streak = g.Streak+" in a row";
                if (g.Multiplier > 1) streak += "    ×"+g.Multiplier;
                Text(combo, streak, 17, Cream);
                Panel(new Rect(combo.x+10, combo.yMax-4, 156*g.StreakTime/3.5f, 4), Gold, 2);
            }
            Rect hint = new Rect(x-204, uiHeight-(narrow ? 222 : 84), 408, 62);
            string action = Mobile ? g.TouchHint : g.Hint;
            if (settings.ToggleGather)
            {
                string touch = gathering ? "Gathering    ·    Tap to stop" : "Tap Gather near the blooms";
                string desktop = gathering ? "Click or press Space to stop" : "Click or press Space to gather";
                action = Mobile ? action.Replace("Hold Gather near the blooms", touch)
                    : action.Replace("Hold click or Space to gather", desktop);
            }
            Panel(hint, Deep, 14);
            Text(new Rect(hint.x+11, hint.y+3, hint.width-22, g.Encore ? 56 : 39), action, 18, Cream);
            if (!g.Encore)
            {
                for (int i=0; i<10; i++)
                    Panel(new Rect(hint.x+16+i*38, hint.y+44, 34, 8), i < g.Charge ? Gold : Teal, 4);
            }
            string message = g.Message;
            if (Time.unscaledTime < soundStatusUntil) message = settings.Muted ? "Sound muted" : "Sound on";
            if (message.Length > 0)
            {
                Panel(new Rect(x-213, 115, 426, 42), Deep, 14);
                Text(new Rect(x-200, 115, 400, 42), message, 18, Gold);
            }
        }
    }
}

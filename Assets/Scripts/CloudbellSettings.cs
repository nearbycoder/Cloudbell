using System;
using UnityEngine;

namespace Cloudbell
{
    public sealed partial class CloudbellGame
    {
        [Serializable]
        sealed class Settings
        {
            const string Key = "Cloudbell.Settings.v1";
            public int Master = 75, Music = 50, Effects = 85, Ambience = 55;
            public int Detail = 1, FieldOfView = 70, FrameRate = 60;
            public int Sensitivity = 100;
            public bool Muted, InvertY, ReducedMotion, ToggleGather;
            public bool CameraBob = true;

            public static Settings Load()
            {
                var value = new Settings();
                string saved = PlayerPrefs.GetString(Key);
                if (string.IsNullOrEmpty(saved)) return value;
                try
                {
                    // Missing fields in older preferences inherit their current defaults.
                    JsonUtility.FromJsonOverwrite(saved, value);
                }
                catch (ArgumentException)
                {
                    return new Settings();
                }
                value.Master = Mathf.Clamp(value.Master, 0, 100);
                value.Music = Mathf.Clamp(value.Music, 0, 100);
                value.Effects = Mathf.Clamp(value.Effects, 0, 100);
                value.Ambience = Mathf.Clamp(value.Ambience, 0, 100);
                value.Detail = Mathf.Clamp(value.Detail, 0, 2);
                value.FieldOfView = Mathf.Clamp(value.FieldOfView, 55, 90);
                value.Sensitivity = Mathf.Clamp(value.Sensitivity, 25, 250);
                if (Array.IndexOf(FrameRates, value.FrameRate) < 0 || (Mobile && value.FrameRate < 0))
                    value.FrameRate = 60;
                return value;
            }

            public void Save()
            {
                PlayerPrefs.SetString(Key, JsonUtility.ToJson(this));
                PlayerPrefs.Save();
            }
        }

        enum SettingsTab { Audio, Graphics, Controls }
        static readonly string[] DetailNames = { "Performance", "Balanced", "High" };
        static readonly string[] DetailHints = {
            "Sparse foliage, lighter weather and no bloom shadows",
            "Meadow grass, bloom shadows and gentle weather",
            "Dense foliage, full weather and extra harvest sparks"
        };
        static readonly int[] FrameRates = { 30, 60, 90, 120, -1 };
        Settings settings;
        SettingsTab settingsTab;
        bool settingsDirty;
        float defaultsUntil, soundStatusUntil;

        void ApplyMix()
        {
            float mix = Playing || page == Page.Settings ? 1 : mode == ScreenMode.Title ? .78f : .38f;
            music.mute = effects.mute = ambience.mute = settings.Muted;
            music.volume = .87f * mix * settings.Master * settings.Music / 10000f;
            ambience.volume = mix * settings.Master * settings.Ambience / 10000f;
            effects.volume = settings.Master * settings.Effects / 10000f;
        }

        void ApplySettings()
        {
            ApplyMix();
            eye.fieldOfView = settings.FieldOfView;
            if (Application.targetFrameRate != settings.FrameRate)
                Application.targetFrameRate = settings.FrameRate;
        }

        void ApplyDetail()
        {
            // Thin only decorative meshes. All harvest targets, ice and landmarks
            // stay in the scene, regardless of the graphics preset.
            for (int i=0; i<foliage.Count; i++)
                foliage[i].SetActive(i%3 <= settings.Detail);
            foreach (var detail in groundDetails)
                detail.SetActive(settings.Detail > 0);
            weatherCount = settings.Detail == 0 ? 18 : settings.Detail == 1 ? 52 : weather.Length;
            if (settings.ReducedMotion)
            {
                weatherCount = 0;
                ClearSparks();
            }
            for (int i=0; i<weather.Length; i++) weather[i].gameObject.SetActive(i < weatherCount);
        }

        void SettingsChanged(bool updateDetail = false)
        {
            ApplySettings();
            if (updateDetail) ApplyDetail();
            settingsDirty = true;
            defaultsUntil = 0;
        }

        // Preview each slider step, but write to disk only once the drag ends.
        void FlushSettings()
        {
            if (!settingsDirty) return;
            settings.Save();
            settingsDirty = false;
        }

        void ToggleSound()
        {
            settings.Muted = !settings.Muted;
            SettingsChanged();
            soundStatusUntil = Time.unscaledTime + 1.5f;
            if (!settings.Muted) PlaySample();
        }

        void PlaySample()
        {
            if (!settings.Muted && effects.volume > 0)
                effects.PlayOneShot(sounds["note1"]);
        }

        void SettingsMenu()
        {
            Rect body = Sheet("Settings", 520);
            float third = (body.width-16)/3;
            for (int i=0; i<3; i++)
            {
                var tab = (SettingsTab)i;
                Rect button = new Rect(body.x+i*(third+8), body.y, third, 52);
                if (Button(button, tab.ToString(), tab == settingsTab ? Tone.Selected : Tone.Normal))
                    settingsTab = tab;
            }
            Rect row = new Rect(body.x, body.y+66, body.width, 55);
            switch (settingsTab)
            {
                case SettingsTab.Audio: AudioSettings(row); break;
                case SettingsTab.Graphics: GraphicsSettings(row); break;
                case SettingsTab.Controls: ComfortSettings(row); break;
            }
            float half = (body.width-12)/2;
            bool restored = Time.unscaledTime < defaultsUntil;
            if (Button(new Rect(body.x, body.yMax-56, half, 56), restored ? "Defaults restored" : "Reset defaults"))
            {
                settings = new Settings();
                SettingsChanged(true);
                defaultsUntil = Time.unscaledTime + 1.5f;
            }
            if (Button(new Rect(body.x+half+12, body.yMax-56, half, 56), "Back", Tone.Primary))
                Back();
        }

        void AudioSettings(Rect row)
        {
            row.height = 45;
            int master = Slider(row, "Master volume", settings.Master, 0, 100);
            row.y += 46;
            int musicLevel = Slider(row, "Music", settings.Music, 0, 100);
            row.y += 46;
            int effectsLevel = Slider(row, "Effects", settings.Effects, 0, 100);
            row.y += 46;
            int air = Slider(row, "Ambience", settings.Ambience, 0, 100);
            row.y += 46;
            bool muted = Toggle(row, Mobile ? "Mute all" : "Mute all   (M)", settings.Muted);
            if (master != settings.Master || musicLevel != settings.Music || effectsLevel != settings.Effects
                || air != settings.Ambience || muted != settings.Muted)
            {
                settings.Master = master;
                settings.Music = musicLevel;
                settings.Effects = effectsLevel;
                settings.Ambience = air;
                settings.Muted = muted;
                SettingsChanged();
            }
            bool audible = !muted && master > 0 && effectsLevel > 0;
            row.y += 48;
            if (Button(row, muted ? "Sound muted" : audible ? "Play a sample" : "Effects are silent",
                Tone.Normal, audible, 19)) PlaySample();
        }

        void GraphicsSettings(Rect row)
        {
            Text(new Rect(row.x, row.y, row.width, 29), "Graphics quality", 20, Cream);
            float third = (row.width-16)/3;
            for (int i=0; i<DetailNames.Length; i++)
            {
                Rect choice = new Rect(row.x+i*(third+8), row.y+35, third, 50);
                if (Button(choice, DetailNames[i], settings.Detail == i ? Tone.Selected : Tone.Normal, true, 19))
                {
                    settings.Detail = i;
                    SettingsChanged(true);
                }
            }
            string hint = settings.ReducedMotion ? "Reduced motion pauses weather and harvest sparks" : DetailHints[settings.Detail];
            Text(new Rect(row.x, row.y+91, row.width, 34), hint, 18, Seafoam, bold: false);
            row.y += 126;
            int fov = Slider(row, "Field of view", settings.FieldOfView, 55, 90, 1, "°");
            if (fov != settings.FieldOfView)
            {
                settings.FieldOfView = fov;
                SettingsChanged();
            }
            Text(new Rect(row.x, row.y+61, row.width, 28), "Frame rate cap   /   FPS", 19, Cream);
            // Unity uses -1 for the platform default on mobile, not uncapped rendering.
            int choices = Mobile ? FrameRates.Length - 1 : FrameRates.Length;
            float width = (row.width+8)/choices-8;
            for (int i=0; i<choices; i++)
            {
                int cap = FrameRates[i];
                Rect choice = new Rect(row.x+i*(width+8), row.y+99, width, 51);
                if (Button(choice, cap == -1 ? "No cap" : cap.ToString(), settings.FrameRate == cap ? Tone.Selected : Tone.Normal))
                {
                    settings.FrameRate = cap;
                    SettingsChanged();
                }
            }
        }

        void ComfortSettings(Rect row)
        {
            int sensitivity = Slider(row, "Look sensitivity", settings.Sensitivity, 25, 250);
            row.y += 56;
            bool invert = Toggle(row, "Invert Y", settings.InvertY);
            row.y += 56;
            bool bob = Toggle(row, settings.ReducedMotion ? "Camera bob   (reduced motion)" : "Camera bob",
                settings.CameraBob && !settings.ReducedMotion, !settings.ReducedMotion);
            if (settings.ReducedMotion) bob = settings.CameraBob;
            row.y += 56;
            bool reduced = Toggle(row, "Reduced motion", settings.ReducedMotion);
            row.y += 56;
            bool toggle = Toggle(row, "Toggle gather", settings.ToggleGather);
            if (sensitivity == settings.Sensitivity && invert == settings.InvertY && bob == settings.CameraBob
                && reduced == settings.ReducedMotion && toggle == settings.ToggleGather) return;
            bool updateDetail = reduced != settings.ReducedMotion;
            settings.Sensitivity = sensitivity;
            settings.InvertY = invert;
            settings.CameraBob = bob;
            settings.ReducedMotion = reduced;
            settings.ToggleGather = toggle;
            SettingsChanged(updateDetail);
        }
    }
}

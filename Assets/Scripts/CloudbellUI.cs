using UnityEngine;
using UnityEngine.InputSystem;
using FingerTouch = UnityEngine.InputSystem.EnhancedTouch.Touch;

namespace Cloudbell
{
    public sealed partial class CloudbellGame
    {
        enum Tone { Normal, Primary, Selected, Warning }
        static readonly Color Ink = new Color32(7, 37, 48, 255);
        static readonly Color Deep = new Color32(8, 49, 61, 247);
        static readonly Color Lagoon = new Color32(16, 78, 87, 255);
        static readonly Color Teal = new Color32(21, 106, 111, 255);
        static readonly Color Aqua = new Color32(102, 235, 213, 255);
        static readonly Color Gold = new Color32(255, 201, 83, 255);
        static readonly Color Cream = new Color32(255, 245, 212, 255);
        static readonly Color Seafoam = new Color32(178, 224, 214, 255);
        static readonly Color Coral = new Color32(255, 148, 111, 255);
        static readonly Color Shadow = new Color32(3, 24, 35, 115);
        Texture2D star;
        GUIStyle label;
        readonly GUIContent caption = new GUIContent();
        float uiScale, uiWidth, uiHeight;
        Vector2 uiOrigin, pointer, pressOrigin;
        int touchId, focus, controlIndex, controlCount, adjustment;
        bool painting, pointerHeld, pointerReleased, keyboardFocus, submit;

        // Match the four-point gold stars in the painted title.
        static Texture2D MakeStar()
        {
            const int size = 64;
            var image = new Texture2D(size, size, TextureFormat.RGBA32, false);
            var pixels = new Color32[size*size];
            for (int y=0; y<size; y++)
            for (int x=0; x<size; x++)
            {
                float u = Mathf.Abs((2*x+1f)/size - 1);
                float v = Mathf.Abs((2*y+1f)/size - 1);
                float alpha = Mathf.Clamp01((1-u-v-3*u*v)*16);
                pixels[y*size+x] = new Color32(255, 255, 255, (byte)(alpha*255));
            }
            image.SetPixels32(pixels);
            image.Apply(false, true);
            return image;
        }

        void OnDestroy()
        {
            if (star) Destroy(star);
        }

        void UpdateLayout()
        {
            Rect safe = Screen.safeArea;
            if (safe.width < 1 || safe.height < 1)
                safe = new Rect(0, 0, Mathf.Max(1, Screen.width), Mathf.Max(1, Screen.height));
            uiScale = Mathf.Min(safe.width / 656, safe.height / (Mobile ? 548 : 640));
            uiWidth = safe.width / uiScale;
            uiHeight = safe.height / uiScale;
            uiOrigin = new Vector2(safe.x, Screen.height - safe.yMax);
        }

        Vector2 UiPoint(Vector2 screen)
        {
            return (new Vector2(screen.x, Screen.height - screen.y) - uiOrigin) / uiScale;
        }

        Rect Pixels(Rect r)
        {
            return new Rect(uiOrigin.x + r.x*uiScale, uiOrigin.y + r.y*uiScale,
                r.width*uiScale, r.height*uiScale);
        }

        void ResetMenuInput()
        {
            focus = adjustment = 0;
            pointerHeld = pointerReleased = submit = keyboardFocus = false;
        }

        void ReadPointer()
        {
            pointerReleased = false;
            if (Mobile)
            {
                foreach (var touch in FingerTouch.activeTouches)
                {
                    if (!pointerHeld && touch.began)
                    {
                        touchId = touch.touchId;
                        pressOrigin = UiPoint(touch.startScreenPosition);
                        pointerHeld = true;
                        keyboardFocus = false;
                    }
                    if (!pointerHeld || touch.touchId != touchId) continue;
                    pointer = UiPoint(touch.screenPosition);
                    pointerReleased = touch.phase == UnityEngine.InputSystem.TouchPhase.Ended;
                    pointerHeld = touch.inProgress || pointerReleased;
                    return;
                }
                pointerHeld = false;
                return;
            }

            var mouse = Mouse.current;
            if (mouse == null)
            {
                pointerHeld = false;
                return;
            }
            pointer = UiPoint(mouse.position.ReadValue());
            if (mouse.delta.ReadValue().sqrMagnitude > 0) keyboardFocus = false;
            if (mouse.leftButton.wasPressedThisFrame)
            {
                keyboardFocus = false;
                pressOrigin = pointer;
                pointerHeld = true;
            }
            pointerReleased = mouse.leftButton.wasReleasedThisFrame;
            pointerHeld &= mouse.leftButton.isPressed || pointerReleased;
        }

        void ShiftFocus(int direction)
        {
            if (controlCount < 1) return;
            if (keyboardFocus) focus = (focus + direction + controlCount) % controlCount;
            else focus = direction > 0 ? 0 : controlCount-1;
            keyboardFocus = true;
        }

        // The Input System owns interaction, including touch. Run the same layout
        // for hit testing and IMGUI repaint so scaled hit boxes match the artwork.
        void ReadMenuInput()
        {
            ReadPointer();
            if (Pressed(Key.UpArrow)) ShiftFocus(-1);
            if (Pressed(Key.DownArrow)) ShiftFocus(1);
            adjustment = Pressed(Key.RightArrow) ? 1 : Pressed(Key.LeftArrow) ? -1 : 0;
            submit = Pressed(Key.Enter) || Pressed(Key.NumpadEnter) || Pressed(Key.Space);
            if (submit) keyboardFocus = true;
            if (!pointerHeld && !submit && adjustment == 0) return;
            controlIndex = 0;
            Menu();
            if (adjustment != 0) ShiftFocus(adjustment);
            if (pointerReleased) pointerHeld = false;
        }

        bool Control(Rect r, bool enabled, out bool hot, out bool held)
        {
            bool focused = enabled && controlIndex++ == focus;
            held = enabled && pointerHeld && r.Contains(pressOrigin);
            hot = enabled && (keyboardFocus ? focused : (!Mobile || pointerHeld) && r.Contains(pointer));
            if (painting || !hot || (!submit && !(held && pointerReleased))) return false;
            submit = false;
            return true;
        }

        void OnGUI()
        {
            if (Event.current.type != EventType.Repaint) return;
            if (label == null)
                label = new GUIStyle(GUI.skin.label) { padding = new RectOffset(), wordWrap = false };
            painting = true;
            if (Playing) Hud();
            else
            {
                controlIndex = 0;
                Menu();
                controlCount = controlIndex;
                if (focus >= controlCount) focus = 0;
            }
            painting = false;
        }

        void Panel(Rect r, Color color, float radius = 0)
        {
            if (!painting || r.width <= 0 || r.height <= 0) return;
            GUI.DrawTexture(Pixels(r), Texture2D.whiteTexture, ScaleMode.StretchToFill,
                true, 0, color, 0, radius*uiScale);
        }

        void Star(float x, float y, float size, Color color)
        {
            if (!painting) return;
            Rect bounds = new Rect(x-size/2, y-size/2, size, size);
            GUI.DrawTexture(Pixels(bounds), star, ScaleMode.StretchToFill, true, 0, color, 0, 0);
        }

        void Text(Rect r, string value, int size, Color color,
            TextAnchor align = TextAnchor.MiddleCenter, bool bold = true)
        {
            if (!painting) return;
            Rect area = Pixels(r);
            caption.text = value;
            label.alignment = align;
            label.fontStyle = bold ? FontStyle.Bold : FontStyle.Normal;
            label.fontSize = Mathf.Max(1, Mathf.RoundToInt(size*uiScale));
            label.normal.textColor = color;
            float width = label.CalcSize(caption).x;
            if (width > area.width)
                label.fontSize = Mathf.Max(1, Mathf.FloorToInt(label.fontSize*area.width/width));
            GUI.Label(area, caption, label);
        }

        static Rect Inset(Rect r, float padding)
        {
            return new Rect(r.x + padding, r.y + padding, r.width - padding*2, r.height - padding*2);
        }

        void Window(Rect r)
        {
            Panel(new Rect(r.x-3, r.y+6, r.width+6, r.height+3), Shadow, 25);
            Panel(r, Ink, 23);
            Panel(Inset(r, 3), Teal, 20);
            Panel(Inset(r, 5), Deep, 18);
            float center = r.center.x;
            Panel(new Rect(center-56, r.y+3, 112, 3), Gold, 1.5f);
            Panel(new Rect(center-15, r.y-11, 30, 30), Ink, 15);
            Panel(new Rect(center-13, r.y-9, 26, 26), Gold, 13);
            Panel(new Rect(center-11, r.y-7, 22, 22), Deep, 11);
            Star(center, r.y+4, 22, Gold);
        }

        Rect Sheet(string heading, float height, float width = 620)
        {
            Rect frame = new Rect((uiWidth-width)*.5f, (uiHeight-height)*.5f, width, height);
            Window(frame);
            float y = frame.y + 17;
            Text(new Rect(frame.x + 103, y, width-206, 46), heading, 32, Cream);
            Panel(new Rect(frame.x+31, y+22, 62, 2), Teal);
            Panel(new Rect(frame.x+85, y+19, 8, 8), Gold, 4);
            Panel(new Rect(frame.xMax-93, y+22, 62, 2), Teal);
            Panel(new Rect(frame.xMax-93, y+19, 8, 8), Gold, 4);
            return new Rect(frame.x+26, frame.y+71, width-52, height-95);
        }

        void Plate(Rect r, Tone tone, bool hot, bool pressed, bool enabled)
        {
            Color face = Lagoon;
            if (tone == Tone.Primary) face = Gold;
            if (tone == Tone.Selected) face = Aqua;
            if (tone == Tone.Warning) face = Coral;
            if (!enabled) face = Ink;
            else if (pressed) face = Color.Lerp(face, Ink, .2f);
            else if (hot) face = Color.Lerp(face, Cream, .16f);
            Color trim = hot ? Cream : tone == Tone.Normal ? Teal : Color.Lerp(face, Cream, .42f);
            Panel(new Rect(r.x, r.y+3, r.width, r.height), Shadow, 13);
            if (enabled && !pressed)
            {
                Panel(r, Color.Lerp(face, Ink, .42f), 13);
                r.height -= 3;
            }
            Panel(r, trim, 13);
            Panel(Inset(r, 2), face, 11);
        }

        bool Button(Rect r, string text, Tone tone = Tone.Normal, bool enabled = true, int size = 21)
        {
            bool clicked = Control(r, enabled, out bool hot, out bool held);
            if (clicked) effects.PlayOneShot(sounds["select"]);
            Plate(r, tone, hot, held && hot, enabled);
            Color ink = !enabled ? Seafoam : tone == Tone.Normal ? Cream : Ink;
            Text(new Rect(r.x+10, r.y, r.width-20, r.height), text, size, ink);
            return clicked;
        }

        bool Toggle(Rect r, string text, bool on, bool enabled = true)
        {
            bool clicked = Control(r, enabled, out bool hot, out bool held);
            if (hot) Panel(r, held ? Teal : Lagoon, 10);
            Text(new Rect(r.x+12, r.y, r.width-132, r.height), text, 20, enabled ? Cream : Seafoam, TextAnchor.MiddleLeft);
            Rect track = new Rect(r.xMax-104, r.center.y-18, 92, 36);
            Panel(track, on ? Aqua : Teal, 18);
            Panel(new Rect(track.x + (on ? 60 : 4), track.y+4, 28, 28), on ? Ink : Cream, 14);
            Text(new Rect(track.x + (on ? 6 : 32), track.y, 53, 36), on ? "On" : "Off", 17, on ? Ink : Cream);
            return clicked ? !on : on;
        }

        int Slider(Rect r, string text, int value, int min, int max, int step = 5, string suffix = "%")
        {
            Rect track = new Rect(r.x+206, r.center.y-5, r.width-302, 10);
            Rect target = new Rect(track.x-18, r.y, track.width+36, r.height);
            Control(target, true, out bool hot, out bool held);
            if (!painting)
            {
                if (held)
                    return Mathf.RoundToInt(Mathf.Lerp(min, max, Mathf.InverseLerp(track.x, track.xMax, pointer.x)));
                if (hot && keyboardFocus && adjustment != 0)
                {
                    value = Mathf.Clamp(value + adjustment*step, min, max);
                    adjustment = 0;
                }
                return value;
            }
            if (hot || held) Panel(r, Lagoon, 10);
            Text(new Rect(r.x+12, r.y, 174, r.height), text, 20, Cream, TextAnchor.MiddleLeft);
            float fill = track.width * Mathf.InverseLerp(min, max, value);
            Panel(track, Ink, 5);
            Panel(new Rect(track.x, track.y, fill, 10), Aqua, 5);
            Panel(new Rect(track.x+fill-14, track.y-9, 28, 28), Ink, 14);
            Panel(new Rect(track.x+fill-11, track.y-6, 22, 22), hot || held ? Cream : Gold, 11);
            Text(new Rect(r.xMax-72, r.y, 60, r.height), value+suffix, 20, Aqua, TextAnchor.MiddleRight);
            return value;
        }
    }
}

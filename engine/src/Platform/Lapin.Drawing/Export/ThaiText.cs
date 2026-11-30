
namespace Lapin.Drawing.Export;

/// <summary>
/// A TrueType font read for embedding in a PDF: its glyphs by character (cmap 3,1 format 4), their advances (hmtx),
/// the glyphs named in its post table (format 2: the variants a script's marks need, "uni0E48.small"), and the
/// numbers its font descriptor gives. Nothing is drawn from it here: the PDF embeds the file whole (FontFile2).
/// </summary>
public sealed class TrueTypeFont
{
    public byte[] Data { get; }
    public int UnitsPerEm { get; }
    public int Ascent { get; }
    public int Descent { get; }
    public int CapHeight { get; }
    public (int X0, int Y0, int X1, int Y1) Box { get; }
    readonly ushort[] _advance;
    readonly Dictionary<int, ushort> _cmap = [];
    readonly Dictionary<string, ushort> _names = [];

    TrueTypeFont(byte[] data)
    {
        Data = data;
        var tables = new Dictionary<string, (int Off, int Len)>();
        int n = U16(4);
        for (var i = 0; i < n; i++)
        {
            var r = 12 + 16 * i;
            tables[System.Text.Encoding.ASCII.GetString(data, r, 4)] = ((int)U32(r + 8), (int)U32(r + 12));
        }
        var head = tables["head"].Off;
        UnitsPerEm = U16(head + 18);
        Box = (S16(head + 36), S16(head + 38), S16(head + 40), S16(head + 42));
        var hhea = tables["hhea"].Off;
        Ascent = S16(hhea + 4); Descent = S16(hhea + 6);
        int metrics = U16(hhea + 34), glyphs = U16(tables["maxp"].Off + 4);
        _advance = new ushort[glyphs];
        var hmtx = tables["hmtx"].Off;
        for (var g = 0; g < glyphs; g++) _advance[g] = (ushort)U16(hmtx + 4 * Math.Min(g, metrics - 1));
        CapHeight = tables.TryGetValue("OS/2", out var os2) && U16(os2.Off) >= 2 ? S16(os2.Off + 88) : (int)(0.7 * UnitsPerEm);
        // cmap: the Windows Unicode BMP subtable (3,1) or the Unicode one (0,3), format 4.
        var cmap = tables["cmap"].Off;
        int sub = -1;
        for (var i = 0; i < U16(cmap + 2); i++)
        {
            int pid = U16(cmap + 4 + 8 * i), eid = U16(cmap + 6 + 8 * i), off = (int)U32(cmap + 8 + 8 * i);
            if (U16(cmap + off) == 4 && ((pid == 3 && eid == 1) || (pid == 0 && sub < 0))) sub = cmap + off;
        }
        if (sub >= 0)
        {
            int segs = U16(sub + 6) / 2, ends = sub + 14, starts = ends + 2 * segs + 2, deltas = starts + 2 * segs, ranges = deltas + 2 * segs;
            for (var s = 0; s < segs; s++)
            {
                int end = U16(ends + 2 * s), start = U16(starts + 2 * s), delta = S16(deltas + 2 * s), ro = U16(ranges + 2 * s);
                for (var c = start; c <= end && c != 0xFFFF; c++)
                {
                    int g;
                    if (ro == 0) g = (c + delta) & 0xFFFF;
                    else
                    {
                        var at = ranges + 2 * s + ro + 2 * (c - start);
                        g = U16(at);
                        if (g != 0) g = (g + delta) & 0xFFFF;
                    }
                    if (g != 0) _cmap[c] = (ushort)g;
                }
            }
        }
        // post format 2: the names of the glyphs past Macintosh's standard 258.
        if (tables.TryGetValue("post", out var post) && U32(post.Off) == 0x00020000)
        {
            int count = U16(post.Off + 32), idx = post.Off + 34, str = idx + 2 * count;
            var pascal = new List<string>();
            for (var p = str; p < post.Off + post.Len && p < data.Length;)
            {
                int len = data[p];
                pascal.Add(System.Text.Encoding.ASCII.GetString(data, p + 1, len));
                p += 1 + len;
            }
            for (var g = 0; g < count; g++)
            {
                var k = U16(idx + 2 * g);
                if (k >= 258 && k - 258 < pascal.Count) _names.TryAdd(pascal[k - 258], (ushort)g);
            }
        }
    }

    int U16(int at) => (Data[at] << 8) | Data[at + 1];
    int S16(int at) => (short)U16(at);
    uint U32(int at) => ((uint)Data[at] << 24) | ((uint)Data[at + 1] << 16) | ((uint)Data[at + 2] << 8) | Data[at + 3];

    public static TrueTypeFont Read(byte[] data) => new(data);

    /// <summary>A character's glyph (0: the font has none).</summary>
    public ushort Glyph(int cp) => _cmap.TryGetValue(cp, out var g) ? g : (ushort)0;

    /// <summary>A glyph by its post name ("uni0E48.small"), null when the font has none of that name.</summary>
    public ushort? Named(string name) => _names.TryGetValue(name, out var g) ? g : null;

    /// <summary>A glyph's advance in em.</summary>
    public double Advance(ushort g) => _advance[Math.Min(g, _advance.Length - 1)] / (double)UnitsPerEm;

    /// <summary>A glyph's advance in the PDF's thousandths of an em.</summary>
    public int Width(ushort g) => (int)Math.Round(Advance(g) * 1000);
}

/// <summary>
/// Thai in a drawing's PDF (MKW BIM): a text with a Thai letter prints, whole, in Sarabun (SIL OFL 1.1, Cadson Demak),
/// embedded as a TrueType font so the text stays text (searched, copied, read aloud). Thai stacks its marks: an upper
/// vowel and a tone mark over one consonant, marks shifted left over the tall consonants (ป ฝ ฟ ฬ), lower vowels below
/// ญ ฐ ฎ ฏ. Sarabun's own variant glyphs do it here (what its GSUB does), the marks of zero advance placed by the font's
/// own offsets: tone over an upper vowel = ".small" (raised), over a tall consonant = ".narrow"; ำ = ํ + า, a tone before it
/// raised over the ํ; ฎ ฏ lose their tail over a lower vowel (".short"), which goes ".small" (lower) under ญ ฐ.
/// </summary>
public static class ThaiText
{
    static TrueTypeFont? _regular, _bold;

    static TrueTypeFont Load(string name)
    {
        using var s = typeof(ThaiText).Assembly.GetManifestResourceStream("Lapin.Drawing.Fonts." + name)
            ?? throw new InvalidOperationException("font missing: " + name);
        using var m = new MemoryStream();
        s.CopyTo(m);
        return TrueTypeFont.Read(m.ToArray());
    }

    public static TrueTypeFont Font(bool bold) => bold ? _bold ??= Load("Sarabun-Bold.ttf") : _regular ??= Load("Sarabun-Regular.ttf");

    /// <summary>Whether a text has a Thai letter (and so prints in the Thai font).</summary>
    public static bool Has(string s)
    {
        foreach (var ch in s) if (ch >= '฀' && ch <= '๿') return true;
        return false;
    }

    /// <summary>The font's cap height in em: a Thai text's size is its height over it, as Helvetica's is over 0.718.</summary>
    public static double CapHeight(bool bold) => Font(bold).CapHeight / (double)Font(bold).UnitsPerEm;

    static bool Above(int c) => c is 0x0E31 or (>= 0x0E34 and <= 0x0E37) or 0x0E47 or 0x0E4D;
    static bool Tone(int c) => c is >= 0x0E48 and <= 0x0E4C;
    static bool Below(int c) => c is >= 0x0E38 and <= 0x0E3A;
    static bool Tall(int c) => c is 0x0E1B or 0x0E1D or 0x0E1F or 0x0E2C;

    /// <summary>A text as the glyphs the PDF prints, each with the text it stands for (the PDF's ToUnicode) and its advance (em).</summary>
    public static List<(ushort Glyph, string Text, double Advance)> Shape(string s, bool bold)
    {
        var f = Font(bold);
        var o = new List<(ushort, string, double)>();
        int b = 0;                    // the consonant the marks sit on
        var above = false;            // an upper vowel already over it
        ushort G(int c, string? variant = null)
        {
            if (variant != null && f.Named($"uni{c:X4}.{variant}") is { } v) return v;
            var g = f.Glyph(c);
            return g != 0 ? g : f.Glyph('?');
        }
        void Add(ushort g, int c) => o.Add((g, char.ConvertFromUtf32(c), f.Advance(g)));
        for (var i = 0; i < s.Length; i++)
        {
            int c = s[i];
            var next = i + 1 < s.Length ? s[i + 1] : 0;
            if (Above(c))
            {
                Add(G(c, Tall(b) ? "narrow" : null), c);
                above = true;
            }
            else if (Tone(c))
            {
                if (next == 0x0E33)
                {
                    // น้ำ: the nikhahit, the tone raised over it, then the sara aa.
                    Add(G(0x0E4D, Tall(b) ? "narrow" : null), 0x0E4D);
                    Add(G(c, "small"), c);
                    Add(G(0x0E32), 0x0E32);
                    i++; above = true;
                }
                else Add(G(c, above ? "small" : Tall(b) ? "narrow" : null), c);
            }
            else if (c == 0x0E33)
            {
                Add(G(0x0E4D, Tall(b) ? "narrow" : null), 0x0E4D);
                Add(G(0x0E32), 0x0E32);
                above = false; b = 0;
            }
            else if (Below(c))
            {
                Add(G(c, b is 0x0E0D or 0x0E10 ? "small" : null), c);
            }
            else
            {
                ushort g;
                if (c == 0x0E0E && Below(next) && f.Named("doChadathai.short") is { } d) g = d;
                else if (c == 0x0E0F && Below(next) && f.Named("toPatakthai.short") is { } t) g = t;
                else if (char.IsHighSurrogate((char)c) && i + 1 < s.Length) { c = char.ConvertToUtf32((char)c, s[i + 1]); i++; g = G(c); }
                else g = G(c);
                Add(g, c);
                b = c; above = false;
            }
        }
        return o;
    }

    /// <summary>A Thai text's advance in em of the Thai font.</summary>
    public static double Em(string s, bool bold) => Shape(s, bold).Sum(g => g.Advance);
}

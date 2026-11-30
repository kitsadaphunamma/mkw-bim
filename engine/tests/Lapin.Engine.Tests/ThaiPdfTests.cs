using Lapin.Drawing;
using Lapin.Drawing.Export;
using Lapin.Drawing.Views;
using Lapin.Geometry;

namespace Lapin.Engine.Tests;

/// <summary>Thai in a drawing's PDF (MKW BIM): printed as text in the embedded Sarabun, its marks stacked by the font's variants.</summary>
public class ThaiPdfTests
{
    static string Content(byte[] pdf)
    {
        var text = System.Text.Encoding.Latin1.GetString(pdf);
        var at = text.IndexOf("stream\n", StringComparison.Ordinal) + 7;
        var length = int.Parse(System.Text.RegularExpressions.Regex.Match(text, @"/Length (\d+) /Filter /FlateDecode").Groups[1].Value);
        using var z = new System.IO.Compression.ZLibStream(new MemoryStream(pdf, at, length), System.IO.Compression.CompressionMode.Decompress);
        return new StreamReader(z, System.Text.Encoding.Latin1).ReadToEnd();
    }

    [Fact]
    public void The_font_reads_its_glyphs_and_variants()
    {
        var f = ThaiText.Font(false);
        Assert.Equal(1000, f.UnitsPerEm);
        Assert.NotEqual(0, f.Glyph('ก'));
        Assert.NotEqual(0, f.Glyph('A'));
        Assert.NotNull(f.Named("uni0E48.small"));
        Assert.Equal(0.0, f.Advance(f.Glyph('่')));                 // a mark has no advance
        Assert.True(f.Advance(f.Glyph('ก')) > 0.4);
        Assert.Equal(0.7, ThaiText.CapHeight(false), 3);
    }

    [Fact]
    public void A_tone_over_an_upper_vowel_is_raised_and_sara_am_splits()
    {
        var f = ThaiText.Font(false);
        var chan = ThaiText.Shape("ชั้น", false);
        Assert.Equal(new ushort[] { f.Glyph('ช'), f.Glyph('ั'), f.Named("uni0E49.small")!.Value, f.Glyph('น') }, chan.Select(g => g.Glyph).ToArray());
        var nam = ThaiText.Shape("น้ำ", false);
        Assert.Equal(new ushort[] { f.Glyph('น'), f.Glyph('ํ'), f.Named("uni0E49.small")!.Value, f.Glyph('า') }, nam.Select(g => g.Glyph).ToArray());
        // Over a tall consonant the marks shift left; a lone tone stays low.
        Assert.Equal(f.Named("uni0E48.narrow"), ThaiText.Shape("ป่า", false)[1].Glyph);
        Assert.Equal(f.Glyph('่'), ThaiText.Shape("ก่", false)[1].Glyph);
        Assert.Equal("ชั้น", string.Concat(chan.Select(g => g.Text)));
    }

    [Fact]
    public void Thai_text_prints_as_text_in_the_embedded_font()
    {
        var pen = new Pen("TEXT", "#000000", 0.18, null, null);
        pen.Texts.Add(new PenText(new Vec2(10, 10), "แปลนคานพื้นชั้น 1", 3.0, Anchor: "start"));
        pen.Texts.Add(new PenText(new Vec2(10, 20), "SCALE 1:75", 2.5, Anchor: "start"));
        var pdf = PdfWriter.Write([new PaperPage(100, 100, [pen])]);
        var file = System.Text.Encoding.Latin1.GetString(pdf);
        Assert.Contains("/Subtype /Type0 /BaseFont /Sarabun-Regular /Encoding /Identity-H", file);
        Assert.Contains("/FontFile2", file);
        Assert.Contains("/ToUnicode", file);
        Assert.DoesNotContain("Sarabun-Bold", file);
        var content = Content(pdf);
        Assert.Contains("BT /F6 ", content);
        Assert.Matches("<[0-9A-F]{4,}> Tj ET", content);
        Assert.Contains("(SCALE 1:75) Tj", content);                    // Latin alone stays Helvetica
        Assert.DoesNotContain("?", content);
        // A page without Thai has no Thai font.
        var plain = new Pen("TEXT", "#000000", 0.18, null, null);
        plain.Texts.Add(new PenText(new Vec2(10, 10), "EXTERIOR", 2.5));
        Assert.DoesNotContain("Sarabun", System.Text.Encoding.Latin1.GetString(PdfWriter.Write([new PaperPage(100, 100, [plain])])));
    }

    [Fact]
    public void A_thai_text_is_measured_in_the_font_it_prints_in()
    {
        var f = ThaiText.Font(true);
        var w = TextMeasure.Width("ไทย", 3.0, bold: true);
        var expected = (f.Advance(f.Glyph('ไ')) + f.Advance(f.Glyph('ท')) + f.Advance(f.Glyph('ย'))) * 3.0 / ThaiText.CapHeight(true);
        Assert.Equal(expected, w, 6);
        Assert.True(PdfWriter.CanEncode('ก'));
    }
}

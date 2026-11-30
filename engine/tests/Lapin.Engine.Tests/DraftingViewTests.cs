using System.Text.Json.Nodes;
using Lapin.Drafting;
using Lapin.Platform;

namespace Lapin.Engine.Tests;

/// <summary>
/// A 2D drafting view made by the user (MKW BIM: a permit set's sheets brought in from their PDF, a detail drawn by hand):
/// view.create with kind "drafting", no storey, drafting drawn into it and the view placed on a sheet.
/// </summary>
public class DraftingViewTests
{
    [Fact]
    public void A_drafting_view_is_made_drawn_in_and_placed_on_a_sheet()
    {
        var f = new Fixture(new DraftingModule());
        var view = (string)f.Run("view.create", new JsonObject { ["kind"] = "drafting", ["name"] = "AR-301 Elevation 1", ["scale"] = 100 })!["id"]!;
        var v = Views.Find(f.Model, view)!;
        Assert.Equal("drafting", v.Str("kind"));
        Assert.Equal("AR-301 Elevation 1", v.Name);
        f.Run("drafting.draw", new JsonObject { ["viewId"] = view, ["shapes"] = new JsonArray(new JsonObject { ["type"] = "line", ["a"] = new JsonArray(0, 0), ["b"] = new JsonArray(4, 0) }) });
        Assert.NotEmpty(Views.Render(f.Session.Reader, v).Pens);
        var sheet = (string)f.Run("sheet.create", new JsonObject { ["paper"] = "custom", ["paperWidth"] = 420, ["paperHeight"] = 297, ["number"] = "AR-301", ["name"] = "Elevation 1" })!["id"]!;
        f.Run("sheet.addViewport", new JsonObject { ["id"] = sheet, ["viewId"] = view, ["x"] = 210, ["y"] = 148.5 });
        Assert.Single(Sheets.Viewports(f.Model.Get(sheet)!));
    }

    [Fact]
    public void A_drafting_view_has_a_name_of_its_own_when_none_is_given()
    {
        var f = new Fixture(new DraftingModule());
        f.Run("view.create", new JsonObject { ["kind"] = "drafting" });
        var second = (string)f.Run("view.create", new JsonObject { ["kind"] = "drafting" })!["id"]!;
        Assert.Equal("Drafting view 2", Views.Find(f.Model, second)!.Name);
    }
}

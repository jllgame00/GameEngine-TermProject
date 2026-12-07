"""Install the final first visits against the Phase 9D production assets."""
import json
import os
from pathlib import Path
import sys
import traceback

import unreal

ROOT = Path(unreal.Paths.project_dir())
sys.path.insert(0, str(ROOT / "Scripts/Unreal"))
from install_phase6_npc_reactions import GRADES, MONTAGE_ACTIONS, generated, rows, sync_default
from narrative_graph_helpers import G, L, branch, calc, link, pin, ret

SHOP = "/Game/RecordShop/"
NARRATIVE = SHOP + "Data/Narrative/"
SCHEDULE = SHOP + "Data/Schedule/"
CUSTOMERS = SHOP + "Characters/Customers/"
SLOTS = {"D": (4, 2, 2), "E": (5, 4, 2), "F": (6, 5, 3)}
LEGACY = dict(D="E_V1", E="H_V1", F="J_V1")
TABLES = unreal.DataTableFunctionLibrary


def configure(path, kind, properties):
    if kind == unreal.DataTable:
        factory = unreal.DataTableFactory()
        factory.set_editor_property("struct", unreal.load_asset("/Game/DialogueData"))
    else:
        factory = unreal.DataAssetFactory()
        factory.set_editor_property("data_asset_class", kind)
    folder, name = path.rsplit("/", 1)
    asset = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else (
        unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, folder, kind, factory))
    assert asset, path
    for key, value in properties.items():
        asset.set_editor_property(key, value)
    return asset


def create_visit(identity, source, customer_class):
    _, day, order = SLOTS[identity]
    sequence = f"{identity}_Final_V1"
    mood, genre, theme = source["tags"]
    struct = unreal.load_asset("/Game/DialogueData")
    table = configure(NARRATIVE + f"DT_{identity}1_FinalDialogue", unreal.DataTable, {})
    dialogue = [
        dict(Name=f"{sequence}_{i:02d}", DialogueID=f"{sequence}_{i:02d}", Speaker=source["name"],
             Text=line, Mood=mood, MusicPreference=genre, IsEndNode=i == len(source["story"]))
        for i, line in enumerate(source["story"], 1)
    ]
    assert TABLES.fill_data_table_from_json_string(table, json.dumps(dialogue, ensure_ascii=False), struct)
    narrative_kind = unreal.load_class(None, generated(NARRATIVE + "BP_VisitNarrativeDefinition"))
    narrative = configure(NARRATIVE + f"DA_{identity}1_FinalNarrative", narrative_kind, dict(
        SequenceID=sequence, SourceTable=table, OrderedRows=[row["Name"] for row in dialogue],
        TargetMoodOverride=mood, TargetGenreOverride=genre, TargetThemeOverride=theme,
        ReviewStatus="READY", ContentVersion=1, ExitText=source["exit"],
        **{f"Result{grade.title()}Text": value for grade, value in source["fallback"].items()},
    ))
    visit_kind = unreal.load_class(None, generated(SCHEDULE + "BP_CustomerVisitDefinition"))
    visit = configure(SCHEDULE + f"DA_Visit_{identity}_1_Final", visit_kind, dict(
        CustomerID=identity, VisitNumber=1, Day=day, OrderInDay=order,
        CustomerClass=customer_class, IsPlaceholderContent=False, StoryEventID="None", Narrative=narrative,
    ))
    return visit, narrative, table


def add_shelf_notes(flow, visits, authored):
    graph = G.get_graph_editor_by_name(flow, "ResolveVisitShelfClue")
    entry = graph.find_graph_entry_pin().get_owning_node()
    displayed = pin(entry, "DisplayedLine", True)
    visit_pin = pin(entry, "Visit", True)
    candidates = [p.get_owning_node() for p in displayed.list_connected_pins()
                  if p.get_owning_node().get_class().get_name() == "K2Node_FunctionResult"]
    fallback, = [node for node in candidates if
                 str(node.find_execute_pin().list_connected_pins()[0].get_pin_name()) == "else"]
    onward, = fallback.find_execute_pin().list_connected_pins()
    onward.break_pin_links()
    pos = fallback.get_node_pos()
    for i, (identity, visit) in enumerate(visits.items()):
        matches = calc(graph, "EqualEqual_ObjectObject", A=visit_pin, B=visit.get_path_name())
        yes, onward = branch(graph, onward, matches)
        matches.get_owning_node().set_node_pos(unreal.IntPoint(pos.x + 650 * i, pos.y + 220))
        yes.get_owning_node().set_node_pos(unreal.IntPoint(pos.x + 650 * i, pos.y + 20))
        result = ret(graph, yes, ShelfClue="점주 메모 · " + authored[identity]["request"])
        result.set_node_pos(unreal.IntPoint(pos.x + 650 * i + 250, pos.y - 145))
    fallback.set_node_pos(unreal.IntPoint(pos.x + 650 * len(visits), pos.y))
    link(onward, fallback.find_execute_pin())


def update_casts(flow):
    changed = []
    old = unreal.load_class(None, generated(CUSTOMERS + "Customer01/Blueprints/BP_Customer01"))
    common = unreal.load_class(None, generated(CUSTOMERS + "Common/BP_Customer"))
    for source_graph in L.list_graphs(flow):
        graph = G.get_graph_editor(source_graph)
        if not graph:
            continue
        for node in graph.list_all_nodes():
            target = "".join(str(node.get_node_title()).lower().replace("_", "").split())
            if node.get_class().get_name() == "K2Node_DynamicCast" and target == "casttobpcustomer01":
                assert graph.retarget_node_class(node, old, common), (source_graph.get_name(), node.get_name())
                changed.append(source_graph.get_name() + "/" + node.get_name())
    return changed


def main(report):
    unreal.InternationalizationLibrary.set_current_language("en", False)
    authored = json.loads((ROOT / "Scripts/Unreal/phase10_customer_content.json").read_text(encoding="utf-8"))
    catalog_path = ROOT / "Scripts/LLM/catalog.json"
    catalog = json.loads(catalog_path.read_text(encoding="utf-8-sig"))
    assert set(LEGACY.values()) <= catalog["visits"].keys(), "Install against the Phase 9D campaign."
    flow = unreal.load_asset(SHOP + "Core/Flow/BP_GameFlowManager")
    flow_defaults = unreal.get_default_object(flow.generated_class())
    widget = unreal.load_asset(SHOP + "UI/Result/WBP_Result_IntegrationFallback")
    widget_defaults = unreal.get_default_object(widget.generated_class())
    copy = dict(widget_defaults.get_editor_property("RecordAwareReactions"))
    record_table = flow_defaults.get_editor_property("RecordCatalogue").get_editor_property("Table")
    records = {record["RecordID"]: record for record in rows(record_table)}
    assert records.keys() == catalog["records"].keys()
    week = flow_defaults.get_editor_property("WeekSchedule")
    days = list(week.get_editor_property("Days"))
    assert len(days) == 5
    visits, replacements, dirty = {}, {}, []
    report["slots"] = {}
    for identity, (number, day, order) in SLOTS.items():
        source = authored[identity]
        sequence = f"{identity}_Final_V1"
        package = CUSTOMERS + f"Customer{number:02d}/Blueprints/BP_Customer{number:02d}"
        actor_class = unreal.load_class(None, generated(package))
        actor = unreal.get_default_object(actor_class)
        montage_names = {grade: actor.get_editor_property(f"{grade.title()}ReactionMontage").get_name()
                         for grade in GRADES}
        report["slots"][identity] = montage_names
        catalog["generative_actions"][identity] = {grade: MONTAGE_ACTIONS[name]
                                                    for grade, name in montage_names.items()}
        catalog["generative_situations"][sequence] = source["situation"]
        visit, narrative, table = create_visit(identity, source, actor_class)
        visits[identity] = visit
        dirty.extend((table, narrative, visit))
        scheduled_day = days[day - 1]
        ordered = list(scheduled_day.get_editor_property("Visits"))
        assert str(ordered[order - 1].get_editor_property("Narrative").get_editor_property("SequenceID")) == LEGACY[identity]
        ordered[order - 1] = visit
        scheduled_day.set_editor_property("Visits", ordered)
        dirty.append(scheduled_day)
        results, scores = {}, {}
        for rid, record in records.items():
            tags = ("Mood", "Genre", "Theme")
            assert all(record[tag] == catalog["records"][rid][tag.lower()] for tag in tags), rid
            base = sum(record[tag] == target for tag, target in zip(tags, source["tags"], strict=True))
            score = flow_defaults.call_method("ResolveVisitRecommendationScore", args=(base, visit, rid))
            grade = str(flow_defaults.call_method("ClassifyRecommendationScore", args=(score,)))
            scores[rid] = score
            first, tail = source["reactions"][rid]
            ending = "\n\n" + source["exit"]
            music_first = first + " " + tail + ending
            action_first = tail + " " + first + ending
            key = f"{sequence}|{rid}|{grade}"
            copy[key] = music_first
            copy[key + "|ACTION_FIRST"] = action_first
            copy[key + "|NARRATIVE_TAIL"] = tail
            results[rid] = dict(grade=grade, music_first=music_first, action_first=action_first)
        assert [rid for rid, score in scores.items() if score == 3] == [source["best"]], scores
        report.setdefault("scores", {})[identity] = scores
        replacements[LEGACY[identity]] = (sequence, dict(
            customer_id=identity, visit_number=1, day=day, voice=source["voice"],
            story=source["story"], request=source["request"], prior_visit_ids=[], results=results))
    for legacy in LEGACY.values():
        del catalog["generative_situations"][legacy]
    for identity in "HJ":
        del catalog["generative_actions"][identity]
    catalog["visits"] = dict(replacements.get(key, (key, value)) for key, value in catalog["visits"].items())
    assert len(catalog["visits"]) == 11 and sum(len(v["results"]) for v in catalog["visits"].values()) == 132
    report["casts"] = update_casts(flow)
    add_shelf_notes(flow, visits, authored)
    assert L.compile_blueprint(flow)
    assert sync_default(widget, "RecordAwareReactions", copy)
    for asset in (*dirty, flow, widget):
        assert unreal.EditorAssetLibrary.save_loaded_asset(asset, False), asset.get_path_name()
        report["saved"].append(asset.get_path_name())
    output = json.dumps(catalog, ensure_ascii=False, indent=2)
    catalog_path.write_text(output + "\n", encoding="utf-8")


if __name__ == "__main__":
    report = {"pass": False, "saved": []}
    try:
        main(report)
        report["pass"] = True
    except Exception:
        report["fatal"] = traceback.format_exc()
        raise
    finally:
        Path(os.environ["MVP_RESULT"]).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

"""Export approved Production observations and connect the native reaction subsystem."""

import json
import os
from pathlib import Path
import sys
import traceback

import unreal

ROOT = Path(unreal.Paths.project_dir())
sys.path.insert(0, str(ROOT / "Scripts/Unreal"))
from narrative_graph_helpers import G, L, action, branch, byname, calc, call, field, get, link
from narrative_graph_helpers import pin, selfref, splice, struct_field, val, valid
from narrative_validation_support import text_literal
from phase5a_reaction_content import CATALOGUE, VISITS
from phase10_validation_support import CUSTOMERS as FINAL_CUSTOMERS


SHOP = "/Game/RecordShop/"
FLOW = SHOP + "Core/Flow/BP_GameFlowManager"
UI = SHOP + "UI/Result/WBP_Result_IntegrationFallback"
TITLE = SHOP + "UI/Title/WBP_Title"
CUSTOMER = SHOP + "Characters/Customers/Common/BP_Customer"
TABLE = SHOP + "Interaction/Actors/BP_Turntable"
NARRATIVE = SHOP + "Data/Narrative/BP_VisitNarrativeDefinition"
VISIT = SHOP + "Data/Schedule/BP_CustomerVisitDefinition"
NATIVE = "/Script/RecordShop.RecordShopNpcReaction:"
GRADES = ("BEST", "GOOD", "POOR")
MONTAGE_ACTIONS = {
    "AM_HappyHandGesture": "Happy", "AM_ThoughtfulHeadNod": "Nod",
    "AM_ThoughtfulHeadShake": "HeadShake", "AM_Thankful": "Thankful",
    "AM_FistPump": "FistPump", "AM_Clapping": "Clapping", "AM_Angry": "Dissatisfied",
}
NOTICE = "AI 고객 반응에 선곡과 게임 속 방문 기록이 쓰이며, 이 정보는 외부 서비스로 전송될 수 있습니다."
VOICE = {
    "A": "오래된 친구와의 대화를 생각하는 단골. 짧은 하게체.",
    "B": "영상 편집 작업에 집중하는 손님. 구체적인 작업과 다음 행동을 말하는 해요체.",
    "C": "공방과 첫 수업을 준비하는 손님. 자리를 함께 쓰는 사람을 생각하는 해요체.",
    "D": "교대 뒤 혼자 쉴 시간을 찾는 손님. 차분한 합니다체.",
    "E": "친구를 기다리는 손님. 대화할 여유를 생각하는 해요체.",
    "F": "비 오는 날 버스를 기다리는 손님. 움직임에 바로 반응하는 해요체.",
    "G": "엽서를 쓰는 손님. 구체적인 말 한마디를 고르는 해요체.",
    "H": "신문 퍼즐을 푸는 손님. 생각할 여유를 찾는 해요체.",
    "I": "낯선 질감의 전자음을 듣고 싶은 손님. 절제된 해요체.",
    "J": "따라갈 수 있는 재즈를 찾는 손님. 합주의 진행을 짚는 해요체.",
}


def generated(path):
    return path + "." + path.rsplit("/", 1)[1] + "_C"


def rows(table):
    return json.loads(unreal.DataTableFunctionLibrary.export_data_table_to_json_string(table))


def authored_alternate(body, next_action):
    current, separator, exit_text = body.partition("\n\n")
    ending = " " + next_action
    assert current.endswith(ending), (current, next_action)
    return next_action + " " + current.removesuffix(ending) + separator + exit_text


def export_catalog(flow, result_ui):
    catalogue = flow.get_editor_property("RecordCatalogue").get_editor_property("Table")
    table = {row["RecordID"]: row for row in rows(catalogue)}
    assert table.keys() == CATALOGUE.keys()
    select = unreal.load_asset(SHOP + "UI/RecordSelection/WBP_RecordSelect")
    shelf = unreal.get_default_object(select.generated_class())
    records = {}
    for record_id, approved in CATALOGUE.items():
        row = table[record_id]
        keys = ("Title", "Artist", "Genre", "Mood", "Theme", "Energy")
        metadata = [text_literal(row[key]) if key in ("Title", "Artist") else row[key] for key in keys]
        description = str(shelf.call_method("RecordDescription", args=(record_id,)))
        assert (*metadata, description) == tuple(approved), record_id
        records[record_id] = dict(zip([key.lower() for key in keys] + ["description"], [*metadata, description], strict=True))

    visits, previous, alternates, tails, actions = {}, {}, {}, {}, {}
    approved = dict(result_ui.get_editor_property("RecordAwareReactions"))
    for day in flow.get_editor_property("WeekSchedule").get_editor_property("Days"):
        for visit in day.get_editor_property("Visits"):
            customer = str(visit.get_editor_property("CustomerID"))
            actor = unreal.get_default_object(visit.get_editor_property("CustomerClass"))
            slots = {grade: MONTAGE_ACTIONS[actor.get_editor_property(prop).get_name()]
                     for grade, prop in zip(GRADES, ("BestReactionMontage", "GoodReactionMontage",
                                                     "PoorReactionMontage"), strict=True)}
            assert actions.setdefault(customer, slots) == slots, customer
            number = visit.get_editor_property("VisitNumber")
            narrative = visit.get_editor_property("Narrative")
            visit_id = str(narrative.get_editor_property("SequenceID"))
            assert visit_id not in visits
            final = FINAL_CUSTOMERS.get(customer) if visit_id == f"{customer}_Final_V1" else None
            if final:
                request = final["request"]
            else:
                request, *next_actions = VISITS[customer + str(number)]
            dialogue = {row["Name"]: text_literal(row["Text"]) for row in rows(narrative.get_editor_property("SourceTable"))}
            story = [dialogue[str(key)] for key in narrative.get_editor_property("OrderedRows")]
            # The selected records and completed history are the only sources of LP titles.
            story = [line for line in story if line and not any(record["title"] in line for record in records.values())]

            prior = previous.setdefault(customer, [])
            assert len(prior) == number - 1
            results = {}
            for record_id in records:
                keys = [f"{visit_id}|{record_id}|{grade}" for grade in GRADES]
                key, = [key for key in keys if key in approved]
                grade = key.rsplit("|", 1)[1]
                original = approved[key]
                tail = final["reactions"][record_id][1] if final else next_actions[GRADES.index(grade)]
                alternate = authored_alternate(original, tail)
                tails[key + "|NARRATIVE_TAIL"] = tail
                assert original != alternate
                results[record_id] = dict(grade=grade, music_first=original, action_first=alternate)
                if key + "|POOR" in approved:
                    results[record_id]["music_first_after_poor"] = approved[key + "|POOR"]
                if number == 1:
                    alternates[key] = alternate
            visits[visit_id] = dict(customer_id=customer, visit_number=number, day=visit.get_editor_property("Day"),
                                   voice=final["voice"] if final else VOICE[customer], story=story, request=request,
                                   prior_visit_ids=prior.copy(), results=results)
            prior.append(visit_id)
    assert len(visits) == 11 and sum(len(visit["results"]) for visit in visits.values()) == 132
    assert len(alternates) == 72
    return dict(records=records, visits=visits, generative_actions=actions), alternates, tails


def insert(g, after, method, **values):
    node = call(g, NATIVE + method)
    for name, value in values.items():
        if hasattr(value, "is_valid"):
            link(value, pin(node, name))
        else:
            val(pin(node, name), value)
    position = after.get_owning_node().get_node_pos()
    node.set_node_pos(unreal.IntPoint(position.x + 210, position.y + 170))
    splice(after, node)


def node_named(graph, title):
    node, = [node for node in graph.list_all_nodes() if str(node.get_node_title()).replace(" ", "") == title]
    return node


def install_flow(flow):
    string = L.get_basic_type_by_name("string")
    assert L.add_member_variable(flow, "NpcRecordTitles", L.get_map_type(string, string))
    assert L.compile_blueprint(flow)

    graph = G.get_graph_editor_by_name(flow, "StartListeningWindow")
    animation = node_named(graph, "StartCustomerListening")
    incoming, = animation.find_execute_pin().list_connected_pins()
    incoming.break_pin_links()
    active = get(graph, "ActiveVisit")
    end, no_visit = valid(graph, active, incoming)
    turntable = get(graph, "TurntableRef")
    end, no_turntable = valid(graph, turntable, end)
    ready = calc(graph, "BooleanAND", A=get(graph, "TutorialComplete"), B=get(graph, "RawScoreAvailable"))
    ready = calc(graph, "BooleanAND", A=ready, B=field(graph, turntable, "HasRecord", generated(TABLE)))
    end, not_ready = branch(graph, end, ready)
    narrative = call(graph, generated(FLOW) + ":GetActiveNarrativeDefinition")
    definition = pin(narrative, "Narrative", True)
    end, no_definition = valid(graph, definition, end)
    current = field(graph, turntable, "CurrentRecord", generated(TABLE))
    split = action(graph, "Break ST Record Data", [current])
    link(current, pin(split, "ST_RecordData"))
    classifier = call(graph, generated(FLOW) + ":ClassifyRecommendationScore")
    link(get(graph, "RawRecommendationScore"), pin(classifier, "Score"))
    link(end, animation.find_execute_pin())
    insert(graph, end, "BeginNpcReaction",
           Flow=selfref(graph),
           VisitId=field(graph, definition, "SequenceID", generated(NARRATIVE)),
           CustomerId=field(graph, active, "CustomerID", generated(VISIT)),
           VisitNumber=field(graph, active, "VisitNumber", generated(VISIT)),
           RecordId=struct_field(split, "RecordID"), Grade=pin(classifier, "Result", True),
           RecordTitles=get(graph, "NpcRecordTitles"))
    for bypass in (no_visit, no_turntable, not_ready, no_definition):
        link(bypass, animation.find_execute_pin())

    graph = G.get_graph_editor_by_name(flow, "EndListeningWindow")
    stop, = [node for node in graph.list_all_nodes()
             if node.find_input_pin("ListeningEndRequested").is_valid()]
    insert(graph, stop.find_then_pin(), "FinishNpcReaction", Flow=selfref(graph))

    graph = G.get_graph_editor_by_name(flow, "EventGraph")
    # Natural track finish reaches this production Result entry directly.
    insert(graph, node_named(graph, "SetRecordDisplay").find_then_pin(),
           "FinishNpcReaction", Flow=selfref(graph))
    for name, new_session in (("ClearNarrativeVisitContext", False), ("BeginFrontEndTravel", True)):
        graph = G.get_graph_editor_by_name(flow, name)
        insert(graph, graph.find_graph_entry_pin(), "ResetNpcReaction", Flow=selfref(graph),
               bNewSession=str(new_session).lower())
    assert L.compile_blueprint(flow)


def install_result(widget):
    graph = G.get_graph_editor_by_name(widget, "RecordAwareReaction")
    entry = graph.find_graph_entry_pin().get_owning_node()
    map_find, = [
        node for node in graph.list_all_nodes()
        if str(node.get_node_title()) == "Find"
        and any(str(p.get_owning_node().get_node_title()).replace(" ", "") == "Branch"
                and p.get_owning_node().get_name() == "K2Node_IfThenElse_3"
                for p in pin(node, "ReturnValue", True).list_connected_pins())
    ]
    key, = pin(map_find, "Key").list_connected_pins()
    lookup = call(graph, "/Script/Engine.BlueprintMapLibrary.Map_Find")
    link(get(graph, "RecordAwareReactions"), pin(lookup, "TargetMap"))
    link(calc(graph, "Concat_StrStr", A=key, B="|ACTION_FIRST"), pin(lookup, "Key"))
    visit, = [pin(node, "SequenceID", True) for node in graph.list_all_nodes() if node.find_output_pin("SequenceID").is_valid()]
    record, = [struct_field(node, "RecordID") for node in graph.list_all_nodes()
               if any(str(p.get_pin_name()).startswith("RecordID_") for p in node.list_output_pins())]

    returns = [node for node in graph.list_all_nodes() if node.get_class().get_name() == "K2Node_FunctionResult"]
    changed = 0
    for node in returns:
        dest = pin(node, "Text")
        source = dest.list_connected_pins()
        if not node.find_execute_pin().list_connected_pins() or len(source) != 1 or source[0].get_owning_node() == entry:
            continue
        resolution = call(graph, NATIVE + "ResolveNpcReaction")
        for name, value in dict(VisitId=visit, RecordId=record, Grade=pin(entry, "Grade", True),
                                Fallback=source[0], Heading=pin(entry, "Heading", True),
                                ActionFirst=pin(lookup, "Value", True)).items():
            link(value, pin(resolution, name))
        pos = node.get_node_pos()
        resolution.set_node_pos(unreal.IntPoint(pos.x - 205, pos.y - 105))
        dest.break_pin_links()
        link(pin(resolution, "ReturnValue", True), dest)
        changed += 1
    assert changed == 4, changed
    assert L.compile_blueprint(widget)


def install_generative_flow(flow):
    graph = G.get_graph_editor_by_name(flow, "StartListeningWindow")
    old_request = node_named(graph, "BeginNpcReaction")
    animation = node_named(graph, "StartCustomerListening")
    gate = byname(graph, "K2Node_MacroInstance_0")
    old_gate, = pin(gate, "Is Valid", True).list_connected_pins()
    assert old_gate.get_owning_node().get_name() == "K2Node_MacroInstance_1"
    added = graph.list_all_nodes()
    discard = [node for node in added if node.get_name() in {
        "K2Node_MacroInstance_1", "K2Node_MacroInstance_2", "K2Node_MacroInstance_3",
        "K2Node_IfThenElse_1", "K2Node_CommutativeAssociativeBinaryOperator_0",
        "K2Node_CommutativeAssociativeBinaryOperator_1", "K2Node_BreakStruct_0", "K2Node_Self_1",
        *(f"K2Node_VariableGet_{index}" for index in range(2, 13)),
        "K2Node_CallFunction_5", "K2Node_CallFunction_6", old_request.get_name(),
    }]
    assert len(discard) == 22, len(discard)
    graph.remove_nodes(discard)
    link(pin(gate, "Is Valid", True), animation.find_execute_pin())

    graph = G.get_graph_editor_by_name(flow, "EventGraph")
    turntable = get(graph, "TurntableRef")
    current = field(graph, turntable, "CurrentRecord", generated(TABLE))
    split = action(graph, "Break ST Record Data", [current])
    link(current, pin(split, "ST_RecordData"))
    record_id = struct_field(split, "RecordID")
    insert(graph, node_named(graph, "SetRecord").find_then_pin(), "InvalidateNpcSelection",
           Flow=selfref(graph), RecordId=record_id)

    active = get(graph, "ActiveVisit")
    end, _ = valid(graph, active, node_named(graph, "SetRawScoreAvailable").find_then_pin())
    end, _ = branch(graph, end, get(graph, "TutorialComplete"))
    narrative = call(graph, generated(FLOW) + ":GetActiveNarrativeDefinition")
    definition = pin(narrative, "Narrative", True)
    end, _ = valid(graph, definition, end)
    classifier = call(graph, generated(FLOW) + ":ClassifyRecommendationScore")
    link(get(graph, "RawRecommendationScore"), pin(classifier, "Score"))
    begin = call(graph, NATIVE + "BeginNpcReaction")
    for name, value in dict(
        Flow=selfref(graph), VisitId=field(graph, definition, "SequenceID", generated(NARRATIVE)),
        CustomerId=field(graph, active, "CustomerID", generated(VISIT)),
        VisitNumber=field(graph, active, "VisitNumber", generated(VISIT)), RecordId=record_id,
        Grade=pin(classifier, "Result", True), RecordTitles=get(graph, "NpcRecordTitles"),
    ).items():
        link(value, pin(begin, name))
    link(end, begin.find_execute_pin())
    assert L.compile_blueprint(flow)


def install_generative_result(widget):
    graph = G.get_graph_editor_by_name(widget, "RecordAwareReaction")
    previous = [node for node in graph.list_all_nodes() if str(node.get_node_title()).replace(" ", "") == "ResolveNpcReaction"]
    assert len(previous) == 4
    alternate, = pin(previous[0], "ActionFirst").list_connected_pins()
    suffix, = pin(alternate.get_owning_node(), "Key").list_connected_pins()
    key, = pin(suffix.get_owning_node(), "A").list_connected_pins()
    tails = call(graph, "/Script/Engine.BlueprintMapLibrary.Map_Find")
    link(get(graph, "RecordAwareReactions"), pin(tails, "TargetMap"))
    link(calc(graph, "Concat_StrStr", A=key, B="|NARRATIVE_TAIL"), pin(tails, "Key"))
    for node in previous:
        replacement = call(graph, NATIVE + "ResolveNpcResult")
        replacement.set_node_pos(node.get_node_pos())
        for name in ("VisitId", "RecordId", "Grade", "Fallback", "Heading", "ActionFirst"):
            source, = pin(node, name).list_connected_pins()
            link(source, pin(replacement, name))
        link(pin(tails, "Value", True), pin(replacement, "NarrativeTail"))
        old = pin(node, "ReturnValue", True)
        destination, = old.list_connected_pins()
        old.break_pin_links()
        link(pin(replacement, "ReturnValue", True), destination)
    graph.remove_nodes(previous)
    assert L.compile_blueprint(widget)


def install_generative_animation(customer):
    graph = G.get_graph_editor_by_name(customer, "PlayCustomerReaction")
    grade = pin(graph.find_graph_entry_pin().get_owning_node(), "ResultType", True)
    for label in ("Best", "Good", "Poor"):
        original = get_reaction_montage(graph, label)
        consumers = original.list_connected_pins()
        selected = call(graph, NATIVE + "ResolveNpcMontage")
        original.break_pin_links()
        link(original, pin(selected, "Fallback"))
        link(grade, pin(selected, "Grade"))
        link(selfref(graph), pin(selected, "Customer"))
        result = pin(selected, "ReturnValue", True)
        for dest in consumers:
            link(result, dest)
    assert L.compile_blueprint(customer)


def get_reaction_montage(graph, label):
    name = label + "ReactionMontage"
    node, = [node for node in graph.list_all_nodes() if node.find_output_pin(name).is_valid()]
    return pin(node, name, True)


def title_notice_widget(title):
    tree, = [obj for obj in unreal.ObjectIterator(unreal.WidgetTree) if obj.get_outer() == title]
    status, = [obj for obj in unreal.ObjectIterator(unreal.RichTextBlock)
               if obj.get_outer() == tree and obj.get_name() == "ScoreStatus"]
    return status


def add_title_notice(title, status):
    status.set_text(NOTICE)
    font = unreal.load_asset(SHOP + "UI/Fonts/NanumGothic_Font")
    status.set_default_font(unreal.SlateFontInfo(font_object=font, typeface_font_name="Default", size=15))
    status.set_visibility(unreal.SlateVisibility.SELF_HIT_TEST_INVISIBLE)
    status.set_auto_wrap_text(True)
    assert L.compile_blueprint(title)


def sync_default(bp, variable, expected):
    defaults = unreal.get_default_object(bp.generated_class())
    if dict(defaults.get_editor_property(variable)) == expected:
        return False
    defaults.set_editor_property(variable, expected)
    assert dict(defaults.get_editor_property(variable)) == expected
    return True


def main(result):
    unreal.InternationalizationLibrary.set_current_language("en", False)
    flow, widget, title = (unreal.load_asset(path) for path in (FLOW, UI, TITLE))
    customer_asset = unreal.load_asset(CUSTOMER)
    data, alternates, tails = export_catalog(unreal.get_default_object(flow.generated_class()),
                                             unreal.get_default_object(widget.generated_class()))
    output = ROOT / "Scripts/LLM/catalog.json"
    existing = json.loads(output.read_text(encoding="utf-8-sig"))
    assert set(data["visits"]) == set(existing["generative_situations"])
    dirty = set()
    if "NpcRecordTitles" not in list(map(str, L.list_member_variable_names(flow, False))):
        install_flow(flow)
        dirty.add(FLOW)
    graph = G.get_graph_editor_by_name(widget, "RecordAwareReaction")
    if not any(node.find_input_pin("ActionFirst").is_valid() for node in graph.list_all_nodes()):
        install_result(widget)
        dirty.add(UI)
    graph = G.get_graph_editor_by_name(flow, "StartListeningWindow")
    if any(str(node.get_node_title()).replace(" ", "") == "BeginNpcReaction" for node in graph.list_all_nodes()):
        install_generative_flow(flow)
        dirty.add(FLOW)
    graph = G.get_graph_editor_by_name(widget, "RecordAwareReaction")
    if not any(node.find_input_pin("NarrativeTail").is_valid() for node in graph.list_all_nodes()):
        install_generative_result(widget)
        dirty.add(UI)
    graph = G.get_graph_editor_by_name(customer_asset, "PlayCustomerReaction")
    if not any(node.find_input_pin("Fallback").is_valid() for node in graph.list_all_nodes()):
        install_generative_animation(customer_asset)
        dirty.add(CUSTOMER)
    status = title_notice_widget(title)
    if str(status.get_text()) != NOTICE:
        add_title_notice(title, status)
        dirty.add(TITLE)

    titles = {key: record["title"] for key, record in data["records"].items()}
    defaults = unreal.get_default_object(widget.generated_class())
    copy = {key: body for key, body in dict(defaults.get_editor_property("RecordAwareReactions")).items()
            if key.split("|", 1)[0] not in data["visits"]
            or not key.endswith(("|ACTION_FIRST", "|NARRATIVE_TAIL"))}
    copy.update({key + "|ACTION_FIRST": body for key, body in alternates.items()})
    copy.update(tails)
    if sync_default(flow, "NpcRecordTitles", titles):
        dirty.add(FLOW)
    if sync_default(widget, "RecordAwareReactions", copy):
        dirty.add(UI)
    for path, asset in ((UI, widget), (TITLE, title), (FLOW, flow), (CUSTOMER, customer_asset)):
        if path not in dirty:
            continue
        assert unreal.EditorAssetLibrary.save_loaded_asset(asset, False), asset.get_path_name()
        result["saved"].append(asset.get_path_name())
    exported = existing | data
    if exported != existing:
        output.write_text(json.dumps(exported, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    result["catalogue"] = dict(records=len(data["records"]), visits=len(data["visits"]), decisions=sum(len(visit["results"]) for visit in data["visits"].values()))
    result["montage_actions"] = data["generative_actions"]


if __name__ == "__main__":
    result = {"complete": False, "pass": False, "saved": []}
    try:
        main(result)
        result["pass"] = True
    except Exception:
        result["fatal"] = traceback.format_exc()
    result["complete"] = True
    Path(os.environ["MVP_RESULT"]).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

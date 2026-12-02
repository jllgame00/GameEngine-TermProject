"""Install the authored compromises after base scoring and retain the A1 approved sequence."""

import unreal

from narrative_graph_helpers import (
    G, L, action, branch, calc, call, evgraph, field, fn, get, inputs,
    layout, link, outputs, pin, ret, struct_field, val, valid,
)
from phase3_recommendation import A1_SHELF_NOTE, ALTERNATIVES

FLOW = '/Game/RecordShop/Core/Flow/BP_GameFlowManager'
FC = FLOW + '.BP_GameFlowManager_C'
VISIT = '/Game/RecordShop/Data/Schedule/BP_CustomerVisitDefinition.BP_CustomerVisitDefinition_C'
TURNTABLE = '/Game/RecordShop/Interaction/Actors/BP_Turntable.BP_Turntable_C'
RESULT = '/Game/RecordShop/UI/Result/WBP_Result_IntegrationFallback'


def matching_visit(graph, visit, customer_id, number):
    customer = field(graph, visit, 'CustomerID', VISIT)
    current = field(graph, visit, 'VisitNumber', VISIT)
    return calc(graph, 'BooleanAND',
                A=calc(graph, 'EqualEqual_NameName', A=customer, B=customer_id),
                B=calc(graph, 'EqualEqual_IntInt', A=current, B=number))


def install_phase3_recommendation():
    bp = unreal.load_asset(FLOW)
    integer = L.get_basic_type_by_name('int')
    name = L.get_basic_type_by_name('name')
    text = L.get_basic_type_by_name('text')
    visit_type = L.get_object_reference_type(unreal.load_class(None, VISIT))

    graph = fn(bp, 'ResolveVisitRecommendationScore')
    args = inputs(graph, [('BaseScore', integer), ('Visit', visit_type), ('RecordID', name)])
    outputs(graph, [('Score', integer)])
    graph.set_is_pure_function(True)
    valid_visit, no_visit = valid(graph, args['Visit'], graph.find_graph_entry_pin())
    ret(graph, no_visit, Score=args['BaseScore'])
    eligible, unchanged = branch(graph, valid_visit,
                                 calc(graph, 'EqualEqual_IntInt', A=args['BaseScore'], B=1))
    ret(graph, unchanged, Score=args['BaseScore'])
    for customer, number, record in ALTERNATIVES:
        visit_match = matching_visit(graph, args['Visit'], customer, number)
        record_match = calc(graph, 'EqualEqual_NameName', A=args['RecordID'], B=record)
        chosen, eligible = branch(graph, eligible,
                                  calc(graph, 'BooleanAND', A=visit_match, B=record_match))
        ret(graph, chosen, Score=2)
    ret(graph, eligible, Score=args['BaseScore'])
    layout(graph)

    graph = fn(bp, 'ResolveVisitShelfClue')
    args = inputs(graph, [('DisplayedLine', text), ('Visit', visit_type)])
    outputs(graph, [('ShelfClue', text)])
    graph.set_is_pure_function(True)
    valid_visit, no_visit = valid(graph, args['Visit'], graph.find_graph_entry_pin())
    ret(graph, no_visit, ShelfClue=args['DisplayedLine'])
    first, other = branch(graph, valid_visit, matching_visit(graph, args['Visit'], 'A', 1))
    ret(graph, first, ShelfClue=A1_SHELF_NOTE)
    ret(graph, other, ShelfClue=args['DisplayedLine'])
    layout(graph)
    assert L.compile_blueprint(bp)

    event = evgraph(bp)
    score_setter, = [n for n in event.list_all_nodes() if str(n.get_node_title()) == 'Set RawRecommendationScore']
    score_pin = pin(score_setter, 'RawRecommendationScore')
    previous, = score_pin.list_connected_pins()
    if str(previous.get_owning_node().get_node_title()).replace(' ', '') != 'ResolveVisitRecommendationScore':
        record = field(event, get(event, 'TurntableRef'), 'CurrentRecord', TURNTABLE)
        split = action(event, 'Break ST Record Data', [record])
        link(record, pin(split, 'ST_RecordData'))
        scoring = call(event, FC + ':ResolveVisitRecommendationScore')
        link(get(event, 'ActiveVisit'), pin(scoring, 'Visit'))
        link(struct_field(split, 'RecordID'), pin(scoring, 'RecordID'))
        link(previous, pin(scoring, 'BaseScore'))
        score_pin.break_pin_links()
        link(pin(scoring, 'Score', True), score_pin)
        anchor = score_setter.get_node_pos()
        scoring.set_node_pos(unreal.IntPoint(anchor.x - 360, anchor.y + 265))

    clue_setter, = [n for n in event.list_all_nodes() if str(n.get_node_title()) == 'Set RecordShelfDialogueQuote']
    clue_pin = pin(clue_setter, 'RecordShelfDialogueQuote')
    previous, = clue_pin.list_connected_pins()
    if str(previous.get_owning_node().get_node_title()).replace(' ', '') != 'ResolveVisitShelfClue':
        clue = call(event, FC + ':ResolveVisitShelfClue')
        link(get(event, 'ActiveVisit'), pin(clue, 'Visit'))
        link(previous, pin(clue, 'DisplayedLine'))
        clue_pin.break_pin_links()
        link(pin(clue, 'ShelfClue', True), clue_pin)
        anchor = clue_setter.get_node_pos()
        clue.set_node_pos(unreal.IntPoint(anchor.x - 390, anchor.y + 210))

    assert L.compile_blueprint(bp)
    assert unreal.EditorAssetLibrary.save_loaded_asset(bp, False)
    return bp.get_path_name()


def install_phase3_result_score_label():
    bp = unreal.load_asset(RESULT)
    graph = G.get_graph_editor_by_name(bp, 'SetRawScoreDisplay')
    setter, = [node for node in graph.list_all_nodes() if str(node.get_node_title()) == 'SetText'
               and any(str(linked.get_pin_name()) == 'ResultOutcome'
                       for linked in pin(node, 'self').list_connected_pins())]
    text, = pin(setter, 'InText').list_connected_pins()
    target = pin(text.get_owning_node(), 'InString')
    value, = target.list_connected_pins()
    if str(value.get_owning_node().get_node_title()) != 'Replace':
        target.break_pin_links()
        for original, replacement in [('취향 ', '추천 '), (' 일치', '점')]:
            node = call(graph, '/Script/Engine.KismetStringLibrary.Replace')
            link(value, pin(node, 'SourceString'))
            val(pin(node, 'From'), original)
            val(pin(node, 'To'), replacement)
            value = pin(node, 'ReturnValue', True)
        link(value, target)
        layout(graph)
    assert L.compile_blueprint(bp)
    assert unreal.EditorAssetLibrary.save_loaded_asset(bp, False)
    return bp.get_path_name()

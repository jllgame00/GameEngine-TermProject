"""Update the two Credits body literals without rebuilding the ending graph."""

import json
import os
import sys
from pathlib import Path

import unreal

project = Path(unreal.Paths.project_dir())
scripts = project / 'Scripts' / 'Unreal'
sys.path.insert(0, str(scripts))
from mvp_graph_helpers import G, L, pin, val
from narrative_validation_support import text_literal

data = json.loads((scripts / 'ending_content.json').read_text(encoding='utf-8'))
flow_path = '/Game/RecordShop/Core/Flow/BP_GameFlowManager'
flow = unreal.load_asset(flow_path)
assert flow, flow_path
graph = G.get_graph_editor_by_name(flow, 'RefreshEndingPresentation')
changes = []
for index in (5, 7):
    page = data['pages'][index]
    title = page['title']
    matches = []
    for node in graph.list_all_nodes():
        title_pin = node.find_input_pin('Title')
        if title_pin.is_valid() and text_literal(title_pin.get_pin_value() or '') == title:
            matches.append(node)
    assert len(matches) == 1, (title, len(matches))
    body_pin = pin(matches[0], 'Body')
    assert not body_pin.list_connected_pins(), title
    changes.append((index, title, body_pin, page['body']))

changed = []
for index, title, body_pin, expected in changes:
    if text_literal(body_pin.get_pin_value() or '') != expected:
        body_literal = json.dumps(expected, ensure_ascii=False)
        val(body_pin, f'NSLOCTEXT("RecordShopCredits", "Page{index}Body", {body_literal})')
        actual = body_pin.get_pin_value()
        assert text_literal(actual or '') == expected, (title, actual)
        changed.append(title)

if changed:
    assert L.compile_blueprint(flow), flow_path
    assert unreal.EditorAssetLibrary.save_loaded_asset(flow, False), flow_path

result = {'complete': True, 'pass': True, 'verified_pages': [item[1] for item in changes],
          'updated_pages': changed, 'saved': [flow_path] if changed else []}
if path := os.environ.get('MVP_RESULT'):
    Path(path).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
unreal.log(f'Phase 4 Credits: {result}')

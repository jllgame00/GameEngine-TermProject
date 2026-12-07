"""Polish two narrative widget trees without changing their graphs or inputs."""
import json
import os
from pathlib import Path
import sys
import traceback
import unreal as u

project=Path(u.Paths.project_dir()).resolve()
assert project==Path(os.environ["PHASE8C_PROJECT"]).resolve() and project.parent.name=="Phase8D"
sys.path.insert(0,str(project/"Scripts/Unreal"))
from polish_phase8b_narrative import L, H, action, card, graph_signature, order, reparent, source_widget, stack, type_style, widget_map
from phase8b_ui_theme import BRASS, DEEP_TEAL, INK, PAPER, rounded_brush


def panel(widget,anchors,padding,radius):
    card(widget,PAPER,BRASS,padding,anchors)
    widget.set_brush(rounded_brush(PAPER,radius,BRASS,.988,.8))


def dialogue(bp,w):
    surface=w["DialoguePanel"]
    panel(surface,(.184,.816,.947),(23,12,19,13),4)
    column=w["DialogueLayout"]
    row=source_widget(bp,u.HorizontalBox,"DialogueBodyActions",column)
    area=w["DialogueReadingBounds"]
    reparent(area,row)
    reparent(w["Next"],row)
    order(row,[area,w["Next"]])
    order(column,[w["Speaker"],row])
    area.set_max_desired_height(146)
    area.slot.set_size(u.SlateChildSize(1,u.SlateSizeRule.FILL))
    area.slot.set_padding(u.Margin(0,0,20,0))
    area.slot.set_vertical_alignment(u.VerticalAlignment.V_ALIGN_FILL)
    w["Next"].slot.set_vertical_alignment(u.VerticalAlignment.V_ALIGN_BOTTOM)
    w["Next"].slot.set_horizontal_alignment(H.H_ALIGN_RIGHT)
    action(w["Next"])
    w["NextLabel"].set_min_desired_width(68)
    type_style(w["Speaker"],19,DEEP_TEAL,30,1.02)
    stack(w["Speaker"],5)
    type_style(w["DialogueText"],24,INK,0,1.19)
    stack(row)
    assert w["DialogueReadingScroll"].get_parent()==area
    assert w["DialogueText"].get_parent()==w["DialogueReadingScroll"]
    assert w["Next"].get_parent()==row


def result(bp,w):
    panel(w["ResultPanel"],(.032,.328,.947),(19,13,17,15),4)
    type_style(w["RecordTitle"],27,INK,3,1.06)
    stack(w["RecordTitle"],6)
    w["ResultBrassRuleSize"].set_height_override(1)
    stack(w["ResultBrassRuleSize"],7)
    w["ResultReadingBounds"].set_max_desired_height(185)
    type_style(w["ResultReaction"],22,INK,0,1.19)
    stack(w["ResultReadingBounds"],8)
    type_style(w["ResultOutcome"],18,DEEP_TEAL,5,1.06)
    stack(w["ResultOutcome"],8)
    action(w["Continue"])
    stack(w["Continue"],horizontal=H.H_ALIGN_LEFT)
    assert w["ResultReaction"].get_parent()==w["ResultReadingScroll"]
    assert w["Continue"].get_parent()==w["ResultLayout"]


info={"complete":True,"pass":False,"widgets":{}}
try:
    for path,apply in (("Dialogue/WBP_Dialogue",dialogue),("Result/WBP_Result_IntegrationFallback",result)):
        bp=u.load_asset("/Game/RecordShop/UI/"+path)
        before=graph_signature(bp)
        widgets=widget_map(bp)
        apply(bp,widgets)
        assert L.compile_blueprint(bp),path
        assert graph_signature(bp)==before,path
        after=widget_map(bp)
        assert all(after[name]==widget for name,widget in widgets.items()),path
        assert u.EditorAssetLibrary.save_loaded_asset(bp,False),path
        info["widgets"][path]={"graph_sha256":before,"preserved_widgets":len(widgets)}
    info["pass"]=True
except Exception:
    info["fatal"]=traceback.format_exc()
Path(os.environ["MVP_RESULT"]).write_text(json.dumps(info,indent=2),encoding="utf8")

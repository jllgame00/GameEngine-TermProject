"""Author the five narrative widgets in an isolated Phase 8B project using Unreal Editor."""

import hashlib
import json
import os
from pathlib import Path
import sys
import traceback

import unreal


SOURCE = Path(__file__).resolve().parent
sys.path.insert(0, str(SOURCE))
from day_graph_helpers import G, L
from phase2_ui_style import FONT, widget_map

from phase8b_ui_theme import AMBER, BRASS, DEEP_TEAL as TEAL_INK, INK, PAPER, TEAL, WALNUT, rounded_brush, slate as tint


H = unreal.HorizontalAlignment
AUTO = unreal.SlateChildSize(1, unreal.SlateSizeRule.AUTOMATIC)


def brush(fill, edge, width=1, radius=2, alpha=1):
    return rounded_brush(fill, radius, edge, alpha, width)


def type_style(widget,size,ink,spacing=0,leading=1,wrap=True):
    font=unreal.SlateFontInfo(font_object=unreal.load_asset(FONT),typeface_font_name='Default',size=size)
    font.set_editor_property('letter_spacing',spacing)
    if isinstance(widget,unreal.RichTextBlock):
        widget.set_default_font(font);widget.set_default_color_and_opacity(tint(ink))
    else:
        assert isinstance(widget,unreal.TextBlock),widget.get_name()
        widget.set_font(font);widget.set_color_and_opacity(tint(ink))
    widget.set_auto_wrap_text(wrap)
    widget.set_editor_property('line_height_percentage',leading)
    if wrap:
        widget.set_editor_property('wrapping_policy',unreal.TextWrappingPolicy.ALLOW_PER_CHARACTER_WRAPPING)


def stack(widget,bottom=0,top=0,horizontal=H.H_ALIGN_FILL):
    slot=widget.slot;assert isinstance(slot,unreal.VerticalBoxSlot),widget.get_name()
    slot.set_padding(unreal.Margin(0,top,0,bottom));slot.set_size(AUTO);slot.set_horizontal_alignment(horizontal)


def card(panel,fill,edge,padding,anchors=None):
    panel.set_brush(brush(fill,edge,1,2,.985));panel.set_brush_color(unreal.LinearColor(1,1,1,1));panel.set_padding(unreal.Margin(*padding))
    if anchors:
        left,right,bottom=anchors;slot=panel.slot
        slot.set_anchors(unreal.Anchors(unreal.Vector2D(left,bottom),unreal.Vector2D(right,bottom)))
        slot.set_alignment(unreal.Vector2D(0,1));slot.set_offsets(unreal.Margin(0,0,0,0));slot.set_auto_size(True)


def action(button,mode='teal'):
    variants={'teal':((TEAL_INK,TEAL),(WALNUT,AMBER),(INK,BRASS),PAPER),
              'amber':((AMBER,AMBER),(PAPER,BRASS),(BRASS,BRASS),INK),
              'paper':((PAPER,BRASS),(AMBER,AMBER),(BRASS,BRASS),INK),
              'dark':((WALNUT,BRASS),(TEAL,BRASS),(INK,BRASS),PAPER)}
    normal,hover,pressed,text=variants[mode];style=button.get_editor_property('widget_style')
    for key,colors in (('normal',normal),('hovered',hover),('pressed',pressed),('disabled',(INK,BRASS))):
        style.set_editor_property(key,brush(*colors,1,2))
    style.set_editor_property('normal_padding',unreal.Margin(15,6,15,7));style.set_editor_property('pressed_padding',unreal.Margin(15,7,15,6))
    button.set_style(style);button.set_background_color(unreal.LinearColor(1,1,1,1))
    label=button.get_content();type_style(label,19,text,5,1,False);label.set_editor_property('justification',unreal.TextJustify.CENTER)


def source_widget(bp,kind,name,parent):
    editor=unreal.EditorUtilityLibrary;widget=editor.find_source_widget_by_name(bp,name)
    if not widget:
        widget=editor.add_source_widget(bp,kind,name,parent.get_name())
    assert isinstance(widget,kind) and widget.get_parent()==parent, (name,kind,parent.get_name())
    return widget


def reparent(widget,panel):
    if widget.get_parent()!=panel:
        widget.remove_from_parent();assert panel.add_child(widget),widget.get_name()


def order(parent,children):
    if [parent.get_child_at(i) for i in range(parent.get_children_count())]==children:
        return
    assert {parent.get_child_at(i).get_name() for i in range(parent.get_children_count())}=={w.get_name() for w in children},parent.get_name()
    for w in children:
        w.remove_from_parent();assert parent.add_child(w)


def reading_area(bp,column,body,name,maximum):
    box=source_widget(bp,unreal.SizeBox,name+'Bounds',column);box.set_max_desired_height(maximum)
    scroll=source_widget(bp,unreal.ScrollBox,name+'Scroll',box)
    scroll.set_editor_property('orientation',unreal.Orientation.ORIENT_VERTICAL)
    scroll.set_scrollbar_thickness(unreal.Vector2D(5,5))
    scroll.set_scrollbar_padding(unreal.Margin(5,0,0,0))
    scroll.set_allow_overscroll(False)
    reparent(body,scroll);body.slot.set_padding(unreal.Margin(0,0,5,0))
    return box


def rule(bp,column,name):
    box=source_widget(bp,unreal.SizeBox,name+'Size',column);box.set_height_override(2)
    border=source_widget(bp,unreal.Border,name,box)
    border.set_brush(brush(BRASS,BRASS,0,0));border.set_brush_color(unreal.LinearColor(1,1,1,1))
    box.set_visibility(unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    return box


def title(bp,w):
    panel=w['ResultPanel'];column=w['ResultLayout']
    card(panel,WALNUT,BRASS,(29,23,29,25),(.064,.407,.87))
    line=rule(bp,column,'TitleBrassRule')
    actions=source_widget(bp,unreal.HorizontalBox,'TitleActions',column)
    for name,mode in (('Continue','amber'),('Quit','dark')):
        button=w[name];reparent(button,actions);action(button,mode)
        button.slot.set_padding(unreal.Margin(0 if name=='Continue' else 10,0,0,0))
        button.slot.set_size(unreal.SlateChildSize(1,unreal.SlateSizeRule.FILL))
    order(column,[w['Heading'],w['RecordTitle'],line,w['ScoreStatus'],actions])
    type_style(w['RecordTitle'],49,PAPER,-14,1,False);stack(w['RecordTitle'],8)
    type_style(w['ScoreStatus'],17,PAPER,0,1.13);stack(w['ScoreStatus'],17)
    stack(line,12);stack(actions)


def prologue(bp,w):
    card(w['ResultPanel'],PAPER,BRASS,(23,16,23,18))
    col=w['ResultLayout'];area=reading_area(bp,col,w['ScoreStatus'],'PrologueReading',190)
    order(col,[w['Heading'],w['RecordTitle'],area,w['Continue']]);type_style(w['Heading'],16,TEAL_INK,15)
    type_style(w['RecordTitle'],29,INK,2,1.04);stack(w['RecordTitle'],5)
    type_style(w['ScoreStatus'],21,INK,0,1.16);stack(area,9);action(w['Continue']);stack(w['Continue'],horizontal=H.H_ALIGN_LEFT)


def dialogue(bp,w):
    card(w['DialoguePanel'],PAPER,BRASS,(24,15,22,14),(.16,.84,.948))
    col=w['DialogueLayout'];area=reading_area(bp,col,w['DialogueText'],'DialogueReading',116)
    order(col,[w['Speaker'],area,w['Next']])
    type_style(w['Speaker'],22,TEAL_INK,8,1.02);stack(w['Speaker'],6)
    type_style(w['DialogueText'],24,INK,0,1.17);stack(area,9)
    action(w['Next']);w['NextLabel'].set_min_desired_width(78);stack(w['Next'],horizontal=H.H_ALIGN_RIGHT)


def result(bp,w):
    card(w['ResultPanel'],PAPER,BRASS,(21,16,20,17),(.038,.42,.95));col=w['ResultLayout']
    area=reading_area(bp,col,w['ResultReaction'],'ResultReading',155);line=rule(bp,col,'ResultBrassRule')
    order(col,[w['Heading'],w['RecordTitle'],line,w['RecordID'],w['ScoreStatus'],area,w['ResultOutcome'],w['Continue']])
    type_style(w['RecordTitle'],28,INK,1,1.04);stack(w['RecordTitle'],7);stack(line,8)
    type_style(w['ResultReaction'],22,INK,0,1.17);stack(area,9)
    type_style(w['ResultOutcome'],18,TEAL_INK,2,1.08);stack(w['ResultOutcome'],10)
    action(w['Continue']);stack(w['Continue'],horizontal=H.H_ALIGN_LEFT)


def ending(bp,w):
    card(w['ResultPanel'],PAPER,BRASS,(24,17,23,19));col=w['ResultLayout']
    area=reading_area(bp,col,w['ScoreStatus'],'EndingReading',238)
    order(col,[w['Heading'],w['RecordTitle'],area,w['Continue'],w['SkipCredits']])
    type_style(w['Heading'],17,TEAL_INK,12,1.04);stack(w['Heading'],5)
    type_style(w['RecordTitle'],30,INK,2,1.05);stack(w['RecordTitle'],8)
    type_style(w['ScoreStatus'],21,INK,0,1.16);stack(area,12)
    action(w['Continue']);stack(w['Continue'],horizontal=H.H_ALIGN_LEFT)
    action(w['SkipCredits'],'paper');stack(w['SkipCredits'],top=5,horizontal=H.H_ALIGN_LEFT)


WIDGETS={'Title/WBP_Title':title,'Prologue/WBP_Prologue':prologue,'Dialogue/WBP_Dialogue':dialogue,
         'Result/WBP_Result_IntegrationFallback':result,'Ending/WBP_Ending':ending}


def graph_signature(bp):
    graphs={}
    for graph in L.list_graphs(bp):
        name=str(graph.get_name());editor=G.get_graph_editor_by_name(bp,name);nodes={}
        for node in editor.list_all_nodes():
            data=[]
            for pin in node.list_all_pins():
                connections=sorted((p.get_owning_node().get_name(),str(p.get_pin_name())) for p in pin.list_connected_pins())
                data.append((str(pin.get_pin_name()),str(pin.get_pin_value()),connections))
            nodes[node.get_name()]=(node.get_class().get_name(),data)
        graphs[name]=nodes
    return hashlib.sha256(json.dumps(graphs,sort_keys=True,ensure_ascii=False).encode('utf-8')).hexdigest()


def main():
    project=Path(unreal.Paths.project_dir()).resolve();expected=Path(os.environ['RS8B_NARRATIVE_PROJECT']).resolve()
    workspace=next(p for p in SOURCE.parents if (p/'.git').is_dir());area=workspace/'Saved/Phase8B'
    if project!=expected or project.parent!=area or not (project/'RecordShop.uproject').is_file():
        raise RuntimeError(f'Expected an isolated Phase8B project, loaded {project}')
    output=Path(os.environ['RS8B_NARRATIVE_OUT']).resolve()
    if not output.is_relative_to(area) or output.is_relative_to(project/'Content'):
        raise RuntimeError(f'Choose an evidence location under {area}')
    report={'pass':False,'complete':False,'project':str(project),'saved':{},'font':FONT,'typeface':'Default'}
    try:
        changed=[]
        for path,apply in WIDGETS.items():
            bp=unreal.load_asset('/Game/RecordShop/UI/'+path);w=widget_map(bp);before=graph_signature(bp)
            apply(bp,w);assert L.compile_blueprint(bp),path
            after=graph_signature(bp);assert before==after,'Existing Blueprint graph changed: '+path
            check=widget_map(bp);assert all(name in check and check[name]==old for name,old in w.items()),path
            changed.append((path,bp,after))
        for path,bp,signature in changed:
            assert unreal.EditorAssetLibrary.save_loaded_asset(bp,False),path
            file=project/'Content/RecordShop/UI'/(path+'.uasset')
            report['saved'][path]={'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'graph_sha256':signature}
        report['pass']=True
    except Exception:
        report['error']=traceback.format_exc()
    report['complete']=True;output.write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
    if not report['pass']:
        raise RuntimeError(report['error'])


if __name__=='__main__':
    main()

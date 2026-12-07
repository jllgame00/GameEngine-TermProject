"""Exercise the native client with bounded localhost responses in an isolated PIE world."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
from threading import Thread
import time
import traceback

import unreal


TITLE = {"RS001": "비 갠 오후"}
FALLBACK = "추천\n기존 고객 반응"
ALTERNATE = "추천\n승인된 다른 반응"
GENERATED = "비 갠 오후라니, 지금 쉬어 가기 좋군."
TAIL = "그 일은 잠시 내려놓겠네."
CLIENT = unreal.RecordShopNpcReaction
RESULT = Path(os.environ["MVP_RESULT"])
REPORT = {"complete": False, "pass": False, "cases": {}}
REQUESTS = []
editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
level = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)


class Stub(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        notice = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        REQUESTS.append(notice)
        case = notice["visit_id"]
        reply = {key: notice[key] for key in ("session_id", "visit_id", "record_id")}
        generative = self.path == "/v2/npc-reaction"
        if generative:
            reply.update(version=2, source="mock", say=GENERATED, action="Nod", target="Player")
        else:
            reply.update(response_id="action_first", expression_id="default")
        status = int(case[4:]) if case.startswith("http") else 200
        if case in ("late", "return_title", "new_game"):
            time.sleep(0.65)
        elif case == "timeout":
            time.sleep(43.6 if generative else 8.6)
        elif case == "slow_valid":
            time.sleep(31.0)
        elif case == "other_visit":
            reply["visit_id"] = "earlier_visit"
        elif case == "other_record":
            reply["record_id"] = "RS002"
        elif case == "stale_session":
            reply["session_id"] = "0" * 32
        elif case == "invalid_response":
            reply["response_id"] = "promote_to_best"
        elif case == "invalid_expression":
            reply["expression_id"] = "unexpected_montage"
        elif case == "invalid_type":
            reply["response_id"] = 3
        elif case == "invalid_action":
            reply["action"] = "HeadShake"
        elif case == "invalid_target":
            reply["target"] = "Other"
        elif case == "wrong_version":
            reply["version"] = 1
        elif case == "wrong_version_type":
            reply["version"] = "2"
        elif case == "system_leak":
            reply["say"] += " BEST라네요."
        elif case == "empty_say":
            reply["say"] = ""
        elif case == "changed_record":
            time.sleep(0.65)
        body = {"malformed": b"{", "empty": b"", "oversized": b" " * 2000,
                "invalid_utf8": b'{"say":"\xff"}'}.get(case, json.dumps(reply, ensure_ascii=False).encode("utf8"))
        try:
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        except ConnectionError:
            pass


def wait_until(check, timeout=4.0):
    limit = time.monotonic() + timeout
    while not check():
        assert time.monotonic() < limit, "Timed out"
        yield


def pause(seconds):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        yield


def start(flow, visit):
    CLIENT.begin_npc_reaction(flow, visit, "A", 1, "RS001", "BEST", TITLE)


def display(flow, visit, grade="BEST"):
    return CLIENT.resolve_npc_result(flow, visit, "RS001", grade, FALLBACK, "추천", "승인된 다른 반응", TAIL)


def validate():
    yield from wait_until(lambda: editor.get_game_world() is not None, 20.0)
    world = editor.get_game_world()
    flow_class = unreal.load_class(None, "/Game/RecordShop/Core/Flow/BP_GameFlowManager.BP_GameFlowManager_C")
    flow, = unreal.GameplayStatics.get_all_actors_of_class(world, flow_class)
    customer_class = unreal.load_class(None, "/Game/RecordShop/Characters/Customers/Customer01/Blueprints/BP_Customer01.BP_Customer01_C")
    transform = unreal.Transform(unreal.Vector(0, 0, 200))
    statics = unreal.get_default_object(unreal.GameplayStatics)
    customer = statics.call_method("BeginDeferredActorSpawnFromClass", args=(
        world, customer_class, transform, unreal.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN,
        None, unreal.SpawnActorScaleMethod.MULTIPLY_WITH_ROOT))
    customer = statics.call_method("FinishSpawningActor", args=(customer, transform, unreal.SpawnActorScaleMethod.MULTIPLY_WITH_ROOT))
    unreal.get_default_object(unreal.SystemLibrary).call_method(
        "SetObjectPropertyByName", args=(flow, "ActiveCustomer", customer))
    assert flow.get_editor_property("ActiveCustomer") == customer
    best = customer.get_editor_property("BestReactionMontage")
    good = customer.get_editor_property("GoodReactionMontage")
    server = ThreadingHTTPServer(("127.0.0.1", 0), Stub)
    worker = Thread(target=server.serve_forever, daemon=True)
    worker.start()
    endpoint = f"http://127.0.0.1:{server.server_port}/v1/npc-reaction"
    os.environ["RECORDSHOP_LLM_URL"] = endpoint
    os.environ["RECORDSHOP_PLAYTEST_CODE"] = "local-phase6-failure-probe"
    try:
        for case in ("valid", "http401", "http403", "http429", "http500", "http503", "malformed", "empty",
                     "oversized", "invalid_type", "invalid_response", "invalid_expression", "other_visit",
                     "other_record", "stale_session", "duplicate", "late", "return_title", "new_game", "timeout"):
            CLIENT.reset_npc_reaction(flow, True)
            count = len(REQUESTS)
            start(flow, case)
            if case == "duplicate":
                start(flow, case)
            yield from wait_until(lambda: len(REQUESTS) > count)
            assert len(REQUESTS) == count + 1, case
            assert display(flow, case) == FALLBACK, (case, "changed before Result")
            if case in ("return_title", "new_game"):
                CLIENT.reset_npc_reaction(flow, True)
                yield from pause(0.85)
            elif case != "late":
                yield from pause(8.25 if case == "timeout" else 0.3)
            CLIENT.finish_npc_reaction(flow)
            expected = ALTERNATE if case in ("valid", "duplicate") else FALLBACK
            assert display(flow, case) == expected, (case, display(flow, case))
            assert display(flow, case, "GOOD") == FALLBACK
            if case == "late":
                yield from pause(0.85)
                assert display(flow, case) == FALLBACK
            CLIENT.finish_npc_reaction(flow)
            assert display(flow, case) == expected and len(REQUESTS) == count + 1
            REPORT["cases"][case] = "alternate" if expected == ALTERNATE else "fallback"

        CLIENT.reset_npc_reaction(flow, True)
        os.environ["RECORDSHOP_PLAYTEST_CODE"] = ""
        count = len(REQUESTS)
        start(flow, "no_invite")
        yield from pause(0.2)
        CLIENT.finish_npc_reaction(flow)
        assert display(flow, "no_invite") == FALLBACK and len(REQUESTS) == count
        REPORT["cases"]["no_invite"] = "fallback"

        os.environ["RECORDSHOP_PLAYTEST_CODE"] = "local-phase6-failure-probe"
        os.environ["RECORDSHOP_LLM_URL"] = endpoint.replace("/v1/", "/v2/")
        for case in ("valid", "http401", "http403", "http429", "http500", "http504", "malformed", "empty",
                     "oversized", "invalid_utf8", "invalid_action", "invalid_target", "wrong_version", "wrong_version_type",
                     "system_leak", "empty_say", "other_visit", "other_record", "stale_session", "duplicate",
                     "changed_record", "late", "return_title", "new_game", "slow_valid", "timeout"):
            CLIENT.reset_npc_reaction(flow, True)
            count = len(REQUESTS)
            start(flow, case)
            if case == "duplicate":
                start(flow, case)
            yield from wait_until(lambda: len(REQUESTS) > count)
            assert display(flow, case) == FALLBACK
            assert CLIENT.resolve_npc_montage(customer, "BEST", best) == best
            if case == "changed_record":
                CLIENT.invalidate_npc_selection(flow, "RS002")
                start(flow, case)
            elif case in ("return_title", "new_game"):
                CLIENT.reset_npc_reaction(flow, True)
            if case != "late":
                waits = {"timeout": 43.45, "slow_valid": 32.0, "changed_record": 0.85,
                         "return_title": 0.85, "new_game": 0.85}
                yield from pause(waits.get(case, 0.3))
            CLIENT.finish_npc_reaction(flow)
            expected = f"추천\n{GENERATED} {TAIL}" if case in ("valid", "duplicate", "slow_valid") else FALLBACK
            assert display(flow, case) == expected, (case, display(flow, case))
            assert display(flow, case, "GOOD") == FALLBACK
            assert CLIENT.resolve_npc_montage(customer, "BEST", best) == (good if expected != FALLBACK else best)
            if case == "late":
                yield from pause(0.85)
                assert display(flow, case) == FALLBACK
            CLIENT.finish_npc_reaction(flow)
            assert display(flow, case) == expected and len(REQUESTS) == count + 1
            REPORT["cases"][f"v2_{case}"] = "generated" if expected != FALLBACK else "fallback"
    finally:
        server.shutdown()
        server.server_close()

    CLIENT.reset_npc_reaction(flow, True)
    os.environ["RECORDSHOP_PLAYTEST_CODE"] = "local-phase6-failure-probe"
    count = len(REQUESTS)
    start(flow, "offline")
    yield from pause(0.7)
    CLIENT.finish_npc_reaction(flow)
    assert display(flow, "offline") == FALLBACK and len(REQUESTS) == count
    REPORT["cases"]["offline"] = "fallback"
    REPORT["distinct_test_sessions"] = len({request["session_id"] for request in REQUESTS})
    assert REPORT["distinct_test_sessions"] == len(REQUESTS)


unreal.EditorPythonScripting.set_keep_python_script_alive(True)
level.editor_request_begin_play()
probe = validate()


def tick(_):
    try:
        next(probe)
        return
    except StopIteration:
        REPORT["pass"] = True
    except Exception:
        REPORT["fatal"] = traceback.format_exc()
    REPORT["complete"] = True
    RESULT.write_text(json.dumps(REPORT, ensure_ascii=False, indent=2), encoding="utf-8")
    unreal.unregister_slate_post_tick_callback(handle)
    level.editor_request_end_play()
    unreal.EditorPythonScripting.set_keep_python_script_alive(False)


handle = unreal.register_slate_post_tick_callback(tick)

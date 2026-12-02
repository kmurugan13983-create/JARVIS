import os
import json
from . import slots_1_to_36 as slots

_BASE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_MAP=os.path.join(_BASE,"data","master_control_37_mapping.json")

def list_features():
    data=slots.SLOTS_1_TO_36
    return [{"number":int(k),"name":str(v[0])}
            for k,v in sorted(data.items(),key=lambda x:int(x[0]))]

def _mapping():
    try:
        with open(_MAP,encoding="utf-8") as f:
            return json.load(f)
    except (OSError,ValueError):
        return []

def inspect_feature(number):
    number=int(number)
    return next((x for x in _mapping()
                 if int(x["number"])==number),None)

def route_feature(number, action="status", command=None, authorized=False):
    item = inspect_feature(number)
    if item is None:
        return {"number": int(number), "route_status": "NOT_FOUND"}

    if int(number) != 37:
        return {
            "number": int(number),
            "name": item["name"],
            "status": item["status"],
            "route_status": "ROUTE_READY",
            "execution_status": "NOT_EXECUTED"
        }

    try:
        from modules import legend_hacking_brain as brain

        if action == "status":
            result = brain.status()
        elif action == "knowledge":
            result = brain.get_knowledge()
        elif action == "search":
            result = brain.search_knowledge(command or "")
        elif action == "voice":
            result = brain.voice_route(command or "")
        elif action == "run":
            result = brain.run_feature(command or "", authorized=authorized)
        elif action == "build_tool":
            if not authorized:
                return {
                    "number": 37,
                    "route_status": "AUTHORIZATION_REQUIRED",
                    "execution_status": "NOT_EXECUTED"
                }
            result = brain.build_tool(command or "")
        else:
            return {
                "number": 37,
                "route_status": "UNKNOWN_ACTION",
                "execution_status": "NOT_EXECUTED"
            }

        return {
            "number": 37,
            "name": item["name"],
            "status": item["status"],
            "route_status": "EXECUTED",
            "execution_status": "EXECUTED",
            "action": action,
            "result": result
        }
    except Exception as exc:
        return {
            "number": 37,
            "route_status": "EXECUTION_ERROR",
            "execution_status": "FAILED",
            "error": str(exc)
        }

def control_status():
    return {"registry_count":len(list_features()),
            "mapping_count":len(_mapping()),
            "mapping_file_exists":os.path.isfile(_MAP)}

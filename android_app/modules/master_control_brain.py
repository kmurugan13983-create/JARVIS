import os
import json
from . import slots_1_to_36 as slots

_BASE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_MAP=os.path.join(_BASE,"data","master_control_37_mapping.json")

def list_features():
    # Use the canonical registry so Feature 37 is included in the Android app.
    try:
        from .master_feature_registry import list_features as registry_list
        return [
            {"number": int(item["number"]), "name": str(item["name"])}
            for item in registry_list()
        ]
    except Exception:
        data = slots.SLOTS_1_TO_36
        return [
            {"number": int(k), "name": str(v[0])}
            for k, v in sorted(data.items(), key=lambda x: int(x[0]))
        ]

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

def route_feature(number, action='status', command=None, authorized=False):
    item = inspect_feature(number)
    if item is None:
        return {'number': int(number), 'route_status': 'NOT_FOUND'}
    if int(number) != 37:
        return {'number': int(number), 'name': item['name'],
                'status': item['status'], 'route_status': 'ROUTE_READY',
                'execution_status': 'NOT_EXECUTED'}
    try:
        from . import legend_hacking_brain as brain
        if action == 'status':
            result = brain.status()
        elif action == 'knowledge':
            result = brain.get_knowledge()
        elif action == 'search':
            result = brain.search_knowledge(command or '')
        elif action == 'voice':
            result = brain.voice_route(command or '')
        elif action == 'run':
            result = brain.run_feature(command or '', authorized=authorized)
        elif action == 'build_tool':
            if not authorized:
                return {'number': 37, 'route_status': 'AUTHORIZATION_REQUIRED',
                        'execution_status': 'NOT_EXECUTED'}
            result = brain.build_tool(command or '')
        else:
            return {'number': 37, 'route_status': 'UNKNOWN_ACTION'}
        return {'number': 37, 'name': item['name'], 'status': item['status'],
                'route_status': 'EXECUTED', 'execution_status': 'EXECUTED',
                'action': action, 'result': result}
    except Exception as exc:
        return {'number': 37, 'route_status': 'EXECUTION_ERROR',
                'execution_status': 'FAILED', 'error': str(exc)}

def control_status():
    return {"registry_count":len(list_features()),
            "mapping_count":len(_mapping()),
            "mapping_file_exists":os.path.isfile(_MAP)}


def execution_audit():
    """
    Do not mark route-ready modules as executed.
    Only feature 37 has an explicit execution implementation
    in the existing feature router.
    """
    features = list_features()
    mapping = _mapping()

    result = []

    for item in features:
        number = item["number"]
        record = next(
            (x for x in mapping
             if int(x.get("number", -1)) == number),
            {}
        )

        if number == 37:
            execution = "SUPPORTED_ACTIONS_ONLY"
        else:
            execution = "NOT_IMPLEMENTED"

        result.append({
            "number": number,
            "name": item["name"],
            "mapping_status": record.get("status", "MISSING"),
            "route_status": (
                "ROUTE_READY" if record else "MAPPING_MISSING"
            ),
            "execution_status": execution
        })

    return {
        "registry_count": len(features),
        "mapping_count": len(mapping),
        "fully_executed_count": 0,
        "features": result
    }


def control_status():
    return {
        "registry_count": len(list_features()),
        "mapping_count": len(_mapping()),
        "mapping_file_exists": os.path.isfile(_MAP),
        "execution_audit": execution_audit()
    }

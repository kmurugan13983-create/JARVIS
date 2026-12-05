from dataclasses import dataclass, field
from typing import Callable, Dict, List, Tuple


MAX_WARNINGS = 2


@dataclass
class LockSystemState:
    warning_count: int = 0
    alert_active: bool = False
    call_list_opened: bool = False
    events: List[str] = field(default_factory=list)


@dataclass
class CallFlowState:
    answered_by: str | None = None
    location_sent_to: List[str] = field(default_factory=list)
    call_history: List[Dict[str, object]] = field(default_factory=list)


def handle_wrong_pin_attempt(
    lock_state: LockSystemState,
    face_matches_owner: bool,
    timer_running: bool,
    on_call_escalation: Callable[[], CallFlowState],
) -> Tuple[LockSystemState, CallFlowState | None]:
    """
    1. Checks face via face-lock recognition (without opening separate camera).
    2. If face matches owner -> resets/unlocks safely without escalation.
    3. If not owner or danger detected / timer running:
       - Emits warning up to MAX_WARNINGS (2 times max).
       - On the 3rd escalation trigger (after max 2 warnings), alerts and opens call list to run call flow.
    """
    if face_matches_owner:
        lock_state.events.append("Face lock verified owner. Safe access.")
        return lock_state, None

    lock_state.alert_active = True
    lock_state.events.append(
        f"Face lock danger / wrong PIN detected (timer_running={timer_running}). JARVIS alerted."
    )

    if lock_state.warning_count < MAX_WARNINGS:
        lock_state.warning_count += 1
        msg = f"Warning {lock_state.warning_count}/{MAX_WARNINGS}: லாக் தப்பா போடுறீங்க!"
        lock_state.events.append(msg)
        print(msg)
        return lock_state, None

    # After maximum 2 warnings, on the 3rd trigger: alert + open call list + start call sequence
    lock_state.call_list_opened = True
    alert_msg = "அலர்ட் பண்றேன் — கால் லிஸ்ட் திறக்கப்பட்டு கால் வரிசை தொடங்குது."
    lock_state.events.append(alert_msg)
    print(alert_msg)
    call_result = on_call_escalation()
    return lock_state, call_result


def _run_call_step(
    step_no: int,
    role: str,
    name: str,
    attempts: int,
    state: CallFlowState,
    place_call: Callable[[int, str, str, int], Tuple[bool, bool]],
    send_location: Callable[[str, str], None],
) -> bool:
    if state.answered_by is not None:
        return True

    for attempt_num in range(1, attempts + 1):
        answered, asked_for_location = place_call(step_no, role, name, attempt_num)
        state.call_history.append({
            "step": step_no,
            "role": role,
            "name": name,
            "attempt": attempt_num,
            "answered": answered,
            "asked_for_location": asked_for_location,
        })
        if answered:
            state.answered_by = role
            if asked_for_location:
                send_location(role, name)
                if name not in state.location_sent_to:
                    state.location_sent_to.append(name)
            return True

    return False


def run_call_sequence(
    contacts: Dict[str, str],
    place_call: Callable[[int, str, str, int], Tuple[bool, bool]],
    send_location: Callable[[str, str], None],
) -> CallFlowState:
    state = CallFlowState()
    core_order = ["mother", "father", "brother"]

    if "mother" in contacts and _run_call_step(1, "mother", contacts["mother"], 3, state, place_call, send_location):
        return state

    if "father" in contacts and _run_call_step(2, "father", contacts["father"], 3, state, place_call, send_location):
        return state

    if "brother" in contacts and _run_call_step(3, "brother", contacts["brother"], 3, state, place_call, send_location):
        return state

    for role in core_order:
        if role in contacts and _run_call_step(4, role, contacts[role], 1, state, place_call, send_location):
            return state

    for role in core_order:
        if role in contacts:
            name = contacts[role]
            send_location(role, name)
            if name not in state.location_sent_to:
                state.location_sent_to.append(name)

    return state


if __name__ == "__main__":
    sample_contacts = {
        "mother": "Amma",
        "father": "Appa",
        "brother": "Annan",
    }

    def sample_place_call(step_no: int, role: str, name: str, attempt: int) -> Tuple[bool, bool]:
        print(f"[Step {step_no}] Calling {name} ({role}) - Attempt {attempt} -> No Answer")
        return False, False

    def sample_send_location(role: str, name: str) -> None:
        print(f"Location sent to {name} ({role})")

    lock_state = LockSystemState()
    final_call_state: CallFlowState | None = None

    # Simulate 3 wrong attempts (Warning 1, Warning 2, then Call List + Call Flow)
    for idx, timer_on in enumerate([False, True, True], start=1):
        print(f"--- Wrong Attempt {idx} ---")
        lock_state, call_res = handle_wrong_pin_attempt(
            lock_state=lock_state,
            face_matches_owner=False,
            timer_running=timer_on,
            on_call_escalation=lambda: run_call_sequence(
                contacts=sample_contacts,
                place_call=sample_place_call,
                send_location=sample_send_location,
            ),
        )
        if call_res is not None:
            final_call_state = call_res

    print("Warnings given:", lock_state.warning_count)
    print("Call list opened:", lock_state.call_list_opened)
    if final_call_state:
        print("Answered by:", final_call_state.answered_by)
        print("Location sent to:", final_call_state.location_sent_to)

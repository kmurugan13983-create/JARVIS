import json
import modules.mini_jarvis_cloud as mc
from modules.main_cloud_db import CLOUD_DB, MainJarvisCloudDB


def open_main_jarvis_cloud(bridge=mc.BRIDGE, cloud_db: MainJarvisCloudDB = CLOUD_DB):
    report = bridge.owner_report()
    db_info = cloud_db.summary()
    account = db_info.get("account") or {}

    print("=== MAIN JARVIS CLOUD OPENED ===")
    print(mc.main_jarvis_owner_prompt())
    print(
        f"Mini Brain: {report['mini_brain']} | "
        f"To Main JARVIS: {report['routed_to_main_brain']} | "
        f"Connected Devices: {report['devices_in_cloud']}"
    )
    print(
        f"DB Account: {account.get('account_id')} | "
        f"Storage: {db_info.get('quota_tb')} TB ({db_info.get('quota_gb'):,} GB / {db_info.get('quota_mb'):,} MB) | "
        f"Stored Items: {db_info.get('stored_items_count')} | "
        f"DB: {db_info.get('db_path')}"
    )
    return {"cloud_report": report, "db_summary": db_info}


if __name__ == "__main__":
    open_main_jarvis_cloud()

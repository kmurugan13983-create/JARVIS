from pathlib import Path

db_module_path = Path("modules/main_cloud_db.py")
db_code = db_module_path.read_text(encoding="utf-8")

db_code = db_code.replace(
    "def ensure_default_account(self, account_id: str = \"MAIN_JARVIS_CLOUD_DB_01\", quota_mb: int = 10240) -> Dict[str, Any]:",
    "def ensure_default_account(self, account_id: str = \"MAIN_JARVIS_CLOUD_DB_01\", quota_tb: int = 300) -> Dict[str, Any]:\n        quota_mb = quota_tb * 1024 * 1024",
)

db_code = db_code.replace(
    "\"db_path\": str(self.db_path),\n            \"account\": acc,",
    "\"db_path\": str(self.db_path),\n            \"quota_tb\": round((acc[\"storage_quota_mb\"] / 1024 / 1024), 2) if acc else 300,\n            \"quota_gb\": round((acc[\"storage_quota_mb\"] / 1024), 2) if acc else 300 * 1024,\n            \"quota_mb\": acc[\"storage_quota_mb\"] if acc else 300 * 1024 * 1024,\n            \"account\": acc,",
)

db_module_path.write_text(db_code, encoding="utf-8")

main_cloud_path = Path("main_jarvis_cloud.py")
main_code = main_cloud_path.read_text(encoding="utf-8")

main_code = main_code.replace(
    "f\"DB Account: {account.get('account_id')} | \"\n        f\"Quota: {account.get('storage_quota_mb')} MB | \"",
    "f\"DB Account: {account.get('account_id')} | \"\n        f\"Storage: {db_info.get('quota_tb')} TB ({db_info.get('quota_gb'):,} GB / {db_info.get('quota_mb'):,} MB) | \"",
)

main_cloud_path.write_text(main_code, encoding="utf-8")
print("Updated Main JARVIS Cloud DB storage quota to 300 TB (in TB, GB, and MB).")

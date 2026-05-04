// Personal AI Agent — Tauri Backend
// Owner: Frontend Engineer
// Phase: 3

use tauri::Manager;

#[tauri::command]
fn get_agent_status() -> serde_json::Value {
    serde_json::json!({
        "status": "active",
        "ollama": "connected",
        "uptime": "2h 34m",
        "model": "llama3.2:3b",
        "ram_usage_mb": 3200
    })
}

#[tauri::command]
fn get_workflow_stats() -> serde_json::Value {
    serde_json::json!({
        "briefings_today": 3,
        "emails_processed": 47,
        "meetings_scheduled": 4,
        "tasks_tracked": 12,
        "confidence_score": 0.85
    })
}

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    tauri::Builder::default()
        .plugin(tauri_plugin_shell::init())
        .invoke_handler(tauri::generate_handler![
            get_agent_status,
            get_workflow_stats
        ])
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
}

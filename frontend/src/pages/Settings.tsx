import { useState } from "react";

export default function Settings() {
  const [notifications, setNotifications] = useState(true);
  const [dataSharing, setDataSharing] = useState(true);

  return (
    <div className="p-6 max-w-lg mx-auto space-y-6">
      <h1 className="text-xl font-semibold text-ink">Settings</h1>

      <div className="bg-paper-raised rounded-card border border-line shadow-sm divide-y divide-gray-100">
        <label className="flex items-center justify-between p-4 cursor-pointer">
          <div>
            <p className="text-sm font-medium text-ink">Recommendation notifications</p>
            <p className="text-xs text-ink-soft">Get notified when new recommendations are ready</p>
          </div>
          <input
            type="checkbox"
            checked={notifications}
            onChange={(e) => setNotifications(e.target.checked)}
            className="h-4 w-4"
          />
        </label>

        <label className="flex items-center justify-between p-4 cursor-pointer">
          <div>
            <p className="text-sm font-medium text-ink">Share anonymised data with municipality</p>
            <p className="text-xs text-ink-soft">
              POPIA-aware: your data is aggregated and anonymised before it reaches municipal dashboards
            </p>
          </div>
          <input
            type="checkbox"
            checked={dataSharing}
            onChange={(e) => setDataSharing(e.target.checked)}
            className="h-4 w-4"
          />
        </label>
      </div>

      <p className="text-xs text-ink-soft">
        Settings are local to this session for now — persistence lands with the auth system in Phase 2.
      </p>
    </div>
  );
}

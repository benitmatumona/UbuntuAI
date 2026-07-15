import { useState, useRef } from "react";
import { Camera, Upload, CheckCircle2, AlertCircle } from "lucide-react";
import { classifyWastePhoto, WasteClassificationOut, ApiError } from "../lib/api";
import { cn } from "../lib/utils";

const CATEGORY_COLOR: Record<string, string> = {
  pet_plastic: "text-waste bg-waste-soft",
  hdpe_plastic: "text-waste bg-waste-soft",
  glass: "text-water bg-water-soft",
  paper_cardboard: "text-electric bg-electric-soft",
  metal: "text-ink bg-line",
  organic: "text-electric bg-electric-soft",
  general: "text-ink-soft bg-line",
  unknown: "text-ink-soft bg-line",
};

const CATEGORY_LABEL: Record<string, string> = {
  pet_plastic: "PET plastic",
  hdpe_plastic: "HDPE plastic",
  glass: "Glass",
  paper_cardboard: "Paper/cardboard",
  metal: "Metal",
  organic: "Organic",
  general: "General waste",
  unknown: "Unknown",
};

export default function WastePhotoUpload({ householdId }: { householdId: number }) {
  const [preview, setPreview] = useState<string | null>(null);
  const [result, setResult] = useState<WasteClassificationOut | null>(null);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  async function handleFile(file: File) {
    setError(null);
    setResult(null);
    setPreview(URL.createObjectURL(file));
    setUploading(true);
    try {
      const classification = await classifyWastePhoto(householdId, file);
      setResult(classification);
    } catch (err) {
      if (err instanceof ApiError && err.status === 415) {
        setError("Only JPEG, PNG, or WEBP images are accepted.");
      } else if (err instanceof ApiError && [401, 403].includes(err.status)) {
        setError("Sign in to classify waste photos.");
      } else {
        setError("Couldn't classify that photo — check the backend is running.");
      }
    } finally {
      setUploading(false);
    }
  }

  return (
    <div className="bg-paper-raised rounded-card border border-line p-4 space-y-3">
      <div className="flex items-center gap-2">
        <Camera className="text-waste" size={18} />
        <p className="text-sm font-medium text-ink">Classify a waste item</p>
      </div>

      <input
        ref={inputRef}
        type="file"
        accept="image/jpeg,image/png,image/webp"
        className="hidden"
        onChange={(e) => {
          const file = e.target.files?.[0];
          if (file) handleFile(file);
        }}
      />

      <div className="flex items-center gap-4">
        {preview ? (
          <img src={preview} alt="preview" className="w-20 h-20 object-cover rounded-card border border-line" />
        ) : (
          <div className="w-20 h-20 rounded-card border border-dashed border-line flex items-center justify-center text-ink-soft">
            <Upload size={18} />
          </div>
        )}

        <div className="flex-1 space-y-1">
          <button
            onClick={() => inputRef.current?.click()}
            disabled={uploading}
            className="text-sm bg-ink text-paper px-3 py-1.5 rounded-card hover:opacity-90 disabled:opacity-50"
          >
            {uploading ? "Classifying…" : "Upload photo"}
          </button>

          {result && (
            <div className="flex items-center gap-1.5 text-xs mt-1">
              <CheckCircle2 size={13} className="text-good" />
              <span
                className={cn(
                  "px-1.5 py-0.5 rounded font-medium",
                  CATEGORY_COLOR[result.category] ?? CATEGORY_COLOR.unknown
                )}
              >
                {CATEGORY_LABEL[result.category] ?? result.category}
              </span>
              <span className="text-ink-soft">
                via {result.source.replace("_", " ")}
                {result.confidence ? ` (${Math.round(result.confidence * 100)}%)` : ""}
              </span>
            </div>
          )}

          {error && (
            <div className="flex items-center gap-1.5 text-xs text-alert mt-1">
              <AlertCircle size={13} />
              {error}
            </div>
          )}
        </div>
      </div>

      <p className="text-xs text-ink-soft">
        No trained model configured yet — classification falls back to a
        keyword rule until your team adds one (see <code>WASTE_MODEL_PATH</code>).
      </p>
    </div>
  );
}

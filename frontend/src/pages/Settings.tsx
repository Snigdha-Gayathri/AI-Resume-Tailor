import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { Save, CheckCircle2, Info, Cpu, KeyRound } from "lucide-react";
import { useSettings, useUpdateSettings } from "@/hooks/useSettings";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

const PROVIDERS = [
  { id: "openai", label: "OpenAI", hint: "gpt-4o, gpt-4o-mini…" },
  { id: "claude", label: "Anthropic Claude", hint: "claude-3-5-sonnet…" },
  { id: "gemini", label: "Google Gemini", hint: "gemini-1.5-flash…" },
  { id: "ollama", label: "Ollama (local)", hint: "llama3.1 (no key)" },
  { id: "mock", label: "Mock (no key)", hint: "test fidelity offline" },
];

export default function Settings() {
  const { data } = useSettings();
  const update = useUpdateSettings();

  const [provider, setProvider] = useState("mock");
  const [model, setModel] = useState("");
  const [apiKey, setApiKey] = useState("");
  const [research, setResearch] = useState(false);
  const [saved, setSaved] = useState(false);

  useEffect(() => {
    if (data) {
      setProvider(data.provider);
      setModel(data.model);
      setResearch(data.company_research_enabled);
    }
  }, [data]);

  function handleSave() {
    setSaved(false);
    update.mutate(
      {
        provider,
        model: model || undefined,
        api_key: apiKey || undefined,
        company_research_enabled: research,
      },
      {
        onSuccess: () => {
          setSaved(true);
          setTimeout(() => setSaved(false), 3000);
        },
      }
    );
  }

  return (
    <div className="container-page max-w-3xl py-12">
      <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }}>
        <h1 className="text-3xl font-extrabold tracking-tight text-ink">
          AI Provider Settings
        </h1>
        <p className="mt-2 text-ink-muted">
          Choose which AI provider powers the tailoring. Configuration is stored
          in the backend <code className="rounded bg-slate-100 px-1">.env</code> file.
        </p>
      </motion.div>

      <Card className="mt-8">
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-base">
            <Cpu className="h-4 w-4 text-accent" /> Active provider
          </CardTitle>
          <CardDescription>
            Current:{" "}
            <Badge tone="accent">{data?.provider ?? "loading…"}</Badge>{" "}
            {data?.model && <Badge tone="slate">{data.model}</Badge>}
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-5">
          <div className="grid gap-3 sm:grid-cols-2">
            {PROVIDERS.map((p) => (
              <button
                key={p.id}
                onClick={() => setProvider(p.id)}
                className={
                  "rounded-2xl border p-4 text-left transition " +
                  (provider === p.id
                    ? "border-accent bg-accent/5 shadow-glow"
                    : "border-slate-200 bg-white hover:border-accent/40")
                }
              >
                <div className="flex items-center justify-between">
                  <span className="font-semibold text-ink">{p.label}</span>
                  {provider === p.id && (
                    <CheckCircle2 className="h-4 w-4 text-accent" />
                  )}
                </div>
                <p className="text-xs text-ink-muted">{p.hint}</p>
              </button>
            ))}
          </div>

          {provider !== "mock" && provider !== "ollama" && (
            <div>
              <label className="mb-2 flex items-center gap-1.5 text-sm font-semibold text-ink">
                <KeyRound className="h-4 w-4 text-accent" /> API Key
              </label>
              <Input
                type="password"
                placeholder="sk-… / API key"
                value={apiKey}
                onChange={(e) => setApiKey(e.target.value)}
              />
              <p className="mt-1 text-xs text-ink-muted">
                Stored locally in the backend .env. Leave blank to keep the
                existing key.
              </p>
            </div>
          )}

          <div>
            <label className="mb-2 block text-sm font-semibold text-ink">
              Model
            </label>
            <Input
              placeholder={PROVIDERS.find((p) => p.id === provider)?.hint}
              value={model}
              onChange={(e) => setModel(e.target.value)}
            />
          </div>

          <label className="flex items-center justify-between rounded-xl border border-slate-200 bg-surface-soft px-4 py-3">
            <span className="text-sm font-medium text-ink">
              Company research
            </span>
            <input
              type="checkbox"
              checked={research}
              onChange={(e) => setResearch(e.target.checked)}
              className="h-5 w-5 accent-accent"
            />
          </label>

          <div className="flex items-center gap-3">
            <Button onClick={handleSave} disabled={update.isPending}>
              <Save className="h-4 w-4" />
              {update.isPending ? "Saving…" : "Save settings"}
            </Button>
            {saved && (
              <span className="flex items-center gap-1.5 text-sm text-emerald-600">
                <CheckCircle2 className="h-4 w-4" /> Saved
              </span>
            )}
          </div>

          <div className="flex items-start gap-2 rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-800">
            <Info className="mt-0.5 h-4 w-4 shrink-0" />
            <span>
              Provider changes are written to the backend{" "}
              <code className="rounded bg-amber-100 px-1">.env</code>. Restart the
              backend (<code className="rounded bg-amber-100 px-1">uvicorn</code>)
              for the new provider to take effect.
            </span>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}

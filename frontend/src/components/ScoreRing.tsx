import { motion } from "framer-motion";
import { cn } from "@/lib/utils";

interface ScoreRingProps {
  value: number; // 0..100
  size?: number;
  label?: string;
  className?: string;
}

/** Animated circular progress ring used for the ATS score. */
export default function ScoreRing({
  value,
  size = 160,
  label = "ATS Score",
  className,
}: ScoreRingProps) {
  const stroke = 12;
  const radius = (size - stroke) / 2;
  const circ = 2 * Math.PI * radius;
  const clamped = Math.max(0, Math.min(100, value));
  const offset = circ - (clamped / 100) * circ;

  const color =
    clamped >= 80 ? "#10b981" : clamped >= 60 ? "#1E90FF" : "#f59e0b";

  return (
    <div className={cn("relative grid place-items-center", className)} style={{ width: size, height: size }}>
      <svg width={size} height={size} className="-rotate-90">
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke="#e2e8f0"
          strokeWidth={stroke}
        />
        <motion.circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke={color}
          strokeWidth={stroke}
          strokeLinecap="round"
          strokeDasharray={circ}
          initial={{ strokeDashoffset: circ }}
          animate={{ strokeDashoffset: offset }}
          transition={{ duration: 1.1, ease: "easeOut" }}
        />
      </svg>
      <div className="absolute flex flex-col items-center">
        <span className="text-4xl font-extrabold text-ink">{Math.round(clamped)}</span>
        <span className="text-xs font-medium uppercase tracking-wide text-ink-muted">
          {label}
        </span>
      </div>
    </div>
  );
}

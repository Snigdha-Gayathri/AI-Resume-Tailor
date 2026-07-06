import { motion } from "framer-motion";
import type { LucideIcon } from "lucide-react";
import { cn } from "@/lib/utils";

interface FeatureCardProps {
  icon: LucideIcon;
  title: string;
  description: string;
  className?: string;
}

export default function FeatureCard({
  icon: Icon,
  title,
  description,
  className,
}: FeatureCardProps) {
  return (
    <motion.div
      whileHover={{ y: -6 }}
      transition={{ type: "spring", stiffness: 300, damping: 20 }}
      className={cn(
        "group relative overflow-hidden rounded-3xl border border-slate-100 bg-white p-6 shadow-soft",
        className
      )}
    >
      <div className="absolute -right-10 -top-10 h-32 w-32 rounded-full bg-accent/5 transition group-hover:bg-accent/10" />
      <div className="relative">
        <div className="mb-4 grid h-12 w-12 place-items-center rounded-2xl bg-accent/10 text-accent-600 transition group-hover:scale-110">
          <Icon className="h-6 w-6" />
        </div>
        <h3 className="mb-1.5 text-base font-bold text-ink">{title}</h3>
        <p className="text-sm leading-relaxed text-ink-muted">{description}</p>
      </div>
    </motion.div>
  );
}

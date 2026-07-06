import { motion } from "framer-motion";
import { FileText, Wand2, Target, CheckCircle2 } from "lucide-react";

/**
 * Decorative animated illustration for the landing hero.
 * Purely presentational; uses Framer Motion for subtle motion.
 */
export default function AnimatedHero() {
  return (
    <div className="relative mx-auto aspect-square w-full max-w-md">
      <motion.div
        animate={{ y: [0, -14, 0] }}
        transition={{ duration: 6, repeat: Infinity, ease: "easeInOut" }}
        className="absolute left-1/2 top-1/2 w-64 -translate-x-1/2 -translate-y-1/2"
      >
        <div className="rounded-3xl border border-white/70 bg-white/80 p-5 shadow-glow backdrop-blur-xl">
          <div className="mb-3 flex items-center gap-2">
            <FileText className="h-5 w-5 text-accent" />
            <div className="h-2 w-24 rounded-full bg-slate-200" />
          </div>
          {[80, 95, 60, 88].map((w, i) => (
            <div
              key={i}
              className="mb-2 h-2 rounded-full bg-slate-100"
              style={{ width: `${w}%` }}
            />
          ))}
          <div className="mt-4 flex items-center gap-2 rounded-xl bg-accent/10 px-3 py-2 text-accent-700">
            <Wand2 className="h-4 w-4" />
            <span className="text-xs font-semibold">Tailored to job</span>
          </div>
        </div>
      </motion.div>

      <motion.div
        animate={{ y: [0, 12, 0] }}
        transition={{ duration: 7, repeat: Infinity, ease: "easeInOut" }}
        className="absolute -left-2 top-6"
      >
        <div className="grid h-14 w-14 place-items-center rounded-2xl bg-white shadow-soft">
          <Target className="h-6 w-6 text-accent" />
        </div>
      </motion.div>

      <motion.div
        animate={{ y: [0, -10, 0] }}
        transition={{ duration: 5.5, repeat: Infinity, ease: "easeInOut" }}
        className="absolute -right-2 bottom-8"
      >
        <div className="grid h-14 w-14 place-items-center rounded-2xl bg-white shadow-soft">
          <CheckCircle2 className="h-6 w-6 text-emerald-500" />
        </div>
      </motion.div>
    </div>
  );
}

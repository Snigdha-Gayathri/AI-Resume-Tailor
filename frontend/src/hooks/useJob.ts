import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import type { JobStatus } from "@/lib/types";

/**
 * Polls a processing job until it reaches a terminal state.
 * Returns the live JobStatus plus convenience booleans.
 */
export function useJob(jobId?: string) {
  const query = useQuery<JobStatus>({
    queryKey: ["job", jobId],
    queryFn: () => api.getJob(jobId as string),
    enabled: Boolean(jobId),
    refetchInterval: (ctx) => {
      const status = ctx.state.data?.status;
      if (status === "completed" || status === "failed") return false;
      return 700;
    },
  });

  const data = query.data;
  return {
    ...query,
    job: data,
    isCompleted: data?.status === "completed",
    isFailed: data?.status === "failed",
  };
}

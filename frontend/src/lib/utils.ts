import { clsx, type ClassValue } from "clsx"
import { twMerge } from "tailwind-merge"

/**
 * Tailwind-aware className combiner used by every shadcn/ui component
 * (badge, button, card, progress, table, etc.) and the mission widgets.
 * Merges conditional classes (clsx) and de-duplicates conflicting Tailwind
 * utilities (tailwind-merge).
 */
export function cn(...inputs: ClassValue[]): string {
  return twMerge(clsx(inputs))
}

import type { ButtonHTMLAttributes } from "react";
import { cn } from "@/lib/utils";

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: "default" | "outline" | "secondary" | "ghost" | "destructive" | "link";
  size?: "default" | "sm" | "lg";
}

export function Button({
  children,
  className,
  variant = "default",
  size = "default",
  type = "button",
  ...props
}: ButtonProps) {
  const variants = {
    default: "bg-sky-500 text-slate-950 hover:bg-sky-400",
    outline: "border border-slate-600 bg-transparent text-slate-200 hover:bg-slate-800",
    secondary: "bg-slate-700 text-white hover:bg-slate-600",
    ghost: "bg-transparent text-slate-300 hover:bg-slate-800",
    destructive: "bg-rose-600 text-white hover:bg-rose-500",
    link: "bg-transparent text-sky-300 underline"
  };

  const sizes = {
    default: "h-9 px-4 py-2",
    sm: "h-8 px-3 text-xs",
    lg: "h-11 px-6"
  };

  return (
    <button
      type={type}
      className={cn(
        "inline-flex items-center justify-center gap-2 rounded-lg text-sm font-medium transition-colors disabled:pointer-events-none disabled:opacity-50",
        variants[variant],
        sizes[size],
        className
      )}
      {...props}
    >
      {children}
    </button>
  );
}
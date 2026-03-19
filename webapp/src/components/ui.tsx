import {
  forwardRef,
  type ButtonHTMLAttributes,
  type HTMLAttributes,
  type LabelHTMLAttributes,
  type ReactNode,
} from "react";

function join(...classes: Array<string | false | null | undefined>) {
  return classes.filter(Boolean).join(" ");
}

interface PageProps extends HTMLAttributes<HTMLDivElement> {
  children: ReactNode;
}

export function Page({ children, className, ...props }: PageProps) {
  return (
    <div
      className={join("min-h-screen page-theme page-container gradient-bg-midnight", className)}
      {...props}
    >
      {children}
    </div>
  );
}

interface TitleProps extends HTMLAttributes<HTMLHeadingElement> {
  children: ReactNode;
}

export function PageTitle({ children, className, ...props }: TitleProps) {
  return (
    <h1 className={join("text-2xl font-semibold", className)} {...props}>
      {children}
    </h1>
  );
}

export function Card({ className, ...props }: HTMLAttributes<HTMLDivElement>) {
  return <div className={join("surface-card shadow-glow", className)} {...props} />;
}

export function Panel({ className, ...props }: HTMLAttributes<HTMLDivElement>) {
  return <div className={join("glass-panel", className)} {...props} />;
}

export function Section({ className, ...props }: HTMLAttributes<HTMLElement>) {
  return <section className={join("space-y-3", className)} {...props} />;
}

interface BadgeProps extends HTMLAttributes<HTMLSpanElement> {
  tone?: "muted";
}

export function Badge({ tone, className, ...props }: BadgeProps) {
  return (
    <span className={join("badge", tone === "muted" ? "badge-muted" : "", className)} {...props} />
  );
}

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  tone?: "accent" | "secondary" | "link";
}

export const Button = forwardRef<HTMLButtonElement, ButtonProps>(function Button(
  { tone = "accent", className, ...props },
  ref
) {
  const toneClass =
    tone === "accent"
      ? "btn-accent shadow-glow"
      : tone === "secondary"
        ? "btn-secondary"
        : "text-link bg-transparent";
  return <button ref={ref} className={join("btn-base", toneClass, className)} {...props} />;
});

export const BackLink = forwardRef<HTMLButtonElement, ButtonHTMLAttributes<HTMLButtonElement>>(function BackLink(
  { className, ...props },
  ref
) {
  return <button ref={ref} className={join("text-link text-sm font-medium tracking-[0.08em]", className)} {...props} />;
});

export function FieldLabel({ className, ...props }: LabelHTMLAttributes<HTMLLabelElement>) {
  return <label className={join("block text-sm text-hint mb-1", className)} {...props} />;
}

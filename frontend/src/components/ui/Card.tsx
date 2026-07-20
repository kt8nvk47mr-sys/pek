interface CardProps extends React.HTMLAttributes<HTMLDivElement> {
  children?: React.ReactNode
}

export default function Card({ className = '', children, ...props }: CardProps) {
  return (
    <div
      className={`rounded-xl border border-neutral-100 bg-white shadow-luxury dark:border-neutral-800 dark:bg-neutral-900 ${className}`}
      {...props}
    >
      {children}
    </div>
  )
}

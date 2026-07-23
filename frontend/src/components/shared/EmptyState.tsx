import { MascotEmpty } from '../../mascot/MascotAvatar'

interface EmptyStateProps {
  message?: string
  description?: string
}

export default function EmptyState({ message, description }: EmptyStateProps) {
  return (
    <div className="flex flex-col items-center justify-center py-16 px-4">
      <MascotEmpty message={message || 'Нет данных'} />
      {description && (
        <p className="mt-2 text-xs text-neutral-400 text-center max-w-xs">
          {description}
        </p>
      )}
    </div>
  )
}

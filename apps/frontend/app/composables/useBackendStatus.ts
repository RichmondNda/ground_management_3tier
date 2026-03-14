import { useState } from '#app'

export const useBackendStatus = () => {
  const isAvailable = useState<boolean>('backend-available', () => true)
  const message = useState<string | null>('backend-message', () => null)

  const setAvailable = () => {
    isAvailable.value = true
    message.value = null
  }

  const setUnavailable = (msg?: string) => {
    isAvailable.value = false
    message.value = msg || 'Le serveur est momentanément indisponible. Les données peuvent être incomplètes.'
  }

  return {
    isAvailable,
    message,
    setAvailable,
    setUnavailable
  }
}


const STORAGE_KEY = 'medd_theme'

export type Theme = 'light' | 'dark'

function getStored (): Theme {
  if (import.meta.server) return 'light'
  try {
    const v = localStorage.getItem(STORAGE_KEY) as Theme | null
    if (v === 'dark' || v === 'light') return v
  } catch (_) {}
  return 'light'
}

function apply (theme: Theme) {
  if (import.meta.server) return
  const html = document.documentElement
  if (theme === 'dark') {
    html.classList.add('dark')
  } else {
    html.classList.remove('dark')
  }
}

export function useTheme () {
  const isDark = ref<boolean>(getStored() === 'dark')

  function init () {
    if (import.meta.server) return
    const stored = getStored()
    isDark.value = stored === 'dark'
    apply(stored)
  }

  function setTheme (theme: Theme) {
    isDark.value = theme === 'dark'
    try {
      localStorage.setItem(STORAGE_KEY, theme)
    } catch (_) {}
    apply(theme)
  }

  function toggle () {
    const next: Theme = isDark.value ? 'light' : 'dark'
    setTheme(next)
  }

  return { isDark, setTheme, toggle, init }
}

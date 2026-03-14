const STORAGE_KEY = 'medd_theme'

function getInitialTheme (): 'light' | 'dark' {
  try {
    const v = localStorage.getItem(STORAGE_KEY)
    if (v === 'dark' || v === 'light') return v
  } catch (_) {}
  return 'light'
}

export default defineNuxtPlugin(() => {
  const theme = getInitialTheme()
  if (theme === 'dark') document.documentElement.classList.add('dark')
  else document.documentElement.classList.remove('dark')
})

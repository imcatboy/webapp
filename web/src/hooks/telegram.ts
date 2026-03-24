import { useEffect, useMemo } from 'react'
import TwaSdk from '@twa-dev/sdk'
import type { WebApp as TelegramWebApp } from '@twa-dev/types'

export interface TelegramTheme {
  bgColor: string
  textColor: string
  hintColor: string
  linkColor: string
  buttonColor: string
  buttonTextColor: string
  secondaryBgColor: string
}

const defaultTheme: TelegramTheme = {
  bgColor: '#ffffff',
  textColor: '#000000',
  hintColor: '#6d6d71',
  linkColor: '#2481cc',
  buttonColor: '#2481cc',
  buttonTextColor: '#ffffff',
  secondaryBgColor: '#f4f4f5',
}

function resolveWebApp(): Partial<TelegramWebApp> {
  const sdkCandidate = TwaSdk as unknown as { default?: Partial<TelegramWebApp> } & Partial<TelegramWebApp>
  const fromSdk = (sdkCandidate.default ?? sdkCandidate) as Partial<TelegramWebApp>
  const fromWindow = (window as Window & { Telegram?: { WebApp?: Partial<TelegramWebApp> } }).Telegram
    ?.WebApp

  return fromSdk && Object.keys(fromSdk).length > 0 ? fromSdk : (fromWindow ?? {})
}

export function useTelegram() {
  const webApp = resolveWebApp()

  useEffect(() => {
    if (typeof webApp.ready === 'function') {
      webApp.ready()
    }
    if (typeof webApp.expand === 'function') {
      webApp.expand()
    }
  }, [webApp])

  const theme = useMemo<TelegramTheme>(() => {
    const params = webApp.themeParams
    return {
      bgColor: params?.bg_color ?? defaultTheme.bgColor,
      textColor: params?.text_color ?? defaultTheme.textColor,
      hintColor: params?.hint_color ?? defaultTheme.hintColor,
      linkColor: params?.link_color ?? defaultTheme.linkColor,
      buttonColor: params?.button_color ?? defaultTheme.buttonColor,
      buttonTextColor: params?.button_text_color ?? defaultTheme.buttonTextColor,
      secondaryBgColor: params?.secondary_bg_color ?? defaultTheme.secondaryBgColor,
    }
  }, [webApp])

  useEffect(() => {
    const root = document.documentElement
    root.style.setProperty('--tg-bg-color', theme.bgColor)
    root.style.setProperty('--tg-text-color', theme.textColor)
    root.style.setProperty('--tg-hint-color', theme.hintColor)
    root.style.setProperty('--tg-link-color', theme.linkColor)
    root.style.setProperty('--tg-button-color', theme.buttonColor)
    root.style.setProperty('--tg-button-text-color', theme.buttonTextColor)
    root.style.setProperty('--tg-secondary-bg-color', theme.secondaryBgColor)
  }, [theme])

  const initData = webApp.initData ?? ''
  const colorScheme = webApp.colorScheme
  const platform = webApp.platform

  return {
    webApp,
    initData,
    colorScheme,
    platform,
    theme,
  }
}

export function useTelegramBackButton(isVisible: boolean, onBack: () => void) {
  const webApp = resolveWebApp()

  useEffect(() => {
    const backButton = webApp.BackButton
    const onEvent = webApp.onEvent
    const offEvent = webApp.offEvent

    if (isVisible) {
      if (typeof backButton?.show === 'function') {
        backButton.show()
      }
      if (typeof onEvent === 'function') {
        onEvent('backButtonClicked', onBack)
      }
      return () => {
        if (typeof offEvent === 'function') {
          offEvent('backButtonClicked', onBack)
        }
        if (typeof backButton?.hide === 'function') {
          backButton.hide()
        }
      }
    }

    if (typeof backButton?.hide === 'function') {
      backButton.hide()
    }
    return undefined
  }, [isVisible, onBack, webApp])
}

export function useTelegramMainButton(params: {
  text: string
  isVisible: boolean
  isEnabled: boolean
  isLoading?: boolean
  onClick: () => void
}) {
  const { text, isVisible, isEnabled, isLoading = false, onClick } = params
  const webApp = resolveWebApp()

  useEffect(() => {
    const mainButton = webApp.MainButton
    const onEvent = webApp.onEvent
    const offEvent = webApp.offEvent
    if (!mainButton) {
      return undefined
    }

    if (typeof mainButton.setText === 'function') {
      mainButton.setText(text)
    }
    if (typeof mainButton.enable === 'function') {
      mainButton.enable()
    }
    if (typeof mainButton.setParams === 'function') {
      mainButton.setParams({
      is_active: isEnabled && !isLoading,
      is_visible: isVisible,
      })
    }
    if (isLoading) {
      if (typeof mainButton.showProgress === 'function') {
        mainButton.showProgress()
      }
    } else if (typeof mainButton.hideProgress === 'function') {
      mainButton.hideProgress()
    }

    if (isVisible) {
      if (typeof mainButton.show === 'function') {
        mainButton.show()
      }
      if (typeof onEvent === 'function') {
        onEvent('mainButtonClicked', onClick)
      }
      return () => {
        if (typeof offEvent === 'function') {
          offEvent('mainButtonClicked', onClick)
        }
        if (typeof mainButton.hide === 'function') {
          mainButton.hide()
        }
      }
    }

    if (typeof mainButton.hide === 'function') {
      mainButton.hide()
    }
    return undefined
  }, [text, isVisible, isEnabled, isLoading, onClick, webApp])
}

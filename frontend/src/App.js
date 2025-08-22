import React, { useState, useEffect, useRef } from 'react';
import './App.css';
import axios from 'axios';
import { Button } from './components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from './components/ui/card';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from './components/ui/dialog';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './components/ui/select';
import { Switch } from './components/ui/switch';
import { Slider } from './components/ui/slider';
import { Badge } from './components/ui/badge';
import { Settings, Globe, Zap, Bell, Wifi, WifiOff, RefreshCw, Globe2, Rocket, Shield } from 'lucide-react';
import { toast, Toaster } from 'sonner';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Translations
const translations = {
  en: {
    title: 'VIPMARS Control Center',
    switchDomain: 'Switch Domain',
    settings: 'Settings',
    notifications: 'Notifications',
    brightness: 'Brightness',
    theme: 'Theme',
    language: 'Language',
    defaultDomain: 'Default Domain',
    animations: 'Background Animations',
    offline: 'Mars Offline',
    reconnect: 'Reconnect',
    offlineMessage: 'Connection to Mars lost. Check your network and try again.',
    testNotification: 'Test Notification',
    credentialsSaved: 'Credentials saved for auto-login',
    settingsSaved: 'Settings saved successfully',
    themes: {
      classic: 'Classic',
      neon: 'Neon',
      mars: 'Mars'
    }
  },
  ru: {
    title: 'Центр управления VIPMARS',
    switchDomain: 'Переключить домен',
    settings: 'Настройки',
    notifications: 'Уведомления',
    brightness: 'Яркость',
    theme: 'Тема',
    language: 'Язык',
    defaultDomain: 'Домен по умолчанию',
    animations: 'Фоновые анимации',
    offline: 'Марс не в сети',
    reconnect: 'Переподключиться',
    offlineMessage: 'Связь с Марсом потеряна. Проверьте сеть и попробуйте снова.',
    testNotification: 'Тестовое уведомление',
    credentialsSaved: 'Данные сохранены для автовхода',
    settingsSaved: 'Настройки успешно сохранены',
    themes: {
      classic: 'Классическая',
      neon: 'Неон',
      mars: 'Марс'
    }
  },
  uk: {
    title: 'Центр керування VIPMARS',
    switchDomain: 'Переключити домен',
    settings: 'Налаштування',
    notifications: 'Сповіщення',
    brightness: 'Яскравість',
    theme: 'Тема',
    language: 'Мова',
    defaultDomain: 'Домен за замовчуванням',
    animations: 'Фонові анімації',
    offline: 'Марс офлайн',
    reconnect: 'Підключитися знову',
    offlineMessage: 'Зв\'язок з Марсом втрачено. Перевірте мережу та спробуйте знову.',
    testNotification: 'Тестове сповіщення',
    credentialsSaved: 'Дані збережені для автовходу',
    settingsSaved: 'Налаштування успішно збережені',
    themes: {
      classic: 'Класична',
      neon: 'Неон',
      mars: 'Марс'
    }
  }
};

function App() {
  const [currentDomain, setCurrentDomain] = useState('vipmars.online');
  const [isOnline, setIsOnline] = useState(navigator.onLine);
  const [settings, setSettings] = useState({
    defaultDomain: 'vipmars.online',
    theme: 'mars',
    brightness: 100,
    animations: true,
    language: 'en',
    notifications: true
  });
  const [isLoading, setIsLoading] = useState(false);
  const iframeRef = useRef(null);
  const [savedCredentials, setSavedCredentials] = useState(null);
  const [showSettings, setShowSettings] = useState(false);

  // Update translations when language changes
  useEffect(() => {
    if (settings.language) {
      // Force re-render by updating a local state
      const newTranslations = translations[settings.language] || translations.en;
      console.log('Language changed to:', settings.language, 'Translations:', newTranslations);
    }
  }, [settings.language]);

  const t = translations[settings.language] || translations.en;

  // Load settings on app start
  useEffect(() => {
    loadSettings();
    setupOfflineDetection();
    
    // Set default domain on load
    const defaultDomain = localStorage.getItem('defaultDomain') || 'vipmars.online';
    setCurrentDomain(defaultDomain);
  }, []);

  // Apply theme and brightness changes
  useEffect(() => {
    document.documentElement.setAttribute('data-theme', settings.theme);
    document.documentElement.style.setProperty('--brightness', `${settings.brightness}%`);
    document.documentElement.style.setProperty('--animations-enabled', settings.animations ? '1' : '0');
  }, [settings.theme, settings.brightness, settings.animations]);

  const loadSettings = async () => {
    try {
      const userId = 'default-user'; // In a real app, this would be dynamic
      const response = await axios.get(`${API}/settings/${userId}`);
      setSettings(response.data);
      setCurrentDomain(response.data.defaultDomain);
    } catch (error) {
      console.log('Using default settings');
    }
  };

  const saveSettings = async (newSettings) => {
    try {
      const userId = 'default-user'; 
      
      // Filter out undefined/null values to prevent validation errors
      const filteredSettings = Object.fromEntries(
        Object.entries(newSettings).filter(([key, value]) => value !== undefined && value !== null)
      );
      
      console.log('Saving settings:', filteredSettings);
      
      const response = await axios.post(`${API}/settings/${userId}`, filteredSettings);
      
      // Update local state immediately
      setSettings(prev => ({ ...prev, ...newSettings }));
      
      // Show success message
      toast.success(t.settingsSaved);
      
      console.log('Settings saved successfully:', response.data);
    } catch (error) {
      console.error('Failed to save settings:', error);
      toast.error(`Failed to save settings: ${error.response?.data?.detail || error.message}`);
    }
  };

  const switchDomain = () => {
    const newDomain = currentDomain === 'vipmars.online' ? 'mars.vipmars.online' : 'vipmars.online';
    setCurrentDomain(newDomain);
    setIsLoading(true);
    setTimeout(() => setIsLoading(false), 2000);
  };

  const setupOfflineDetection = () => {
    const handleOnline = () => setIsOnline(true);
    const handleOffline = () => setIsOnline(false);
    
    window.addEventListener('online', handleOnline);
    window.addEventListener('offline', handleOffline);
    
    return () => {
      window.removeEventListener('online', handleOnline);
      window.removeEventListener('offline', handleOffline);
    };
  };

  const handleReconnect = () => {
    setIsLoading(true);
    setTimeout(() => {
      setIsOnline(navigator.onLine);
      setIsLoading(false);
    }, 2000);
  };

  const sendTestNotification = async () => {
    if (!settings.notifications) {
      toast.error('Notifications are disabled');
      return;
    }
    
    try {
      const response = await axios.post(`${API}/notification/test`, {
        title: 'VIPMARS Alert',
        body: 'Test notification from Mars Control Center'
      });
      
      // Show browser notification if supported and permission granted
      if ('Notification' in window && Notification.permission === 'granted') {
        new Notification('VIPMARS Alert', {
          body: 'Test notification from Mars Control Center',
          icon: '/favicon.ico'
        });
      }
      
      toast.success('Test notification sent successfully!');
      console.log('Notification sent:', response.data);
    } catch (error) {
      console.error('Failed to send notification:', error);
      toast.error(`Failed to send notification: ${error.response?.data?.detail || error.message}`);
    }
  };

  const requestNotificationPermission = async () => {
    if ('Notification' in window && Notification.permission === 'default') {
      const permission = await Notification.requestPermission();
      if (permission === 'granted') {
        toast.success('Notifications enabled!');
      }
    }
  };

  // Auto-fill credentials when iframe loads
  const handleIframeLoad = () => {
    if (savedCredentials && iframeRef.current) {
      try {
        const iframe = iframeRef.current;
        // Note: Due to CORS, we can't directly access iframe content
        // In a real implementation, this would need server-side handling
        console.log('Iframe loaded, credentials would be auto-filled');
      } catch (error) {
        console.log('Cannot access iframe due to CORS policy');
      }
    }
  };

  if (!isOnline) {
    return (
      <div className="offline-screen">
        <div className="mars-landscape">
          <div className="dust-storm"></div>
          <div className="stars"></div>
        </div>
        <div className="offline-content">
          <WifiOff className="offline-icon" size={80} />
          <h1 className="offline-title">{t.offline}</h1>
          <p className="offline-message">{t.offlineMessage}</p>
          <Button 
            onClick={handleReconnect} 
            className="reconnect-btn"
            disabled={isLoading}
          >
            {isLoading ? <RefreshCw className="animate-spin mr-2" size={20} /> : <Wifi className="mr-2" size={20} />}
            {t.reconnect}
          </Button>
        </div>
      </div>
    );
  }

  return (
    <div className="vipmars-app">
      <Toaster position="top-right" />
      
      {/* Header Control Panel */}
      <div className="control-header">
        <div className="header-left">
          <div className="logo-section">
            <Globe2 className="logo-icon" size={32} />
            <h1 className="app-title">{t.title}</h1>
          </div>
          <Badge variant="outline" className="status-badge">
            <Zap className="mr-1" size={14} />
            ACTIVE
          </Badge>
        </div>
        
        <div className="header-controls">
          <Button 
            onClick={switchDomain} 
            className="domain-switch-btn"
            disabled={isLoading}
          >
            {isLoading ? <RefreshCw className="animate-spin mr-2" size={16} /> : <Globe className="mr-2" size={16} />}
            {t.switchDomain}
          </Button>
          
          {/* Test offline mode button for development */}
          <Button 
            onClick={() => setIsOnline(!isOnline)}
            variant="outline"
            className="offline-test-btn"
            size="sm"
          >
            {isOnline ? <WifiOff size={14} /> : <Wifi size={14} />}
          </Button>
          
          <Dialog open={showSettings} onOpenChange={setShowSettings}>
            <DialogTrigger asChild>
              <Button variant="outline" className="settings-btn">
                <Settings size={16} />
              </Button>
            </DialogTrigger>
            <DialogContent className="settings-dialog">
              <DialogHeader>
                <DialogTitle className="flex items-center gap-2">
                  <Shield size={20} />
                  {t.settings}
                </DialogTitle>
              </DialogHeader>
              
              <div className="settings-grid">
                <div className="setting-group">
                  <label>{t.language}</label>
                  <Select value={settings.language} onValueChange={(value) => saveSettings({ language: value })}>
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="en">English</SelectItem>
                      <SelectItem value="ru">Русский</SelectItem>
                      <SelectItem value="uk">Українська</SelectItem>
                    </SelectContent>
                  </Select>
                </div>

                <div className="setting-group">
                  <label>{t.theme}</label>
                  <Select value={settings.theme} onValueChange={(value) => saveSettings({ theme: value })}>
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="classic">{t.themes.classic}</SelectItem>
                      <SelectItem value="neon">{t.themes.neon}</SelectItem>
                      <SelectItem value="mars">{t.themes.mars}</SelectItem>
                    </SelectContent>
                  </Select>
                </div>

                <div className="setting-group">
                  <label>{t.defaultDomain}</label>
                  <Select value={settings.defaultDomain} onValueChange={(value) => saveSettings({ defaultDomain: value })}>
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="vipmars.online">vipmars.online</SelectItem>
                      <SelectItem value="mars.vipmars.online">mars.vipmars.online</SelectItem>
                    </SelectContent>
                  </Select>
                </div>

                <div className="setting-group">
                  <label>{t.brightness}: {settings.brightness}%</label>
                  <Slider
                    value={[settings.brightness]}
                    onValueChange={(value) => saveSettings({ brightness: value[0] })}
                    max={100}
                    min={20}
                    step={10}
                    className="brightness-slider"
                  />
                </div>

                <div className="setting-toggle">
                  <Switch
                    checked={settings.animations}
                    onCheckedChange={(checked) => saveSettings({ animations: checked })}
                  />
                  <label>{t.animations}</label>
                </div>

                <div className="setting-toggle">
                  <Switch
                    checked={settings.notifications}
                    onCheckedChange={(checked) => {
                      saveSettings({ notifications: checked });
                      if (checked) requestNotificationPermission();
                    }}
                  />
                  <label>{t.notifications}</label>
                </div>

                <Button onClick={sendTestNotification} className="test-notification-btn">
                  <Bell className="mr-2" size={16} />
                  {t.testNotification}
                </Button>
              </div>
            </DialogContent>
          </Dialog>
        </div>
      </div>

      {/* Game Container */}
      <div className="game-container">
        <div className="domain-indicator">
          <Rocket className="mr-2" size={16} />
          https://{currentDomain}/
        </div>
        
        {isLoading ? (
          <div className="loading-screen">
            <div className="loading-spinner">
              <RefreshCw className="animate-spin" size={48} />
            </div>
            <p>Connecting to Mars...</p>
          </div>
        ) : (
          <iframe
            ref={iframeRef}
            src={`https://${currentDomain}/`}
            className="game-iframe"
            onLoad={handleIframeLoad}
            title="VIPMARS Game"
          />
        )}
      </div>
    </div>
  );
}

export default App;
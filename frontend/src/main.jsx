import React, { useEffect, useLayoutEffect, useRef } from 'react';
import { createRoot } from 'react-dom/client';
import { BrowserRouter, Route, createRoutesFromElements, matchPath, matchRoutes, useLocation, useNavigate, useRoutes } from 'react-router-dom';
import '@fontsource-variable/nunito';
import './locales';
import './styles.css';
import './premium.css';
import './lesson-scene.css';
import './companion.css';
import { AppProvider, useApp } from './context';
import { Course, Play } from './learning';
import { Auth, Profile, Settings } from './player';
import { Onboarding, RequirePlayer } from './onboarding';
import { Home, World, WorldMap } from './worlds';
import { ErrorMessage, Header } from './ui';
import { stopEffects } from './audio';
import { cancelMicrophone, stopSpeech } from './voice';

const pages = createRoutesFromElements(<>
  <Route path="/" element={<Home/>}/>
  <Route path="/onboarding" element={<Onboarding/>}/>
  <Route path="/map" element={<RequirePlayer><WorldMap/></RequirePlayer>}/>
  <Route path="/world/:worldId" element={<RequirePlayer><World/></RequirePlayer>}/>
  <Route path="/course/:courseId" element={<RequirePlayer><Course/></RequirePlayer>}/>
  <Route path="/course/:courseId/play/:sessionId" element={<RequirePlayer><Play/></RequirePlayer>}/>
  <Route path="/profile" element={<RequirePlayer><Profile/></RequirePlayer>}/>
  <Route path="/login" element={<Auth key="login"/>}/>
  <Route path="/register" element={<Auth key="register" registering/>}/>
  <Route path="*" element={<ErrorMessage code="notFound"/>}/>
</>);

function Page({ location }) {
  return useRoutes(pages, location);
}

function Layout() {
  const { t, online, appError, load, setSpeaking } = useApp();
  const location = useLocation();
  const navigate = useNavigate();
  const { pathname } = location;
  const settingsOpen = Boolean(matchPath('/settings', pathname));
  const settingsVisit = settingsOpen ? location.state?.settingsVisit : null;
  const previousMatch = settingsVisit && matchRoutes(pages, settingsVisit.from)?.[0];
  const background = previousMatch && previousMatch.route.path !== '*' && window.history.state?.idx > 0
    ? settingsVisit.from : null;
  const main = useRef(null);
  const previousLocation = useRef(null);
  useLayoutEffect(() => {
    const previous = previousLocation.current;
    previousLocation.current = location;
    if (previous?.pathname === pathname) return;
    const visit = previous?.state?.settingsVisit;
    const restore = visit?.from?.key === location.key;
    if (pathname !== '/') main.current.focus({ preventScroll: true });
    window.scrollTo(0, restore ? visit.scrollY : 0);
  }, [location, pathname]);
  useEffect(() => {
    if (settingsOpen) cancelMicrophone();
    stopSpeech();
    stopEffects();
    setSpeaking(false);
  }, [pathname, settingsOpen, setSpeaking]);

  function openSettings(event) {
    if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    if (!settingsOpen) navigate('/settings', { state: { settingsVisit: { from: location, scrollY: window.scrollY } } });
  }

  function returnFromSettings() {
    if (background) navigate(-1);
    else navigate('/', { replace: true });
  }

  return <>
    <a className="skip-link" href="#content">{t('skip')}</a>
    <Header onOpenSettings={openSettings}/>
    <main className="site-main" id="content" tabIndex="-1" ref={main}>
      {!online && <p className="notice" role="status">{t('offline')}</p>}
      {appError && online && <div className="connection-error"><ErrorMessage code={appError}/><button className="button small ghost" onClick={load}>{t('retry')}</button></div>}
      <div hidden={settingsOpen}>
        {(!settingsOpen || background) && <Page location={background || location}/>}
      </div>
      {settingsOpen && <Settings onBack={returnFromSettings}/>}
    </main>
    <footer className="site-footer"><span>LaMatho</span><span>{t('demo')}</span></footer>
  </>;
}

createRoot(document.getElementById('root')).render(<BrowserRouter><AppProvider><Layout/></AppProvider></BrowserRouter>);

if (import.meta.env.PROD && 'serviceWorker' in navigator) {
  window.addEventListener('load', () => navigator.serviceWorker.register('/sw.js').catch(() => {}));
}

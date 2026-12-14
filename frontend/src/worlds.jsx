import { useEffect, useLayoutEffect, useRef, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { AvatarArt, CompanionArt, Icon } from './art';
import { useApp } from './context';
import { emblem, homeArt, packArt, scenes, worldThumb } from './pack-assets';
import { CompanionBubble, ErrorMessage, Loading, ModeStatus, ReadButton, StartAdventure, Text } from './ui';

export function WorldCards({ showProgress = false }) {
  const { t, catalog, local, progress, appError } = useApp();
  if (!catalog) return appError ? <ErrorMessage code={appError}/> : <Loading />;
  return <div className="world-grid">
    {catalog.worlds.map((world) => {
      const entries = catalog.courses.filter((course) => course.world_id === world.id);
      const done = entries.filter((course) => progress.courses.some((item) => item.course_id === course.id && item.status === 'completed')).length;
      const available = entries.filter((course) => course.status !== 'draft').length;
      return <Link key={world.id} to={'/world/' + world.id} className={'world-card world-' + world.id}>
        <div className="world-card-art"><img src={worldThumb[world.id]} alt="" decoding="async"/></div>
        <div className="world-card-body">
          <div><h3>{local(world.title)}</h3><p>{local(world.description)}</p></div>
          <span className="round-play"><Icon name="play" size={23}/><span className="sr-only">{t('worldOpen')}</span></span>
        </div>
        <div className="world-card-foot">
          <span><Text value={t('catalogCount', { available, total: entries.length })}/></span>
          {showProgress && <><progress max={entries.length} value={done} aria-label={t('worldProgress', { done, total: entries.length })} /><span><Text value={t('worldProgress', { done, total: entries.length })}/></span></>}
        </div>
      </Link>;
    })}
  </div>;
}

export function AdventureBackdrop({ children, compact = false }) {
  const { avatar } = useApp();
  return <section className={'adventure-backdrop' + (compact ? ' form-backdrop' : '')}>
    <img className="adventure-land" src={homeArt} alt="" fetchPriority="high"/>
    <div className="adventure-player"><AvatarArt avatar={avatar}/><CompanionArt kind={avatar.companion}/></div>
    {children}
  </section>;
}

export function Home() {
  const { t, user, journey, catalog, local } = useApp();
  return <AdventureBackdrop>
    <div className="adventure-brand">
      <img src={emblem} alt="" width="74" height="74"/>
      <h1 lang="fr" dir="ltr">LaMatho</h1>
      <p><Text value={t('slogan')}/></p>
    </div>
    {catalog && <ul className="adventure-worlds">
      {catalog.worlds.map((world) => <li key={world.id} className={'world-' + world.id}>{local(world.title)}</li>)}
    </ul>}
    <div className="adventure-welcome">
      {user ? <>
        <Link className="button primary adventure-primary" to={journey.step < 4 ? '/onboarding' : '/map'}><Icon name="play"/>{t('resumeAdventure')}</Link>
        <ModeStatus/>
      </> : <>
        <div className="adventure-actions">
          <Link className="button primary adventure-primary" to="/register"><Icon name="person"/>{t('register')}</Link>
          <Link className="button cobalt" to="/login"><Icon name="person"/>{t('signIn')}</Link>
        </div>
        <StartAdventure/>
      </>}
    </div>
  </AdventureBackdrop>;
}

export function WorldMap() {
  const { t } = useApp();
  return <section className="world-section map-view">
    <div className="map-scenic" style={{ backgroundImage: 'url(' + homeArt + ')' }}>
      <h1>{t('chooseWorldMap')}</h1><ModeStatus/>
    </div>
    <WorldCards showProgress/>
  </section>;
}

const percent = (normal) => (normal * 100) + '%';

export function SceneLayers({ world, stage = 0 }) {
  const scene = scenes[world];
  return <>
    {scene.layers.map((layer) => <img key={layer.id} className="scene-layer-art" style={{ zIndex: layer.z }} src={packArt(layer.asset)} alt="" decoding="async"/>)}
    {scene.stages.filter((layer) => layer.asset && layer.min_percent <= stage).map((layer) =>
      <img key={layer.asset} className="scene-layer-art" style={{ zIndex: layer.z }} src={packArt(layer.asset)} alt=""/>)}
  </>;
}

export function Stage({ world, stage = 0, entries, activeId, tutorial, onMove, onPortal, onNear }) {
  const { avatar, local, t, progress, details, prefs, locale } = useApp();
  const scene = scenes[world];
  const { width: designWidth, height: designHeight } = scene.design_size;
  const [player, setPlayer] = useState(scene.spawn.x);
  const [facing, setFacing] = useState(1);
  const [walking, setWalking] = useState(false);
  const [size, setSize] = useState({ width: 960, height: 400 });
  const viewport = useRef(null);
  const frame = useRef(0);
  const directions = useRef(new Set());
  const active = scene.points_of_interest.find((poi) => poi.course_id === activeId);
  const offset = active ? active.interaction_x - player : 0;
  const near = Boolean(active && Math.abs(offset) <= active.interaction_radius);

  useLayoutEffect(() => {
    const observer = new ResizeObserver(([entry]) => setSize({ width: entry.contentRect.width, height: entry.contentRect.height }));
    observer.observe(viewport.current);
    return () => observer.disconnect();
  }, []);
  useEffect(() => {
    function stop() {
      directions.current.clear();
      cancelAnimationFrame(frame.current);
      frame.current = 0;
      setWalking(false);
    }
    window.addEventListener('blur', stop);
    return () => { window.removeEventListener('blur', stop); stop(); };
  }, []);
  useEffect(() => { onNear?.(near); }, [onNear, near]);

  function move(direction, distance) {
    setFacing(direction);
    setPlayer((x) => Math.max(scene.walk_bounds.min_x, Math.min(scene.walk_bounds.max_x, x + direction * distance)));
    onMove?.();
  }
  function hold(direction) {
    if (directions.current.has(direction)) return;
    directions.current.add(direction);
    move(direction, prefs.reduced ? .014 : .008);
    if (frame.current) return;
    setWalking(true);
    let previous = 0;
    const step = (now) => {
      const last = Array.from(directions.current).at(-1);
      if (last === undefined) {
        frame.current = 0;
        setWalking(false);
        return;
      }
      if (previous) move(last, Math.min(now - previous, 36) * .00022);
      previous = now;
      frame.current = requestAnimationFrame(step);
    };
    frame.current = requestAnimationFrame(step);
  }
  function release(direction) { directions.current.delete(direction); }
  const visibleHeight = Math.max(size.height, size.width * designHeight / designWidth * 1.22);
  const sceneWidth = visibleHeight * designWidth / designHeight;
  const left = Math.min(Math.max(0, player * sceneWidth - size.width / 2), Math.max(0, sceneWidth - size.width));
  const controls = [[-1, 'left', 'moveLeft'], [1, 'right', 'moveRight']];

  return <div className="stage-shell">
    <div className="stage" tabIndex="0" aria-label={t('scene')} dir="ltr" ref={viewport}
      data-player={Math.round(player * designWidth)} data-camera={Math.round(left)}
      onBlur={(event) => { if (!event.currentTarget.contains(event.relatedTarget)) directions.current.clear(); }}
      onKeyDown={(event) => {
        if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return;
        event.preventDefault();
        hold(event.key === 'ArrowLeft' ? -1 : 1);
      }}
      onKeyUp={(event) => {
        if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') release(event.key === 'ArrowLeft' ? -1 : 1);
      }}>
      <div className="stage-layer" style={{ width: sceneWidth, height: visibleHeight, transform: 'translateX(' + -left + 'px)' }}>
        <SceneLayers world={world} stage={stage}/>
        {scene.points_of_interest.map((poi) => {
          const entry = entries.find((item) => item.id === poi.course_id);
          const status = progress.courses.find((item) => item.course_id === poi.course_id)?.status;
          const available = entry && entry.status !== 'draft' && status !== 'locked';
          const selected = poi.course_id === activeId;
          const title = poi.course_id === 'N01' ? t('numbersShort') : local(entry?.title || poi.label);
          const mastered = details.mastered_levels[poi.course_id] || 0;
          const art = <><img className="building-sprite" src={packArt(poi.asset)} alt="" decoding="async"/>
            <span className="building-plaque" dir={locale === 'ar' ? 'rtl' : 'ltr'}>
              <span className="building-label"><Icon name={available ? 'book' : 'lock'} size={18}/><strong>{title}</strong></span>
              <span className="building-state"><bdi>{poi.course_id}</bdi> · {t(available ? 'playable' : entry?.status === 'draft' ? 'pending' : 'locked')} · <bdi>{mastered}/3</bdi></span>
            </span></>;
          const props = {
            className: 'building' + (selected ? ' current-building' : '') + (selected && near ? ' near-building' : ''),
            style: { left: percent(poi.hitbox.x), top: percent(poi.hitbox.y), width: percent(poi.hitbox.width), height: percent(poi.hitbox.height), zIndex: scene.building_z },
            'data-course': poi.course_id, 'aria-label': local(entry?.title || poi.label),
          };
          if (available && tutorial) return <button {...props} key={poi.id} disabled={!near} onClick={onPortal}>{art}</button>;
          if (available) return <Link {...props} key={poi.id} to={'/course/' + poi.course_id}>{art}</Link>;
          return <div {...props} key={poi.id}>{art}</div>;
        })}
        <div className="stage-player" style={{ left: percent(player), top: percent(scene.walk_bounds.y), height: percent(scene.avatar_suggested_height * 1.18), zIndex: scene.avatar_z }}>
          <div className={facing < 0 ? 'lam-character-facing-left' : ''}><AvatarArt avatar={avatar} walking={walking}/></div>
        </div>
        <div className="stage-companion" style={{ left: percent(player + .041), top: percent(scene.walk_bounds.y - .10), zIndex: scene.avatar_z }}>
          <CompanionArt kind={avatar.companion} expression={near ? 'encouraging' : 'happy'}/>
        </div>
      </div>
    </div>
    {active && <div className="stage-direction"><Icon name={near ? 'check' : offset < 0 ? 'left' : 'right'} size={25}/><span>{t(near ? 'atMission' : 'followMarker')}</span></div>}
    <div className="stage-controls" dir="ltr">
      {controls.map(([direction, icon, label]) => <button key={label} className="button movement" aria-label={t(label)}
        onPointerDown={(event) => { event.currentTarget.setPointerCapture(event.pointerId); hold(direction); }}
        onPointerUp={() => release(direction)} onPointerCancel={() => release(direction)} onLostPointerCapture={() => release(direction)}
        onClick={(event) => { if (event.detail === 0) move(direction, .018); }}>
        <Icon name={icon} size={30}/>
      </button>)}
    </div>
  </div>;
}

export function World() {
  const { worldId } = useParams();
  const { t, catalog, local, progress, details, appError } = useApp();
  const [near, setNear] = useState(false);
  if (!Object.hasOwn(scenes, worldId)) return <ErrorMessage code="notFound"/>;
  if (!catalog) return appError ? <ErrorMessage code={appError}/> : <Loading/>;
  const world = catalog.worlds.find((item) => item.id === worldId);
  const entries = catalog.courses.filter((entry) => entry.world_id === worldId);
  const done = entries.filter((course) => progress.courses.some((item) => item.course_id === course.id && item.status === 'completed')).length;
  const open = entries.filter((course) => course.status !== 'draft' && !progress.courses.some((item) => item.course_id === course.id && item.status === 'locked'));
  const mission = open.find((course) => (details.mastered_levels[course.id] || 0) < 3) || open[0];
  const hint = t(near ? 'portalReady' : 'welcomeWorld');
  return <section className={'world-view world-' + worldId}>
    <div className="world-heading">
      <Link className="back-link" to="/map"><Icon name="map" size={20}/>{t('backMap')}</Link>
      <div className="world-name"><h1>{local(world.title)}</h1><p>{local(world.description)}</p></div>
      <div className="world-jump"><span className="tag"><Text value={t('worldProgress', { done, total: entries.length })}/></span>
        <a className="back-link" href="#missions"><Icon name="book" size={17}/>{t('allMissions')}</a></div>
    </div>
    <div className="world-play">
      <Stage key={worldId} world={worldId} stage={100 * done / entries.length} entries={entries} activeId={mission?.id} onNear={setNear}/>
      {mission && <aside className="mission-hud" aria-label={t('currentMission')}>
        <span className="mission-hud-label"><Icon name="book" size={22}/>{t('currentMission')}</span>
        <strong>{mission.id === 'N01' ? t('numbersShort') : local(mission.title)}</strong>
        <div className="mission-stars" aria-label={t('stars', { n: details.mastered_levels[mission.id] || 0 })}>
          {[1, 2, 3].map((n) => <span key={n} className={n <= (details.mastered_levels[mission.id] || 0) ? 'earned' : ''}><Icon name="star" size={19}/></span>)}
        </div>
        <Link className="button primary" to={'/course/' + mission.id}><Icon name="play" size={20}/>{t('startLesson')}</Link>
      </aside>}
    </div>
    <CompanionBubble expression={near ? 'encouraging' : 'happy'}><p>{hint}</p><ReadButton text={hint}/></CompanionBubble>
    <h2 id="missions">{t('allMissions')}</h2>
    <ul className="mission-list">{entries.map((entry) => {
      const available = open.some((course) => course.id === entry.id);
      return <li key={entry.id}>
        <span className="mission-id" dir="ltr">{entry.id}</span>
        <div><strong>{local(entry.title)}</strong><span className="mission-status">{t(available ? 'playable' : entry.status === 'draft' ? 'pending' : 'locked')} · <bdi>{details.mastered_levels[entry.id] || 0}/3</bdi></span></div>
        {available ? <Link className="button small primary" to={'/course/' + entry.id}>{t('accessMission')}</Link> : <Icon name="lock"/>}
      </li>;
    })}</ul>
  </section>;
}

"""Local voice audition. Run Piper and Chatterbox with their own Python runtimes."""
import argparse
import json
import os
from pathlib import Path
from shutil import copyfile
from time import perf_counter
import wave

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / '.cache/voice-6a'
OUT = CACHE / 'audition'
OLD = ROOT / '.cache/v030-3c-tts'
CORPUS = {
    'fr': ['Salut, jeune explorateur ! Prêt pour une petite aventure ?',
           'Regarde le cercle. Son rayon mesure trois centimètres. Deux rayons font un diamètre de six centimètres.',
           'Tu y es presque ! Regarde le centre, puis montre le bord du cercle.',
           'Bravo ! Tu as trouvé le diamètre. Bien joué !'],
    'en': ['Hello, young explorer! Ready for a little adventure?',
           'Look at the circle. Its radius is three centimetres. Two radii make a diameter of six centimetres.',
           'You nearly got it! Find the centre, then point to the edge of the circle.',
           'Hooray! You found the diameter. Well done!'],
    'ar': ['مَرْحَبًا يا مُسْتَكْشِف! هَلْ أَنْتَ مُسْتَعِدٌّ لِمُغامَرَةٍ صَغِيرَة؟',
           'اُنْظُرْ إِلَى الدَّائِرَة. نِصْفُ قُطْرِهَا ثَلَاثَةُ سَنْتِيمِتْرَات. قُطْرُهَا ضِعْفُ ذَلِكَ، أَيْ سِتَّةُ سَنْتِيمِتْرَات.',
           'اِقْتَرَبْتَ مِنَ الْحَلّ! حَدِّدِ الْمَرْكَزَ، ثُمَّ أَشِرْ إِلَى حَافَّةِ الدَّائِرَة.',
           'أَحْسَنْتَ! لَقَدْ وَجَدْتَ الْقُطْرَ. عَمَلٌ رَائِع!'],
}
PIPER = {'fr': 'fr_FR-siwis-low', 'en': 'en_US-ljspeech-medium', 'ar': 'ar_JO-kareem-low'}


def peak_ram_mib():
    if os.name != 'nt':
        return None
    import ctypes as c
    from ctypes import wintypes

    class MemoryCounters(c.Structure):
        _fields_ = [('size', wintypes.DWORD), ('faults', wintypes.DWORD)] + [
            (name, c.c_size_t) for name in ('peak', 'working', 'peak_paged', 'paged',
                                          'peak_nonpaged', 'nonpaged', 'committed', 'peak_committed')]

    counters = MemoryCounters()
    counters.size = c.sizeof(counters)
    if c.windll.psapi.GetProcessMemoryInfo(c.c_void_p(-1), c.byref(counters), counters.size):
        return round(counters.peak / 2**20)
    return None


def prepare():
    OUT.mkdir(parents=True, exist_ok=True)
    copyfile(OLD / 'audition/index.html', OUT / 'index.html')
    copyfile(ROOT / 'frontend/src/voice-style.js', OUT / 'voice-style.js')
    html = (OUT / 'index.html').read_text(encoding='utf-8')
    html = html.replace('localhost:8033', 'localhost:8038').replace('avec Piper.', 'avec Piper et Chatterbox Multilingual V3.')
    html = html.replace("'Cours · L’addition avec retenue', 'Compagnon · Le périmètre du carré'", "'Accueil', 'Explication · Le diamètre', 'Après une erreur', 'Réussite'")
    html = html.replace("button.textContent = name;", "button.textContent = `Web Speech · ${name}`;")
    html = html.replace('  function candidates()', """  const metrics = await Promise.all(['piper', 'chatterbox'].map(engine => fetch(`./${engine}.json`).then(r => r.ok ? r.json() : []).catch(() => []))).then(rows => rows.flat());
  function candidates()""")
    start = html.index('      const piperLabel')
    end = html.index('      article.append', start)
    html = html[:start] + """      for (const engine of ['Piper', 'Chatterbox V3']) {
        const rows = metrics.filter(row => row.engine === engine && row.lang === lang && row.index === index);
        if (!rows.length) {
          const missing = document.createElement('p');
          missing.textContent = `${engine} · extrait indisponible`;
          controls.append(missing);
        }
        for (const row of rows) {
          const player = document.createElement('div');
          const label = document.createElement('div');
            label.textContent = `${engine} · ${row.profile} · ${row.device} · calcul ${row.seconds} s · audio ${row.audio} s${row.peak_ram_mib ? ` · pic RAM ${row.peak_ram_mib} Mio` : ''}`;
          const audio = new Audio(row.file);
          audio.controls = true;
          audio.preload = 'metadata';
          audio.setAttribute('aria-label', `${heading.textContent} · ${label.textContent}`);
          audio.onplay = () => {
            driver?.cancel();
            samples.querySelectorAll('audio').forEach(other => { if (other !== audio) other.pause(); });
          };
          player.append(label, audio);
          controls.append(player);
        }
      }
""" + html[end:]
    (OUT / 'index.html').write_text(html, encoding='utf-8')
    (OUT / 'clips.json').write_text(json.dumps({lang: {'clips': clips, 'locale': locale} for (lang, clips), locale in
        zip(CORPUS.items(), ('fr-FR', 'en-GB', 'ar-MA'))}, ensure_ascii=False), encoding='utf-8')


def generate(engine, selected):
    existing = OUT / f'{engine}.json'
    rows = json.loads(existing.read_text(encoding='utf-8')) if existing.exists() else []
    if engine == 'piper':
        from piper import PiperVoice
        device = 'CPU'
        profiles = ('standard',)
    else:
        os.environ['HF_HOME'] = str(CACHE / 'hf')
        os.environ['HF_HUB_DISABLE_TELEMETRY'] = '1'
        os.environ['HF_HUB_OFFLINE'] = '1'
        os.environ['TRANSFORMERS_OFFLINE'] = '1'
        os.environ['TORCH_FORCE_WEIGHTS_ONLY_LOAD'] = '1'
        os.environ.setdefault('PKUSEG_HOME', str(CACHE / 'pkuseg'))
        import torch
        import torchaudio
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS
        torch.set_num_threads(min(6, os.cpu_count() or 1))
        device = 'cuda' if torch.cuda.is_available() else 'cpu'
        start = perf_counter()
        model = ChatterboxMultilingualTTS.from_local(CACHE / 'weights', device=device, t3_model='v3')
        load = round(perf_counter() - start, 3)
        print('Chargement local Chatterbox :', load, 's', flush=True)
        profiles = (0.5, 0.85)
    for lang in selected:
        if engine == 'piper':
            model = PiperVoice.load(OLD / 'models' / f'{PIPER[lang]}.onnx', use_cuda=False)
            model.use_tashkeel = False
        for index, text in enumerate(CORPUS[lang]):
            for profile in profiles:
                file = f'{engine}-{lang}-{index}-{profile}.wav'
                if any(row['file'] == file and (OUT / file).exists() for row in rows):
                    continue
                start = perf_counter()
                if engine == 'piper':
                    with wave.open(str(OUT / file), 'wb') as output:
                        model.synthesize_wav(text, output)
                else:
                    torch.manual_seed(42)
                    signal = model.generate(text, language_id=lang, exaggeration=profile, cfg_weight=.5)
                    torchaudio.save(str(OUT / file), signal.cpu().clamp(-1, 1), model.sr,
                                    encoding='PCM_S', bits_per_sample=16)
                elapsed = perf_counter() - start
                with wave.open(str(OUT / file), 'rb') as audio:
                    duration = audio.getnframes() / audio.getframerate()
                    if duration <= 0:
                        raise RuntimeError(f'Empty sample: {file}')
                row = dict(engine='Piper' if engine == 'piper' else 'Chatterbox V3', lang=lang, index=index,
                           profile=f'{PIPER[lang]} · standard' if engine == 'piper' else f'Voix intégrée · expressivité {profile:.2f}',
                           device=device.upper(), seconds=round(elapsed, 3), audio=round(duration, 3), file=file)
                if engine == 'chatterbox':
                    row.update(load_seconds=load, peak_ram_mib=peak_ram_mib())
                rows.append(row)
                existing.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding='utf-8')
                print(row, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=('prepare', 'piper', 'chatterbox'))
    parser.add_argument('--lang', choices=tuple(CORPUS), action='append')
    args = parser.parse_args()
    if args.mode == 'prepare':
        prepare()
    else:
        generate(args.mode, args.lang or CORPUS)

/* CropCare AI — Browser Voice Recognition (STT), Navigation & Speech Synthesis (TTS)
 * Note: Uses browser Web Speech APIs (SpeechRecognition + speechSynthesis).
 * Chrome/Edge typically require internet access for SpeechRecognition; this is NOT offline STT.
 */
(() => {
  const getI18n = () => window.CropCareI18n || {
    getLang: () => 'English',
    getBcp47: () => 'en-IN',
    t: (s) => s,
  };

  let activeRecognition = null;
  let activeMicButton = null;
  let isSpeaking = false;
  let activeSpeakButton = null;

  function cleanTextForSpeech(text) {
    return (text || '')
      .replace(/\*\*(.*?)\*\*/g, '$1')
      .replace(/\*(.*?)\*/g, '$1')
      .replace(/`([^`]*)`/g, '$1')
      .replace(/^#+\s*/gm, '')
      .replace(/^[-•*]\s+/gm, '')
      .replace(/https?:\/\/\S+/g, '')
      .replace(/\s+/g, ' ')
      .trim();
  }

  function findBestVoice(bcp47) {
    if (!('speechSynthesis' in window)) return null;
    const voices = speechSynthesis.getVoices() || [];
    if (!voices.length) return null;
    const full = bcp47.toLowerCase();
    const prefix = full.split('-')[0];
    return (
      voices.find((v) => (v.lang || '').toLowerCase() === full) ||
      voices.find((v) => (v.lang || '').toLowerCase().startsWith(prefix + '-')) ||
      voices.find((v) => (v.lang || '').toLowerCase() === prefix) ||
      null
    );
  }

  // Voice navigation keywords across English, Telugu, Hindi, Tamil, Kannada
  const NAV_COMMANDS = [
    { page: 'dashboard', words: ['open dashboard', 'go to dashboard', 'go home', 'home', 'డాష్‌బోర్డ్', 'डैशबोर्ड', 'முகப்பு', 'ಡ್ಯಾಶ್‌ಬೋರ್ಡ್'] },
    { page: 'crops', words: ['open crops', 'my crops', 'go to crops', 'నా పంటలు', 'मेरी फसलें', 'என் பயிர்கள்', 'ನನ್ನ ಬೆಳೆಗಳು'] },
    { page: 'history', words: ['open history', 'chat history', 'go to history', 'చరిత్ర', 'इतिहास', 'வரலாறு', 'ಇತಿಹಾಸ'] },
    { page: 'settings', words: ['open settings', 'go to settings', 'settings', 'సెట్టింగ్', 'सेटिंग्स', 'அமைப்புகள்', 'ಸೆಟ್ಟಿಂಗ್'] },
    { page: 'tips', words: ['farming tips', 'crop health', 'open tips', 'వ్యవసాయ చిట్కాలు', 'खेती के सुझाव', 'விவசாய குறிப்புகள்', 'ಕೃಷಿ ಸಲಹೆ'] },
    { page: 'scan', words: ['open scan', 'scan leaf', 'upload leaf', 'ఆకు స్కాన్', 'पत्ती स्कैन', 'இலை ஸ்கேன்', 'ಎಲೆ ಸ್ಕ್ಯಾನ್'] },
    { page: 'disease', words: ['disease report', 'open disease', 'వ్యాధి నివేదిక', 'रोग रिपोर्ट', 'நோய் அறிக்கை', 'ರೋಗ ವರದಿ'] },
  ];

  function tryVoiceNavigate(transcript) {
    const lower = (transcript || '').toLowerCase().trim();
    if (!lower || lower.length > 48) return false;
    const routesEl = document.getElementById('cropcare-routes');
    if (!routesEl) return false;
    let routes = {};
    try { routes = JSON.parse(routesEl.textContent); } catch { return false; }

    for (const cmd of NAV_COMMANDS) {
      for (const kw of cmd.words) {
        if (lower.includes(kw.toLowerCase())) {
          const target = routes[cmd.page] || (cmd.page === 'scan' ? '/scan/' : '');
          if (target) {
            location.href = target;
            return true;
          }
        }
      }
    }
    return false;
  }

  function setMicUi(btn, listening) {
    if (!btn) return;
    btn.classList.toggle('bg-error', listening);
    btn.classList.toggle('text-on-error', listening);
    btn.classList.toggle('animate-pulse', listening);
    btn.classList.toggle('bg-light-green', !listening);
    btn.classList.toggle('text-on-light-green', !listening);
    btn.setAttribute('aria-pressed', listening ? 'true' : 'false');
    const icon = btn.querySelector('.material-symbols-outlined');
    if (icon) icon.textContent = listening ? 'stop_circle' : 'mic';
  }

  function stopListening() {
    if (activeRecognition) {
      try { activeRecognition.stop(); } catch {}
      activeRecognition = null;
    }
    if (activeMicButton) {
      setMicUi(activeMicButton, false);
      activeMicButton = null;
    }
  }

  function startListening({ inputEl, statusEl, buttonEl, onTranscript, allowNavigation = true, langOverride } = {}) {
    const i18n = getI18n();
    const t = i18n.t;

    // Toggle stop if already recording
    if (activeRecognition) {
      stopListening();
      if (statusEl) statusEl.textContent = '';
      return;
    }

    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SR) {
      const msg = t('Voice input not supported in this browser. Try Chrome or Edge.');
      if (statusEl) statusEl.textContent = msg;
      else alert(msg);
      return;
    }

    const rec = new SR();
    rec.lang = langOverride || i18n.getBcp47();
    rec.interimResults = true;
    rec.maxAlternatives = 1;
    rec.continuous = false;

    activeRecognition = rec;
    activeMicButton = buttonEl || null;
    setMicUi(buttonEl, true);
    if (statusEl) statusEl.textContent = t('Listening... Speak now');

    let finalText = '';
    rec.onresult = (e) => {
      let interim = '';
      for (let i = e.resultIndex; i < e.results.length; i++) {
        const res = e.results[i];
        if (res.isFinal) finalText += res[0].transcript;
        else interim += res[0].transcript;
      }
      const combined = (finalText || interim).trim();
      if (inputEl && combined) inputEl.value = combined;
      if (onTranscript && combined) onTranscript(combined, Boolean(finalText));
    };

    rec.onerror = (e) => {
      let msg;
      switch (e.error) {
        case 'not-allowed':
        case 'service-not-allowed':
          msg = t('Microphone permission denied. Please allow microphone access in browser settings.');
          break;
        case 'no-speech':
          msg = t('No speech detected. Please speak clearly and try again.');
          break;
        case 'audio-capture':
          msg = t('Microphone permission denied. Please allow microphone access in browser settings.');
          break;
        case 'network':
          msg = t('Speech recognition network error. Voice input requires internet in Chrome/Edge.');
          break;
        case 'language-not-supported':
          msg = t('Selected voice language is not supported by your browser.');
          break;
        default:
          msg = t('Voice input not supported in this browser. Try Chrome or Edge.');
      }
      if (statusEl) statusEl.textContent = msg;
      stopListening();
    };

    rec.onend = () => {
      setMicUi(buttonEl, false);
      activeRecognition = null;
      activeMicButton = null;
      if (statusEl && statusEl.textContent === t('Listening... Speak now')) {
        statusEl.textContent = '';
      }
      if (allowNavigation && finalText) {
        tryVoiceNavigate(finalText);
      }
    };

    try {
      rec.start();
    } catch {
      stopListening();
      if (statusEl) statusEl.textContent = t('Voice input not supported in this browser. Try Chrome or Edge.');
    }
  }

  function setSpeakUi(btn, speaking) {
    if (!btn) return;
    btn.setAttribute('aria-pressed', speaking ? 'true' : 'false');
    const icon = btn.querySelector('.material-symbols-outlined');
    if (icon) icon.textContent = speaking ? 'stop_circle' : 'volume_up';
    const label = btn.querySelector('.cc-speak-label') || btn.querySelector('[data-design-text-token]');
    if (label) {
      if (speaking) {
        if (!label.dataset.origText) label.dataset.origText = label.textContent;
        label.textContent = getI18n().t('Stop');
      } else if (label.dataset.origText) {
        label.textContent = label.dataset.origText;
      }
    }
  }

  function stopSpeaking() {
    if ('speechSynthesis' in window) {
      try { speechSynthesis.cancel(); } catch {}
    }
    isSpeaking = false;
    if (activeSpeakButton) {
      setSpeakUi(activeSpeakButton, false);
      activeSpeakButton = null;
    }
  }

  function speakText(rawText, { buttonEl, statusEl, langOverride } = {}) {
    const i18n = getI18n();
    const t = i18n.t;

    // Clicking the same button while speaking stops playback
    if (isSpeaking && buttonEl && activeSpeakButton === buttonEl) {
      stopSpeaking();
      return;
    }
    stopSpeaking();

    if (!('speechSynthesis' in window)) {
      const msg = t('Audio playback is not supported in this browser.');
      if (statusEl) statusEl.textContent = msg;
      else alert(msg);
      return;
    }

    const cleaned = cleanTextForSpeech(rawText);
    if (!cleaned) return;

    const bcp47 = langOverride || i18n.getBcp47();
    const u = new SpeechSynthesisUtterance(cleaned);
    u.lang = bcp47;
    u.rate = 0.95;

    const voice = findBestVoice(bcp47);
    if (voice) {
      u.voice = voice;
    } else if (bcp47 !== 'en-IN' && statusEl) {
      statusEl.textContent = t('No installed voice found for this language on your device; using default voice.');
    }

    activeSpeakButton = buttonEl || null;
    isSpeaking = true;
    setSpeakUi(buttonEl, true);

    u.onend = () => {
      isSpeaking = false;
      setSpeakUi(buttonEl, false);
      activeSpeakButton = null;
    };
    u.onerror = () => {
      isSpeaking = false;
      setSpeakUi(buttonEl, false);
      activeSpeakButton = null;
    };

    speechSynthesis.speak(u);
  }

  // Preload voices asynchronously (required in Chromium)
  if ('speechSynthesis' in window && speechSynthesis.onvoiceschanged !== undefined) {
    speechSynthesis.onvoiceschanged = () => speechSynthesis.getVoices();
  }

  window.CropCareVoice = {
    startListening,
    stopListening,
    speakText,
    stopSpeaking,
    cleanTextForSpeech,
    isSpeaking: () => isSpeaking,
    isListening: () => Boolean(activeRecognition),
  };
})();

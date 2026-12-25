/* CropCare AI — Live AI Assistant client (real ML scan + local Ollama + multilingual + voice) */
(() => {
  const form = document.getElementById('cc-chat-form');
  const feed = document.getElementById('cc-chat-feed');
  if (!form || !feed) return;

  const input = document.getElementById('cc-chat-input');
  const sendBtn = document.getElementById('cc-send-btn');
  const photoInput = document.getElementById('cc-photo-input');
  const cameraInput = document.getElementById('cc-camera-input');
  const attachBtn = document.getElementById('cc-attach-btn');
  const cameraBtn = document.getElementById('cc-camera-btn');
  const micBtn = document.getElementById('cc-mic-btn');
  const newChatBtn = document.getElementById('cc-new-chat-btn');
  const langSelect = document.getElementById('cc-chat-language');
  const previewWrap = document.getElementById('cc-photo-preview-wrap');
  const previewImg = document.getElementById('cc-photo-preview-img');
  const previewName = document.getElementById('cc-photo-preview-name');
  const previewClear = document.getElementById('cc-photo-clear');
  const statusEl = document.getElementById('cc-chat-status');
  const convIdInput = document.getElementById('cc-conversation-id');

  const replyUrl = form.dataset.replyUrl || '/assistant/reply/';
  const autoPlay = form.dataset.autoPlay === '1';
  const csrfToken = () => form.querySelector('[name=csrfmiddlewaretoken]')?.value || '';
  const i18n = () => window.CropCareI18n;
  const t = (s) => i18n()?.t(s) || s;

  let selectedFile = null;
  let timerId = null;

  function scrollToBottom() {
    const scroller = document.getElementById('cc-chat-scroll') || feed.parentElement;
    if (scroller) scroller.scrollTop = scroller.scrollHeight;
  }

  // Safe lightweight markdown renderer (escapes HTML first to prevent XSS!)
  function escapeHtml(str) {
    return (str || '').replace(/[&<>"']/g, (c) => ({
      '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
    }[c]));
  }

  function formatAiText(raw) {
    const escaped = escapeHtml(raw);
    const lines = escaped.split('\n');
    const html = [];
    let inList = false;

    const inlineBold = (s) => s.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');

    for (const rawLine of lines) {
      const line = rawLine.trim();
      if (!line) {
        if (inList) { html.push('</ul>'); inList = false; }
        continue;
      }
      if (/^[-•*]\s+/.test(line)) {
        if (!inList) { html.push('<ul class="list-disc pl-5 my-1 space-y-1">'); inList = true; }
        html.push('<li>' + inlineBold(line.replace(/^[-•*]\s+/, '')) + '</li>');
      } else if (/^#{1,3}\s+/.test(line)) {
        if (inList) { html.push('</ul>'); inList = false; }
        html.push('<h4 class="font-headline font-semibold text-on-surface mt-2">' + inlineBold(line.replace(/^#{1,3}\s+/, '')) + '</h4>');
      } else {
        if (inList) { html.push('</ul>'); inList = false; }
        html.push('<p class="leading-relaxed">' + inlineBold(line) + '</p>');
      }
    }
    if (inList) html.push('</ul>');
    return html.join('');
  }

  function clearPhoto() {
    selectedFile = null;
    if (photoInput) photoInput.value = '';
    if (cameraInput) cameraInput.value = '';
    if (previewWrap) previewWrap.hidden = true;
    if (previewImg) previewImg.src = '';
    if (previewName) previewName.textContent = '';
  }

  function attachFile(file) {
    if (!file) return;
    if (!['image/jpeg', 'image/png', 'image/webp'].includes(file.type)) {
      if (statusEl) statusEl.textContent = 'Invalid image. Choose JPEG, PNG or WebP.';
      return;
    }
    if (file.size > 5 * 1024 * 1024) {
      if (statusEl) statusEl.textContent = 'Image must be 5 MB or smaller.';
      return;
    }
    selectedFile = file;
    if (previewWrap && previewImg) {
      previewImg.src = URL.createObjectURL(file);
      if (previewName) previewName.textContent = file.name;
      previewWrap.hidden = false;
    }
    if (statusEl) statusEl.textContent = '';
  }

  function createUserBubble(message, imageUrl, timestamp) {
    const wrap = document.createElement('div');
    wrap.className = 'flex justify-end cc-msg-item';
    const bubble = document.createElement('div');
    bubble.className = 'max-w-xl bg-primary text-on-primary rounded-lg p-gutter-md shadow-sm flex flex-col gap-gutter-sm';
    if (imageUrl) {
      const img = document.createElement('img');
      img.src = imageUrl;
      img.alt = 'Uploaded leaf photo';
      img.className = 'w-56 max-h-48 object-cover rounded border border-light-green';
      bubble.append(img);
    }
    if (message) {
      const p = document.createElement('p');
      p.className = 'text-body-md whitespace-pre-wrap break-words';
      p.textContent = message;
      bubble.append(p);
    }
    const meta = document.createElement('span');
    meta.className = 'text-label-sm text-light-green self-end tabular-nums';
    meta.textContent = timestamp || '';
    bubble.append(meta);
    wrap.append(bubble);
    feed.append(wrap);
    return wrap;
  }

  function createBotBubble(payload) {
    const wrap = document.createElement('div');
    wrap.className = 'flex justify-start cc-msg-item';

    const card = document.createElement('article');
    card.className = 'w-full max-w-3xl bg-warm-cream rounded-lg border border-outline-variant p-gutter-lg shadow-sm flex flex-col gap-gutter-md';

    // Header row: badges + Listen/Stop button
    const header = document.createElement('header');
    header.className = 'flex flex-wrap items-center justify-between gap-2 pb-2 border-b border-outline-variant';

    const badges = document.createElement('div');
    badges.className = 'flex flex-wrap items-center gap-2';

    if (payload.scan) {
      const s = payload.scan;
      const cropBadge = document.createElement('span');
      cropBadge.className = 'px-3 py-1 rounded-full bg-light-green text-on-light-green font-label text-label-sm';
      cropBadge.textContent = s.crop;
      badges.append(cropBadge);

      const confBadge = document.createElement('span');
      confBadge.className = s.is_uncertain
        ? 'px-3 py-1 rounded-full bg-warning-container text-on-warning-container font-label text-label-sm tabular-nums'
        : 'px-3 py-1 rounded-full bg-light-green border border-outline-variant text-on-light-green font-label text-label-sm tabular-nums';
      confBadge.textContent = `${s.confidence}%`;
      badges.append(confBadge);

      const nameBadge = document.createElement('span');
      nameBadge.className = 'px-3 py-1 rounded-full bg-white border border-outline-variant text-on-surface font-label text-label-sm';
      nameBadge.textContent = s.disease;
      badges.append(nameBadge);
    } else {
      const aiBadge = document.createElement('span');
      aiBadge.className = 'px-3 py-1 rounded-full bg-light-green text-on-light-green font-label text-label-sm';
      aiBadge.textContent = 'CropCare AI';
      badges.append(aiBadge);
    }

    const listenBtn = document.createElement('button');
    listenBtn.type = 'button';
    listenBtn.className = 'inline-flex items-center gap-1 px-3 py-1.5 rounded-full bg-light-green text-on-light-green border border-outline-variant font-label text-label-sm hover:bg-surface-container-high cursor-pointer shrink-0';
    listenBtn.innerHTML = '<span aria-hidden="true" class="material-symbols-outlined text-title-md">volume_up</span><span class="cc-speak-label"></span>';
    listenBtn.querySelector('.cc-speak-label').textContent = t('Listen');
    listenBtn.onclick = () => window.CropCareVoice?.speakText(payload.answer, {
      buttonEl: listenBtn,
      statusEl,
      langOverride: langSelect ? undefined : undefined,
    });

    header.append(badges, listenBtn);
    card.append(header);

    // Uncertainty warning if low confidence
    if (payload.scan && payload.scan.is_uncertain) {
      const warnBox = document.createElement('div');
      warnBox.className = 'p-3 rounded bg-warning-container text-on-warning-container text-body-sm';
      warnBox.textContent = t('Low confidence — please upload a clearer daylight close-up and consult an agricultural expert.');
      card.append(warnBox);
    }

    // Formatted response text
    const body = document.createElement('div');
    body.className = 'text-body-md text-on-surface space-y-2 break-words overflow-x-auto';
    body.innerHTML = formatAiText(payload.answer);
    card.append(body);

    // Top-3 predictions chip row
    if (payload.scan && payload.scan.top_k && payload.scan.top_k.length > 1) {
      const topRow = document.createElement('div');
      topRow.className = 'flex flex-wrap items-center gap-2 text-label-sm text-on-surface-variant pt-1';
      const lbl = document.createElement('span');
      lbl.textContent = t('Top predictions:');
      topRow.append(lbl);
      payload.scan.top_k.forEach((p) => {
        const chip = document.createElement('span');
        chip.className = 'px-2 py-0.5 rounded bg-background border border-outline-variant tabular-nums';
        chip.textContent = `${p.label} (${p.confidence}%)`;
        topRow.append(chip);
      });
      card.append(topRow);
    }

    // Translation / offline warning
    if (payload.warning) {
      const note = document.createElement('div');
      note.className = 'p-2.5 rounded bg-warning-container/70 border border-warning/30 text-on-warning-container text-body-sm';
      note.textContent = payload.warning;
      card.append(note);
    }

    // Footer: link to full disease report + metadata
    const footer = document.createElement('footer');
    footer.className = 'flex flex-wrap items-center justify-between gap-2 pt-2 border-t border-outline-variant/60 text-label-sm text-on-surface-variant';
    const meta = document.createElement('span');
    const parts = [];
    if (payload.created_at) parts.push(payload.created_at);
    if (payload.model) parts.push(payload.model);
    if (payload.elapsed_seconds) parts.push(`${payload.elapsed_seconds}s`);
    meta.textContent = parts.join(' · ');
    footer.append(meta);

    if (payload.scan && payload.scan.detail_url) {
      const link = document.createElement('a');
      link.href = payload.scan.detail_url;
      link.className = 'inline-flex items-center gap-1 px-3 py-1 rounded bg-light-green text-on-light-green font-label text-label-sm hover:bg-surface-container-high';
      link.innerHTML = '<span></span><span aria-hidden="true" class="material-symbols-outlined text-title-md">arrow_forward</span>';
      link.querySelector('span').textContent = t('View Full Disease Report');
      footer.append(link);
    }

    card.append(footer);
    wrap.append(card);
    feed.append(wrap);

    if (autoPlay && window.CropCareVoice) {
      window.CropCareVoice.speakText(payload.answer, { buttonEl: listenBtn, statusEl });
    }
    return wrap;
  }

  function setBusy(busy, labelText) {
    if (sendBtn) sendBtn.disabled = busy;
    if (newChatBtn) newChatBtn.disabled = busy;
    if (micBtn) micBtn.disabled = busy;
    if (timerId) { clearInterval(timerId); timerId = null; }

    if (busy) {
      const start = Date.now();
      const base = labelText || t('Thinking...');
      if (statusEl) statusEl.textContent = `${base} (0s)`;
      timerId = setInterval(() => {
        const sec = Math.floor((Date.now() - start) / 1000);
        if (statusEl) statusEl.textContent = `${base} (${sec}s)`;
      }, 1000);
    } else if (statusEl && statusEl.textContent.includes('(')) {
      statusEl.textContent = '';
    }
  }

  // Event bindings
  if (attachBtn && photoInput) attachBtn.onclick = () => photoInput.click();
  if (cameraBtn && cameraInput) cameraBtn.onclick = () => cameraInput.click();
  if (photoInput) photoInput.onchange = () => attachFile(photoInput.files[0]);
  if (cameraInput) cameraInput.onchange = () => attachFile(cameraInput.files[0]);
  if (previewClear) previewClear.onclick = clearPhoto;

  if (langSelect) {
    const active = i18n()?.getLang() || 'English';
    langSelect.value = active;
    langSelect.onchange = async () => {
      await i18n()?.setLang(langSelect.value, true);
    };
  }

  if (micBtn) {
    micBtn.onclick = () => {
      window.CropCareVoice?.startListening({
        inputEl: input,
        statusEl,
        buttonEl: micBtn,
        allowNavigation: true,
      });
    };
  }

  // Bind Speak/Listen buttons for server-rendered chat history messages
  feed.querySelectorAll('[data-cc-msg-listen]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const content = btn.dataset.ccContent || btn.closest('article')?.querySelector('.cc-msg-body')?.innerText || '';
      window.CropCareVoice?.speakText(content, { buttonEl: btn, statusEl });
    });
  });

  // Follow-up chips populate and submit directly
  document.querySelectorAll('[data-cc-chip]').forEach((chip) => {
    chip.addEventListener('click', () => {
      if (!input) return;
      input.value = chip.textContent.trim();
      form.requestSubmit();
    });
  });

  // New Chat button
  if (newChatBtn) {
    newChatBtn.onclick = async () => {
      window.CropCareVoice?.stopSpeaking();
      const fd = new FormData();
      fd.append('reset', '1');
      try {
        await fetch(replyUrl, {
          method: 'POST',
          headers: { 'X-CSRFToken': csrfToken() },
          body: fd,
        });
      } catch {}
      location.href = (form.dataset.assistantUrl || '/assistant/') + '?new=1';
    };
  }

  // Format existing server-rendered assistant messages safely
  feed.querySelectorAll('.cc-msg-body[data-raw]').forEach((el) => {
    el.innerHTML = formatAiText(el.dataset.raw);
  });

  // Submit handler
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const message = (input?.value || '').trim();
    const file = selectedFile;
    if (!message && !file) return;

    // Remove empty-state placeholder if shown
    const emptyState = document.getElementById('cc-empty-state');
    if (emptyState) emptyState.remove();

    const localImgUrl = file ? URL.createObjectURL(file) : '';
    const lang = (langSelect && langSelect.value) || i18n()?.getLang() || 'English';

    createUserBubble(message || t('Upload Leaf Photo'), localImgUrl, lang);
    scrollToBottom();

    const fd = new FormData();
    fd.append('message', message);
    fd.append('language', lang);
    if (convIdInput && convIdInput.value) fd.append('conversation_id', convIdInput.value);
    if (file) fd.append('image', file);

    if (input) input.value = '';
    clearPhoto();
    setBusy(true, file ? t('Analyzing leaf & preparing advice...') : t('Thinking...'));

    try {
      const resp = await fetch(replyUrl, {
        method: 'POST',
        headers: { 'X-CSRFToken': csrfToken() },
        body: fd,
      });
      const data = await resp.json().catch(() => ({}));
      if (!resp.ok) {
        throw new Error(data.error || 'Request failed');
      }
      if (convIdInput && data.conversation_id) {
        convIdInput.value = String(data.conversation_id);
      }
      createBotBubble(data);
      scrollToBottom();
      setBusy(false);
    } catch (err) {
      setBusy(false);
      if (statusEl) {
        statusEl.textContent = err.message || t('Could not reach server. Please check if Django is running.');
      }
    }
  });

  scrollToBottom();
})();

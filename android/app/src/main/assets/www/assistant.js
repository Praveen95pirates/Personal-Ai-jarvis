(() => {
  const log = document.getElementById('log');
  const status = document.getElementById('status');

  function append(role, text) {
    const row = document.createElement('div');
    row.className = 'row';
    const label = document.createElement('div');
    label.className = 'meta';
    label.textContent = role;
    const body = document.createElement('div');
    body.textContent = text;
    row.appendChild(label);
    row.appendChild(body);
    log.appendChild(row);
    log.scrollTop = log.scrollHeight;
  }

  function setStatus(text) {
    status.textContent = text;
    status.style.display = text ? 'block' : 'none';
  }

  async function send(text) {
    setStatus('Thinking…');
    append('Assistant', '…');
    const last = log.lastElementChild;
    try {
      const res = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text })
      });
      const data = await res.json();
      const reply = (data && data.reply) ? data.reply : 'No reply.';
      last && (last.lastElementChild.textContent = reply);
      if (window.AndroidBridge && AndroidBridge.speak) {
        AndroidBridge.speak(reply);
      }
    } catch (e) {
      const err = 'Error: ' + ((e && e.message) ? e.message : 'unknown');
      last && (last.lastElementChild.textContent = err);
    } finally {
      setStatus('');
    }
  }

  let recognition = null;
  function toggleMic() {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      alert('Speech recognition not available in this WebView.');
      return;
    }
    if (recognition) {
      recognition.stop();
      recognition = null;
      document.getElementById('mic').classList.remove('on');
      return;
    }
    recognition = new SpeechRecognition();
    recognition.lang = 'en-US';
    recognition.interimResults = true;
    recognition.continuous = true;
    recognition.onresult = (ev) => {
      let text = '';
      for (let i = 0; i < ev.results.length; i++) text += ev.results[i][0].transcript;
      append('Mic', text);
      if (ev.results[ev.results.length - 1].isFinal) {
        send(text.trim());
      }
    };
    recognition.onerror = (ev) => {
      append('Mic', 'error: ' + ev.error);
    };
    recognition.onend = () => {
      document.getElementById('mic').classList.remove('on');
      recognition = null;
    };
    document.getElementById('mic').classList.add('on');
    recognition.start();
  }
})();

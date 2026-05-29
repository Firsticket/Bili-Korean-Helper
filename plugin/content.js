// B站韩语字幕助手 - 核心脚本
const API_URL = 'http://localhost:8000/analyze';
let currentSubtitle = '';

// 创建字幕显示层
function createOverlay() {
  const overlay = document.createElement('div');
  overlay.id = 'ksh-overlay';
  overlay.innerHTML = `
    <div class="ksh-container">
      <div class="ksh-original">🎬 等待字幕...</div>
      <div class="ksh-analysis" style="display:none"></div>
      <button class="ksh-toggle-btn">📖 显示拆解</button>
    </div>
  `;

  // 添加样式
  const style = document.createElement('style');
  style.textContent = `
    #ksh-overlay {
      position: fixed;
      bottom: 100px;
      left: 50%;
      transform: translateX(-50%);
      z-index: 10000;
      width: 80%;
      max-width: 800px;
      background: rgba(0,0,0,0.85);
      border-radius: 12px;
      padding: 12px 16px;
      color: white;
      font-family: system-ui, -apple-system, sans-serif;
      backdrop-filter: blur(10px);
      pointer-events: auto;
    }
    .ksh-container {
      display: flex;
      flex-direction: column;
      gap: 10px;
    }
    .ksh-original {
      font-size: 18px;
      line-height: 1.4;
      text-align: center;
      word-break: break-word;
    }
    .ksh-analysis {
      font-size: 14px;
      border-top: 1px solid rgba(255,255,255,0.2);
      padding-top: 10px;
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      justify-content: center;
    }
    .ksh-token {
      background: rgba(255,255,255,0.12);
      padding: 5px 12px;
      border-radius: 20px;
    }
    .ksh-korean {
      font-weight: bold;
      margin-right: 8px;
    }
    .ksh-meaning {
      color: #ffd966;
      font-size: 13px;
    }
    .ksh-toggle-btn {
      background: #00a1d6;
      border: none;
      color: white;
      padding: 6px 16px;
      border-radius: 20px;
      cursor: pointer;
      font-size: 13px;
      width: fit-content;
      margin: 0 auto;
      transition: background 0.2s;
    }
    .ksh-toggle-btn:hover {
      background: #00b5e5;
    }
    .ksh-loading {
      color: #aaa;
      text-align: center;
      padding: 8px;
    }
    .ksh-error {
      color: #ff6b6b;
      text-align: center;
      font-size: 13px;
    }
  `;
  document.head.appendChild(style);
  document.body.appendChild(overlay);

  const btn = overlay.querySelector('.ksh-toggle-btn');
  const analysisDiv = overlay.querySelector('.ksh-analysis');
  let showing = false;

  btn.addEventListener('click', async () => {
    if (!currentSubtitle || currentSubtitle === '等待字幕...') {
      analysisDiv.innerHTML = '<div class="ksh-error">⚠️ 暂无字幕，请确保视频已开启CC字幕</div>';
      analysisDiv.style.display = 'flex';
      showing = true;
      btn.textContent = '📝 显示原文';
      return;
    }

    if (!showing) {
      analysisDiv.style.display = 'flex';
      btn.textContent = '📝 显示原文';
      showing = true;

      if (!analysisDiv.dataset.analyzed) {
        analysisDiv.innerHTML = '<div class="ksh-loading">⏳ 分析中...</div>';

        try {
          const response = await fetch(API_URL, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ sentence: currentSubtitle })
          });
          const data = await response.json();

          if (data.success && data.analysis.length > 0) {
            const html = data.analysis.map(item => `
              <div class="ksh-token">
                <span class="ksh-korean">${escapeHtml(item.text)}</span>
                <span class="ksh-meaning">→ ${escapeHtml(item.meaning)}</span>
              </div>
            `).join('');
            analysisDiv.innerHTML = html;
            analysisDiv.dataset.analyzed = 'true';
          } else if (data.error) {
            analysisDiv.innerHTML = `<div class="ksh-error">❌ ${escapeHtml(data.error)}</div>`;
          } else {
            analysisDiv.innerHTML = '<div class="ksh-error">❌ 分析失败</div>';
          }
        } catch (err) {
          analysisDiv.innerHTML = `<div class="ksh-error">
            ❌ 无法连接API服务<br>
            <small>请确保已运行: python api_server.py</small>
          </div>`;
        }
      }
    } else {
      analysisDiv.style.display = 'none';
      btn.textContent = '📖 显示拆解';
      showing = false;
    }
  });

  return overlay;
}

// 辅助函数：防止XSS
function escapeHtml(text) {
  const div = document.createElement('div');
  div.textContent = text;
  return div.innerHTML;
}

// 监听B站字幕变化
function watchSubtitle() {
  // B站字幕可能的选择器
  const selectors = [
    '.bpx-player-subtitle-text',
    '.subtitle-area',
    '.bpx-subtitle-area',
    '[class*="subtitle"]'
  ];

  let lastText = '';

  setInterval(() => {
    let subtitleElem = null;
    for (const sel of selectors) {
      subtitleElem = document.querySelector(sel);
      if (subtitleElem && subtitleElem.innerText) break;
    }

    if (subtitleElem) {
      const text = subtitleElem.innerText.trim();
      if (text && text !== lastText && text.length > 0) {
        lastText = text;
        currentSubtitle = text;

        const overlay = document.querySelector('#ksh-overlay');
        if (overlay) {
          const originalDiv = overlay.querySelector('.ksh-original');
          const analysisDiv = overlay.querySelector('.ksh-analysis');
          originalDiv.innerHTML = `🎬 ${escapeHtml(text)}`;
          analysisDiv.innerHTML = '';
          analysisDiv.style.display = 'none';
          delete analysisDiv.dataset.analyzed;
          overlay.querySelector('.ksh-toggle-btn').textContent = '📖 显示拆解';
        }
      }
    }
  }, 500);
}

// 等待播放器加载
function init() {
  console.log('🇰🇷 B站韩语字幕助手已启动');

  // 等待页面加载完成
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => {
      waitForPlayer();
    });
  } else {
    waitForPlayer();
  }
}

function waitForPlayer() {
  let attempts = 0;
  const maxAttempts = 30;

  const checkInterval = setInterval(() => {
    attempts++;
    const player = document.querySelector('.bpx-player-video-wrap');
    if (player) {
      clearInterval(checkInterval);
      createOverlay();
      watchSubtitle();
      console.log('✅ 字幕助手已激活');
    } else if (attempts >= maxAttempts) {
      clearInterval(checkInterval);
      console.log('⚠️ 未找到B站播放器');
    }
  }, 1000);
}

// 启动
init();
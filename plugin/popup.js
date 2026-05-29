const API_URL = 'http://localhost:8000/health';

async function checkStatus() {
  const statusDiv = document.getElementById('status');
  try {
    const response = await fetch(API_URL);
    if (response.ok) {
      const data = await response.json();
      statusDiv.className = 'status online';
      statusDiv.innerHTML = `✅ API已连接<br>📚 词典: ${data.dict_size || '?'} 词条`;
    } else {
      throw new Error('API响应错误');
    }
  } catch (err) {
    statusDiv.className = 'status offline';
    statusDiv.innerHTML = '❌ API未连接<br><small>请运行: python api_server.py</small>';
  }
}

document.getElementById('checkBtn').addEventListener('click', checkStatus);
checkStatus();

// 每5秒检查一次
setInterval(checkStatus, 5000);